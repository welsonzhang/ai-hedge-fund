"""Run the AI hedge fund.

Two modes, one engine. A backtest replays a mandate over history; a paper
fund is that same mandate deployed against a universe and advanced one
completed session at a time, keeping a ledger. Both call `advance`; only
the clock, the broker, and where the state lives differ.

Usage::

    aihf
        No arguments: the interactive app (a Textual TUI). Backtest a
        mandate, deploy and advance a paper fund, or build a new mandate.

    aihf backtest ~/.hedge-fund/mandates/example.yaml --universe AAPL,MSFT
        Replay the mandate over history (default: the last 18 months up to
        the latest completed session). Full result JSON on stdout; a copy
        lands in ~/.hedge-fund/research/. --start/--end/--out/--model.

    aihf paper create alpha --mandate ~/.hedge-fund/mandates/example.yaml --universe AAPL,MSFT
        Deploy a paper fund: snapshot the mandate, fix the universe, open an
        empty ledger and a book with the mandate's capital.

    aihf paper tick alpha
        Advance the fund by exactly one session and append it to the ledger:
        the oldest unrecorded completed close for a daily fund, the current
        bar at prints taken now for a minute fund. Idempotent; what a
        scheduler calls after each close:

            30 18 * * 1-5  aihf paper tick alpha >> ~/.hedge-fund/paper/alpha/tick.log 2>&1

        A missed day is never skipped — the next tick advances the oldest
        unrecorded session. --session names it explicitly.

    aihf paper run alpha
        Stay up and do what tick does whenever a session is due: after each
        midnight for a daily fund, at every bar inside the window for a
        minute fund. One process per fund, found by its runner.pid; Ctrl-C,
        SIGTERM or `aihf paper stop alpha` stop it after the session in
        flight. A minute fund's time down is logged as a gap, never back-filled.

    aihf paper status alpha | list | halt alpha --reason "..." | resume alpha

    aihf paper due alpha
        Exit 0 if a session is due (print JSON with the session id); exit 1
        if nothing is due. Cron-safe probe before `paper tick`:

            aihf paper due alpha && aihf paper tick alpha

    aihf paper schedule alpha
        Print the next expected NYSE close (holiday-aware) and whether a
        tick is due now. For humans / cron planning; still use `due`+`tick`
        to advance.

    aihf paper heartbeat alpha
        Append a heartbeat line to events.jsonl and print a JSON pulse
        (NAV, last session, halt, due). Safe for monitoring cron.

    aihf paper scorecard alpha
        Grade every analyst (hit rate, slugging, IC) and every strategy
        (P&L between executions) on the fund's ledger. JSON on stdout.

    aihf research gate
        Run the structurally-distinct CPCV/PBO validation grid (lookbacks,
        EW/hard poles, mean-reversion, quality) against Futu OpenD. Writes a
        research artifact and prints the gate summary. Educational only.

    aihf research generate --analysts momentum,mean_reversion
        Compose candidate one-sleeve mandates from the alpha registry
        (optional --params JSON). Writes YAML under ~/.hedge-fund/research/gen/.

    aihf research scoreboard
        Rank recent ~/.hedge-fund/research/*-5y-*.json trials by fund return.
        Educational only; never deploys.

A mandate is the desk — strategies, staff, risk, capital, cadence — and
never names tickers; the universe is fixed when a fund is deployed (paper)
or given per study (backtest).
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import date as _date
from datetime import timedelta
from pathlib import Path

from rich.console import Console

from hedge_fund.backtesting import backtest_fund, save_result
from hedge_fund.data import CachedDataClient, CallMeter, make_raw_client, provider_name
from hedge_fund.data.bars import is_intraday
from hedge_fund.data.sessions import completed_through
from hedge_fund.fund import Fund, load_spec, normalize_universe
from hedge_fund.paper import (
    deploy,
    is_running,
    Ledger,
    LedgerError,
    list_deployed,
    load_deployed,
    next_session,
    NothingDue,
    redo,
    serve,
    stop_runner,
    tick,
    validate_fund_name,
)
from hedge_fund.paths import ensure_mandates_dir, PAPER_DIR
from hedge_fund.pipeline import FundHalted, SessionRecord
from hedge_fund.scorecard import score
from hedge_fund.tui.keys import apply_credentials
from hedge_fund.tui.report import cost_line
from hedge_fund.tui.scorecard_view import analyst_table, strategy_table
from hedge_fund.tui.shared import BACKTEST_DAYS


def main() -> None:
    apply_credentials()
    ensure_mandates_dir()
    parser = _parser()
    args = parser.parse_args()

    if args.model:
        os.environ["HEDGE_FUND_LLM_MODEL"] = args.model

    if args.command is None:
        # The interactive experience is the Textual app. Import it lazily so
        # the non-interactive paths never pay to load Textual.
        from hedge_fund.tui.app import HedgeFundApp

        HedgeFundApp().run()
        return

    console = Console(stderr=True)  # status + summary on stderr; stdout stays pure JSON
    try:
        if args.command == "backtest":
            _backtest(args, parser, console)
        elif args.command == "research":
            _research(args, parser, console)
        else:
            _paper(args, parser, console)
    except (FundHalted, NothingDue, LedgerError) as exc:
        console.print(f"[red]{exc}[/]")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Argument parsing
# ---------------------------------------------------------------------------

def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aihf",
        description="Run the AI hedge fund. No arguments: launch the interactive "
        "app. `backtest` replays a mandate over history; `paper` deploys and "
        "advances a paper fund.",
    )
    parser.add_argument(
        "--model",
        help="LLM the investor agents reason with, e.g. claude-opus-5-5 "
        "(default: HEDGE_FUND_LLM_MODEL env, else the built-in default); quant "
        "models ignore it",
    )
    commands = parser.add_subparsers(dest="command")

    backtest = commands.add_parser(
        "backtest", help="replay a mandate over history",
        description="Replay a mandate over history: every benchmark session from "
        "--start to --end, decisions at a rebalance session's close executed at "
        "the next close. Full result JSON on stdout, a copy in research/.",
    )
    backtest.add_argument("mandate", help="path to a mandate YAML, e.g. ~/.hedge-fund/mandates/example.yaml")
    backtest.add_argument("--universe", required=True, help=_UNIVERSE_HELP)
    backtest.add_argument("--start", help=f"first session YYYY-MM-DD (default: {BACKTEST_DAYS} days before --end)")
    backtest.add_argument("--end", help="last session YYYY-MM-DD (default: the latest completed session)")
    backtest.add_argument("--out", help="also write the result JSON to this file")

    paper = commands.add_parser("paper", help="deploy and advance a paper fund")
    actions = paper.add_subparsers(dest="action", required=True)

    create = actions.add_parser("create", help="deploy a mandate as a paper fund")
    create.add_argument("name", help="fund name; becomes ~/.hedge-fund/paper/<name>/")
    create.add_argument("--mandate", required=True, help="path to a mandate YAML")
    create.add_argument("--universe", required=True, help=_UNIVERSE_HELP)

    advance = actions.add_parser("tick", help="advance the fund by one session")
    advance.add_argument("name")
    advance.add_argument("--session", help="the session to record (YYYY-MM-DD, or a bar's YYYY-MM-DDTHH:MM:SS); "
                                           "must be the next unrecorded one")
    advance.add_argument("--again", action="store_true",
                         help="run the latest recorded session again and replace its record")

    runner = actions.add_parser("run", help="stay up and advance the fund whenever a session is due")
    runner.add_argument("name")

    stopper = actions.add_parser("stop", help="stop a fund's runner after the session in flight")
    stopper.add_argument("name")

    status = actions.add_parser("status", help="NAV, last session, pending decision, halt state")
    status.add_argument("name")

    due = actions.add_parser(
        "due",
        help="exit 0 if a session is due (JSON on stdout); exit 1 if idle",
        description="Cron-safe probe: exit 0 with {\"due\": true, \"session\": ...} "
        "when the next unrecorded session is available; exit 1 with due=false otherwise.",
    )
    due.add_argument("name")

    schedule = actions.add_parser(
        "schedule",
        help="next expected NYSE close + due status (JSON)",
        description="Holiday-aware next-close hint for cron/humans. Does not "
        "advance the fund; pair with `due`/`tick` when a session is available.",
    )
    schedule.add_argument("name")

    heartbeat = actions.add_parser(
        "heartbeat",
        help="append events.jsonl pulse and print JSON status",
        description="Observability ping: log a heartbeat event and print NAV / "
        "last session / halt / whether a tick is due.",
    )
    heartbeat.add_argument("name")

    actions.add_parser("list", help="every deployed paper fund")

    scorecard = actions.add_parser("scorecard", help="grade every analyst and strategy on the ledger")
    scorecard.add_argument("name")

    halt = actions.add_parser("halt", help="set the kill switch: ticks refuse to trade")
    halt.add_argument("name")
    halt.add_argument("--reason", required=True)

    resume = actions.add_parser("resume", help="clear the kill switch")
    resume.add_argument("name")

    research = commands.add_parser(
        "research",
        help="validation / candidate grids (research lab)",
        description="Run research-lab jobs: distinct CPCV/PBO gates alongside "
        "the paper fund. Educational only; never places live trades.",
    )
    research_actions = research.add_subparsers(dest="action", required=True)
    gate = research_actions.add_parser(
        "gate",
        help="structurally-distinct PBO/CPCV grid vs SPY",
        description="Backtest the default distinct trial set and report PBO + "
        "champion OOS beat-SPY rate. Requires Futu OpenD for live prices.",
    )
    gate.add_argument("--start", default="2021-01-01", help="first session YYYY-MM-DD")
    gate.add_argument(
        "--end",
        default=None,
        help="last session YYYY-MM-DD (default: latest completed session)",
    )
    gate.add_argument(
        "--champion",
        default=None,
        help="trial name to score as champion (default: mom_lb120_tilt0.5)",
    )
    champ = research_actions.add_parser(
        "champ",
        help="print current RSI champion snapshot from docs/rsi",
        description="Show last_accepted champion metrics from RSI memory. "
        "Educational only; never deploys or places trades.",
    )
    champ.add_argument(
        "--state",
        default=None,
        help="path to docs/rsi/state.md (default: repo docs/rsi/state.md)",
    )
    champ.add_argument(
        "--mandate",
        default=None,
        help="champion mandate path (default: docs/rsi/mandates/sim-1m.yaml)",
    )
    promote = research_actions.add_parser(
        "promote-check",
        help="dry-run paper-promote checklist (never deploys)",
        description="Print a human-gated go/no-go checklist from docs/rsi "
        "memory and the champion mandate. Educational only; never deploys "
        "or places trades.",
    )
    promote.add_argument(
        "--state",
        default=None,
        help="path to docs/rsi/state.md (default: repo docs/rsi/state.md)",
    )
    promote.add_argument(
        "--mandate",
        default=None,
        help="champion mandate path (default: docs/rsi/mandates/sim-1m.yaml)",
    )
    verify = research_actions.add_parser(
        "verify",
        help="challenger vs champion (rolling window, WF + CPCV + flip)",
        description="Backtest a challenger mandate against the RSI champion, "
        "report calendar WF, CPCV OOS beat-rate, and should_flip_champion. "
        "Educational only; never deploys or places trades. Requires Futu OpenD.",
    )
    verify.add_argument(
        "challenger",
        help="path to challenger mandate YAML",
    )
    verify.add_argument(
        "--champion",
        default=None,
        help="incumbent mandate (default: docs/rsi/mandates/sim-1m.yaml)",
    )
    verify.add_argument(
        "--universe",
        default=None,
        help="tickers or path to universe YAML with a tickers: list "
        "(default: docs/rsi/universes/us20.yaml)",
    )
    verify.add_argument("--start", default="2021-01-01", help="first session YYYY-MM-DD")
    verify.add_argument(
        "--end",
        default=None,
        help="last session YYYY-MM-DD (default: latest completed session)",
    )
    verify.add_argument(
        "--slug",
        default=None,
        help="artifact filename slug (default: challenger stem)",
    )
    scoreboard = research_actions.add_parser(
        "scoreboard",
        help="rank recent RSI 5y trial artifacts by fund return",
        description="Scan ~/.hedge-fund/research/*-5y-*.json and print a "
        "ranked scoreboard. Educational only; never deploys or places trades.",
    )
    scoreboard.add_argument(
        "--dir",
        default=None,
        help="research artifact directory (default: ~/.hedge-fund/research)",
    )
    scoreboard.add_argument(
        "--limit",
        type=int,
        default=20,
        help="max artifacts to load before ranking (default: 20)",
    )
    generate = research_actions.add_parser(
        "generate",
        help="compose candidate mandates from analysts × params",
        description="Write one-sleeve FundSpec YAML candidates under "
        "~/.hedge-fund/research/gen/ for later backtests / gates.",
    )
    generate.add_argument(
        "--analysts",
        required=True,
        help="comma-separated registry keys, e.g. momentum,mean_reversion,buffett",
    )
    generate.add_argument(
        "--params",
        default=None,
        help='optional JSON object mapping analyst → list of param dicts, '
        'e.g. \'{"momentum":[{"lookback_days":60},{"lookback_days":120}]}\'',
    )
    generate.add_argument(
        "--multi-pod",
        action="store_true",
        help="emit one fund with every generated strategy as a sleeve",
    )
    return parser


_UNIVERSE_HELP = "tickers to trade, comma or space separated, e.g. AAPL,MSFT,NVDA"


def resolve_research_end(end: str | None) -> str:
    return end if end is not None else completed_through()


def _universe(text: str, parser: argparse.ArgumentParser) -> list[str]:
    try:
        return normalize_universe(text.replace(",", " ").split())
    except ValueError as exc:
        parser.error(str(exc))


def _fund_dir(name: str, parser: argparse.ArgumentParser) -> Path:
    try:
        validate_fund_name(name)
    except ValueError as exc:
        parser.error(str(exc))
    directory = PAPER_DIR / name
    if not directory.is_dir():
        parser.error(f"no paper fund named {name!r} under {PAPER_DIR} (see `aihf paper list`)")
    return directory


# ---------------------------------------------------------------------------
# research lab
# ---------------------------------------------------------------------------

def _research(args, parser: argparse.ArgumentParser, console: Console) -> None:
    import json

    if args.action == "generate":
        from hedge_fund.paths import RESEARCH_DIR
        from hedge_fund.research.generator import generate_fund_specs

        analysts = [a.strip() for a in args.analysts.replace(",", " ").split() if a.strip()]
        param_grid = None
        if args.params:
            try:
                param_grid = json.loads(args.params)
            except json.JSONDecodeError as exc:
                parser.error(f"--params must be JSON: {exc}")
            if not isinstance(param_grid, dict):
                parser.error("--params must be a JSON object mapping analyst → list of dicts")
        try:
            specs = generate_fund_specs(
                analysts, param_grid=param_grid, multi_pod=bool(args.multi_pod)
            )
        except ValueError as exc:
            parser.error(str(exc))
        out_dir = RESEARCH_DIR / "gen"
        out_dir.mkdir(parents=True, exist_ok=True)
        import yaml

        written = []
        for spec in specs:
            path = out_dir / f"{spec.name}.yaml"
            path.write_text(yaml.safe_dump(spec.model_dump(exclude_none=True), sort_keys=False))
            written.append(str(path))
        console.print(f"[dim]research generate[/] {len(written)} candidate(s) → {out_dir}")
        print(json.dumps({"n": len(written), "paths": written}, indent=2))
        return

    if args.action == "scoreboard":
        from hedge_fund.paths import RESEARCH_DIR
        from hedge_fund.research.scoreboard import (
            format_scoreboard,
            load_scoreboard,
            scoreboard_dict,
        )

        research_dir = Path(args.dir) if args.dir else RESEARCH_DIR
        rows = load_scoreboard(research_dir, limit=max(1, int(args.limit)))
        champ_hint = None
        for r in rows:
            if r.champ is not None:
                champ_hint = r.champ
                break
        console.print(format_scoreboard(rows, champ_hint=champ_hint))
        print(json.dumps(scoreboard_dict(rows), indent=2))
        return

    if args.action == "verify":
        import yaml
        from hedge_fund.data import CachedDataClient, FutuClient
        from hedge_fund.paths import RESEARCH_DIR
        from hedge_fund.research.verify import (
            format_verify_report,
            run_verify,
            verify_report_dict,
        )

        os.environ.setdefault("HEDGE_FUND_DATA_PROVIDER", "futu")
        repo = Path(__file__).resolve().parents[1]
        chal = Path(args.challenger)
        if not chal.is_file():
            parser.error(f"challenger mandate not found: {chal}")
        champ = (
            Path(args.champion)
            if args.champion
            else repo / "docs" / "rsi" / "mandates" / "sim-1m.yaml"
        )
        if not champ.is_file():
            parser.error(f"champion mandate not found: {champ}")
        uni_arg = args.universe
        if uni_arg is None:
            uni_path = repo / "docs" / "rsi" / "universes" / "us20.yaml"
            uni = yaml.safe_load(uni_path.read_text())["tickers"]
        else:
            uni_path = Path(uni_arg)
            if uni_path.is_file():
                loaded = yaml.safe_load(uni_path.read_text())
                uni = loaded["tickers"] if isinstance(loaded, dict) else loaded
            else:
                uni = _universe(uni_arg, parser)
        with FutuClient() as raw:
            data = CachedDataClient(raw)
            end = resolve_research_end(args.end)
            report = run_verify(
                challenger_mandate=chal,
                incumbent_mandate=champ,
                universe=uni,
                data=data,
                start=args.start,
                end=end,
                artifact_dir=RESEARCH_DIR,
                artifact_slug=args.slug,
            )
        console.print(format_verify_report(report))
        print(json.dumps(verify_report_dict(report), indent=2))
        return

    if args.action == "champ":
        from hedge_fund.research.champ_status import (
            champ_status_dict,
            format_champ_status,
            read_champ_status,
        )

        repo = Path(__file__).resolve().parents[1]
        state = Path(args.state) if args.state else repo / "docs" / "rsi" / "state.md"
        mandate = (
            Path(args.mandate)
            if args.mandate
            else repo / "docs" / "rsi" / "mandates" / "sim-1m.yaml"
        )
        status = read_champ_status(state_path=state, mandate_path=mandate)
        console.print(format_champ_status(status, mandate))
        print(json.dumps(champ_status_dict(status), indent=2))
        return

    if args.action == "promote-check":
        from hedge_fund.research.promote_check import format_promote_check, run_promote_check

        repo = Path(__file__).resolve().parents[1]
        state = Path(args.state) if args.state else repo / "docs" / "rsi" / "state.md"
        mandate = (
            Path(args.mandate)
            if args.mandate
            else repo / "docs" / "rsi" / "mandates" / "sim-1m.yaml"
        )
        report = run_promote_check(state_path=state, mandate_path=mandate)
        text = format_promote_check(report)
        console.print(text)
        print(
            json.dumps(
                {
                    "ready": report.ready,
                    "items": [{"key": i.key, "ok": i.ok, "detail": i.detail} for i in report.items],
                },
                indent=2,
            )
        )
        return

    if args.action != "gate":
        parser.error(f"unknown research action {args.action!r}")
    os.environ.setdefault("HEDGE_FUND_DATA_PROVIDER", "futu")
    os.environ.setdefault("HEDGE_FUND_QUALITY_LLM", "off")
    from hedge_fund.validation.distinct_trials import DEFAULT_CHAMPION
    from hedge_fund.validation.run_distinct_grid import run_distinct_pbo_grid

    champion = args.champion or DEFAULT_CHAMPION
    end = resolve_research_end(args.end)
    console.print(
        f"[dim]research gate[/] {args.start} → {end}  ·  champion={champion}  ·  OpenD required"
    )
    try:
        payload = run_distinct_pbo_grid(start=args.start, end=end, champion=champion)
    except Exception as exc:  # OpenD down / empty universe — fail loud for RSI
        console.print(f"[red]research gate failed:[/] {exc}")
        sys.exit(1)
    gate = payload["gate"]
    console.print(
        f"PBO={gate['pbo']:.1%}  OOS beat-SPY={gate['champion_oos_beat_rate']:.0%}  "
        f"median excess={gate['champion_oos_excess_median']:+.1%}  "
        f"paths={gate['n_paths']}"
    )
    console.print(f"[dim]artifact[/] {payload['artifact']}")
    # Machine-readable summary on stdout for RSI / cron.
    print(json.dumps({"artifact": payload["artifact"], "gate": gate}, indent=2))


# ---------------------------------------------------------------------------
# backtest
# ---------------------------------------------------------------------------

def _backtest(args, parser: argparse.ArgumentParser, console: Console) -> None:
    universe = _universe(args.universe, parser)
    try:
        spec = load_spec(args.mandate)
    except ValueError as exc:
        parser.error(str(exc))
    end = args.end or completed_through()
    start = args.start or (_date.fromisoformat(end) - timedelta(days=BACKTEST_DAYS)).isoformat()
    # A backtest blinds the investor agents' prompts (no ticker, industry or
    # calendar dates): the LLM may have been trained on what those companies
    # did over the window, and that memory would otherwise score as skill.
    fund = Fund(spec, blind=True)

    meter = CallMeter()
    with make_raw_client(meter=meter) as raw:
        fd = CachedDataClient(raw)
        with console.status(
            f"[cyan]{spec.name}: backtesting {start} → {end} "
            f"({spec.rebalance} rebalance vs {spec.benchmark}) "
            f"over {', '.join(universe)} via {provider_name()}…",
            spinner="dots",
        ):
            result = backtest_fund(fund, start, end, fd, universe)

    payload = result.model_dump_json(indent=2)
    print(payload)
    saved = save_result(result)
    if args.out:
        Path(args.out).write_text(payload)
    m = result.metrics
    console.print(
        f"[bold]{spec.name}[/] {result.start} → {result.end}  ·  "
        f"{len(result.dates)} sessions  ·  {m.n_cycles} rebalances  ·  {m.n_orders} orders  ·  "
        f"{cost_line(m.trading_cost, m.traded_notional)}  ·  "
        f"return {m.total_return_pct:+.1%} vs {spec.benchmark} {m.benchmark_return_pct:+.1%}  ·  "
        f"sharpe {m.sharpe_ratio:.2f}  ·  max drawdown {m.max_drawdown_pct:.1%}  ·  "
        f"{meter.calls} data calls"
    )
    card = score(result.records)
    console.print(analyst_table(card))
    console.print(strategy_table(card))
    console.print(f"[dim]saved to {saved}[/]")


# ---------------------------------------------------------------------------
# paper
# ---------------------------------------------------------------------------

def _paper(args, parser: argparse.ArgumentParser, console: Console) -> None:
    if args.action == "create":
        universe = _universe(args.universe, parser)
        try:
            validate_fund_name(args.name)
            spec = load_spec(args.mandate)
        except ValueError as exc:
            parser.error(str(exc))
        try:
            directory = deploy(args.name, spec, universe, root=PAPER_DIR)
        except FileExistsError as exc:
            parser.error(str(exc))
        cadence = f"{spec.cadence_label}, {spec.window.label}" if spec.is_intraday else spec.cadence_label
        console.print(
            f"[bold]{args.name}[/] deployed at {directory}  ·  mandate {spec.name}  ·  "
            f"{', '.join(universe)}  ·  ${spec.capital:,.0f}  ·  {cadence}"
        )
        console.print(f"[dim]next: `aihf paper tick {args.name}` to run one session, `aihf paper run "
                      f"{args.name}` to leave it running, `aihf paper status {args.name}` any time[/]")
        return

    if args.action == "list":
        for directory in list_deployed(PAPER_DIR):
            print(_status_line(directory))
        return

    directory = _fund_dir(args.name, parser)

    if args.action == "tick":
        deployed = load_deployed(directory)
        with make_raw_client() as raw:
            fd = CachedDataClient(raw, live=deployed.spec.is_intraday)
            verb = "running the latest session again" if args.again else "advancing one session"
            with console.status(
                f"[cyan]{deployed.name}: {verb} over {', '.join(deployed.universe)}…", spinner="dots",
            ):
                record = (redo(directory, fd, build_fund=None) if args.again
                          else tick(directory, fd, session=args.session))
        print(record.model_dump_json(indent=2))
        console.print(_tick_summary(deployed.name, record))
        return

    if args.action == "run":
        deployed = load_deployed(directory)
        spec = deployed.spec
        cadence = f"{spec.cadence_label}, {spec.window.label}" if spec.is_intraday else spec.rebalance
        console.print(f"[bold]{deployed.name}[/] running {cadence}  ·  "
                      f"{', '.join(deployed.universe)}  ·  Ctrl-C or `aihf paper stop {deployed.name}` to stop")

        def _event(kind: str, fields: dict) -> None:
            detail = fields.get("reason") or (f"{fields.get('bars_skipped')} bars skipped" if "bars_skipped" in fields else "")
            console.print(f"[yellow]{kind}[/] {fields.get('from') or 'start'} → {fields.get('to')}  {detail}".rstrip())

        with make_raw_client() as raw:
            try:
                serve(directory, CachedDataClient(raw, live=spec.is_intraday),
                      on_record=lambda record: console.print(_tick_summary(deployed.name, record)),
                      on_event=_event)
            except RuntimeError as exc:  # already running
                console.print(f"[red]{exc}[/]")
                sys.exit(1)
        console.print(f"[dim]{deployed.name} stopped[/]")
        return

    if args.action == "stop":
        if stop_runner(directory):
            console.print(f"[green]{args.name}[/] asked to stop; it finishes the session in flight first")
        else:
            console.print(f"[dim]{args.name} is not running[/]")
        return

    if args.action == "status":
        print(_status_line(directory))
        ledger = Ledger(directory)
        latest = ledger.latest()
        if latest is not None and latest.decision is not None:
            when = "bar" if load_deployed(directory).spec.is_intraday else "close"
            print(f"  pending decision, to execute at the next {when}:")
            for ticker, weight in sorted(latest.decision.final_weights.items()):
                print(f"    {ticker}: {weight:+.2%}")
        if latest is not None and latest.positions:
            print("  book:")
            for ticker, shares in sorted(latest.positions.items()):
                print(f"    {ticker}: {shares:+d} @ {latest.marks[ticker]:,.2f}")
        return

    if args.action == "due":
        import json

        deployed = load_deployed(directory)
        ledger = Ledger(directory)
        latest = ledger.latest()
        last = None if latest is None else latest.session
        halted = ledger.halted()
        if halted:
            print(json.dumps({"due": False, "session": None, "halted": halted}))
            sys.exit(1)
        with make_raw_client() as raw:
            due_session = next_session(CachedDataClient(raw, live=deployed.spec.is_intraday), deployed.spec, last)
        payload = {"due": due_session is not None, "session": due_session, "halted": None}
        print(json.dumps(payload))
        sys.exit(0 if due_session is not None else 1)

    if args.action == "schedule":
        import json
        from datetime import datetime

        from hedge_fund.data.sessions import NEW_YORK
        from datetime import date as _date

        from hedge_fund.data.us_calendar import (
            is_fomc_decision_day,
            is_nyse_early_close,
            is_nyse_holiday,
            is_nyse_trading_day,
            next_fomc_decision_day,
            next_nyse_trading_day,
        )
        from hedge_fund.paper import following_session

        deployed = load_deployed(directory)
        ledger = Ledger(directory)
        latest = ledger.latest()
        last = None if latest is None else latest.session
        halted = ledger.halted()
        now = datetime.now(NEW_YORK)
        today = now.date()
        due_session = None
        if not halted:
            with make_raw_client() as raw:
                due_session = next_session(
                    CachedDataClient(raw, live=deployed.spec.is_intraday), deployed.spec, last
                )
        if deployed.spec.is_intraday:
            close_day = today
            early = False
        elif last:
            close_day = next_nyse_trading_day(_date.fromisoformat(str(last)[:10]))
            early = is_nyse_early_close(close_day)
        else:
            close_day = next_nyse_trading_day(today)
            early = is_nyse_early_close(close_day)
        next_fomc = next_fomc_decision_day(today)
        print(json.dumps({
            "name": deployed.name,
            "now_et": now.isoformat(),
            "today_trading_day": is_nyse_trading_day(today),
            "today_holiday": is_nyse_holiday(today),
            "today_early_close": is_nyse_early_close(today),
            "today_fomc_decision": is_fomc_decision_day(today),
            "next_fomc_decision": None if next_fomc is None else next_fomc.isoformat(),
            "next_close_hint": following_session(deployed.spec, last, now),
            "next_close_early": early,
            "suggested_cron_et": "13:30" if early else "16:30",
            "last_session": last,
            "due": due_session is not None,
            "due_session": due_session,
            "halted": halted or None,
            "cron_hint": "30 16 * * 1-5  aihf paper due NAME && aihf paper tick NAME",
            "note": "FOMC hints are messaging only; ticks still key off benchmark bars",
        }))
        return

    if args.action == "heartbeat":
        import json

        deployed = load_deployed(directory)
        ledger = Ledger(directory)
        latest = ledger.latest()
        last = None if latest is None else latest.session
        nav = None if latest is None else latest.nav
        halted = ledger.halted()
        due_session = None
        if not halted:
            with make_raw_client() as raw:
                due_session = next_session(
                    CachedDataClient(raw, live=deployed.spec.is_intraday), deployed.spec, last
                )
        pulse = {
            "name": deployed.name,
            "nav": nav,
            "last_session": last,
            "halted": halted or None,
            "due": due_session is not None,
            "due_session": due_session,
            "n_sessions": len(ledger.sessions()),
        }
        ledger.log_event("heartbeat", **{k: v for k, v in pulse.items() if k != "name"})
        print(json.dumps(pulse))
        return

    if args.action == "scorecard":
        records = Ledger(directory).records()
        if not records:
            console.print(f"[dim]{args.name} has no sessions recorded yet[/]")
            return
        card = score(records)
        print(card.model_dump_json(indent=2))
        console.print(analyst_table(card))
        console.print(strategy_table(card))
        return

    ledger = Ledger(directory)
    if args.action == "halt":
        ledger.halt(args.reason)
        console.print(f"[red]{args.name} halted:[/] {args.reason}")
    elif args.action == "resume":
        ledger.resume()
        console.print(f"[green]{args.name} resumed[/]")


def _status_line(directory: Path) -> str:
    try:
        deployed = load_deployed(directory)
    except ValueError as exc:
        return f"{directory.name:<18} unavailable: {exc}"
    ledger = Ledger(directory)
    latest = ledger.latest()
    halted = ledger.halted()
    if latest is None:
        state = f"not started  ·  ${deployed.spec.capital:,.0f}"
    else:
        ret = latest.nav / deployed.spec.capital - 1
        state = (f"{len(ledger.sessions())} sessions  ·  last {latest.session}  ·  "
                 f"NAV ${latest.nav:,.2f} ({ret:+.2%})")
    flag = f"  ·  HALTED: {halted}" if halted else ""
    running = "  ·  running" if is_running(directory) else ""
    return (f"{deployed.name:<18} {deployed.spec.name}  ·  {' '.join(deployed.universe)}  ·  "
            f"{deployed.spec.cadence_label}{running}  ·  {state}{flag}")


def _tick_summary(name: str, record: SessionRecord) -> str:
    parts = [f"[bold]{name}[/] · session {record.session} · NAV ${record.nav:,.2f}"]
    if record.executed is not None:
        costs = f", costs ${record.executed.trading_cost:,.2f}" if record.executed.trading_cost else ""
        parts.append(f"executed {len(record.executed.orders)} orders from {record.executed.as_of}{costs}")
    if record.decision is not None and record.decision.is_stopped_out:
        stop = next(c for c in record.decision.clamps if c.limit == "max_drawdown_pct")
        parts.append(f"stopped out at {stop.before:.1%} drawdown; sells everything next session")
    elif record.decision is not None:
        n_signals = sum(len(sr.signals) for sr in record.decision.strategies)
        when = "bar" if is_intraday(record.session) else "close"
        parts.append(f"decided on {n_signals} signals, {len(record.decision.clamps)} clamps; executes next {when}")
    if record.executed is None and record.decision is None:
        parts.append("marked the book; no rebalance due")
    return "  ·  ".join(parts)


if __name__ == "__main__":
    main()

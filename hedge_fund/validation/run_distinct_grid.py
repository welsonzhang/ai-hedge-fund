"""Run the structurally-distinct PBO grid against Futu OpenD (research only).

Usage::

    source .venv/bin/activate
    export HEDGE_FUND_DATA_PROVIDER=futu
    python -m hedge_fund.validation.run_distinct_grid
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from hedge_fund.backtesting import backtest_fund
from hedge_fund.data import CachedDataClient, FutuClient
from hedge_fund.fund import Fund, load_spec
from hedge_fund.signals.atr_breakout import AtrBreakoutModel
from hedge_fund.signals.atr_ratio import AtrRatioModel
from hedge_fund.signals.bollinger_z import BollingerZModel
from hedge_fund.signals.close_location import CloseLocationModel
from hedge_fund.signals.close_percentile import ClosePercentileModel
from hedge_fund.signals.overnight_gap import OvernightGapModel
from hedge_fund.signals.donchian import DonchianModel
from hedge_fund.signals.return_accel import ReturnAccelModel
from hedge_fund.signals.sma_distance import SmaDistanceModel
from hedge_fund.signals.up_streak import UpStreakModel
from hedge_fund.signals.ema_spread import EmaSpreadModel
from hedge_fund.signals.gap_fade import GapFadeModel
from hedge_fund.signals.body_ratio import BodyRatioModel
from hedge_fund.signals.lower_wick import LowerWickModel
from hedge_fund.signals.vol_contraction import VolContractionModel
from hedge_fund.signals.typical_momentum import TypicalMomentumModel
from hedge_fund.signals.range_momentum import RangeMomentumModel
from hedge_fund.signals.short_upper_wick import ShortUpperWickModel
from hedge_fund.signals.mid_momentum import MidMomentumModel
from hedge_fund.signals.high_momentum import HighMomentumModel
from hedge_fund.signals.low_momentum import LowMomentumModel
from hedge_fund.signals.open_momentum import OpenMomentumModel
from hedge_fund.signals.down_streak import DownStreakModel
from hedge_fund.signals.volume_trend import VolumeTrendModel
from hedge_fund.signals.nr7 import Nr7Model
from hedge_fund.signals.amihud import AmihudModel
from hedge_fund.signals.stochastic import StochasticModel
from hedge_fund.signals.cmf import CmfModel
from hedge_fund.signals.obv import ObvModel
from hedge_fund.signals.rsi_osc import RsiOscModel
from hedge_fund.signals.mfi import MfiModel
from hedge_fund.signals.cci import CciModel
from hedge_fund.signals.williams_r import WilliamsRModel
from hedge_fund.signals.adx import AdxModel
from hedge_fund.signals.force_index import ForceIndexModel
from hedge_fund.signals.macd import MacdModel
from hedge_fund.signals.aroon import AroonModel
from hedge_fund.signals.ultimate_osc import UltimateOscModel
from hedge_fund.signals.keltner import KeltnerModel
from hedge_fund.signals.trix import TrixModel
from hedge_fund.signals.ppo import PpoModel
from hedge_fund.signals.supertrend import SupertrendModel
from hedge_fund.signals.elder_ray import ElderRayModel
from hedge_fund.signals.dpo import DpoModel
from hedge_fund.signals.vortex import VortexModel
from hedge_fund.signals.mass_index import MassIndexModel
from hedge_fund.signals.roc import RocModel
from hedge_fund.signals.chaikin_osc import ChaikinOscModel
from hedge_fund.signals.coppock import CoppockModel
from hedge_fund.signals.fisher import FisherModel
from hedge_fund.signals.kst import KstModel
from hedge_fund.signals.cmo import CmoModel
from hedge_fund.signals.bop import BopModel
from hedge_fund.signals.emv import EmvModel
from hedge_fund.signals.awesome import AwesomeModel
from hedge_fund.signals.linreg import LinregModel
from hedge_fund.signals.qstick import QstickModel
from hedge_fund.signals.nvi import NviModel
from hedge_fund.signals.psar import PsarModel
from hedge_fund.signals.hv_rank import HvRankModel
from hedge_fund.signals.ret_z import RetZModel
from hedge_fund.signals.pvi import PviModel
from hedge_fund.signals.schaff import SchaffModel
from hedge_fund.signals.rvi import RviModel
from hedge_fund.signals.demarker import DemarkerModel
from hedge_fund.signals.ichimoku import IchimokuModel
from hedge_fund.signals.chande_fo import ChandeFoModel
from hedge_fund.signals.vwap_dist import VwapDistModel
from hedge_fund.signals.stoch_rsi import StochRsiModel
from hedge_fund.signals.intraday_intensity import IntradayIntensityModel
from hedge_fund.signals.tsi import TsiModel
from hedge_fund.signals.chaikin_vol import ChaikinVolModel
from hedge_fund.signals.pgo import PgoModel
from hedge_fund.signals.wad import WadModel
from hedge_fund.signals.smi import SmiModel
from hedge_fund.signals.connors_rsi import ConnorsRsiModel
from hedge_fund.signals.vpt import VptModel
from hedge_fund.signals.asi import AsiModel
from hedge_fund.signals.laguerre import LaguerreModel
from hedge_fund.signals.heikin import HeikinModel
from hedge_fund.signals.vol_osc import VolOscModel
from hedge_fund.signals.pivot import PivotModel
from hedge_fund.signals.rwi import RwiModel
from hedge_fund.signals.klinger import KlingerModel
from hedge_fund.signals.cog import CogModel
from hedge_fund.signals.cyber_cycle import CyberCycleModel
from hedge_fund.signals.alligator import AlligatorModel
from hedge_fund.signals.vidya import VidyaModel
from hedge_fund.signals.zlema import ZlemaModel
from hedge_fund.signals.gator import GatorModel
from hedge_fund.signals.tema import TemaModel
from hedge_fund.signals.fractal import FractalModel
from hedge_fund.signals.ad_line import AdLineModel
from hedge_fund.signals.mcginley import McginleyModel
from hedge_fund.signals.twiggs_mf import TwiggsMfModel
from hedge_fund.signals.frama import FramaModel
from hedge_fund.signals.rainbow import RainbowModel
from hedge_fund.signals.roofing import RoofingModel
from hedge_fund.signals.alma import AlmaModel
from hedge_fund.signals.bandpass import BandpassModel
from hedge_fund.signals.mama import MamaModel
from hedge_fund.signals.sinewave import SinewaveModel
from hedge_fund.signals.itrend import ItrendModel
from hedge_fund.signals.stiffness import StiffnessModel
from hedge_fund.signals.kalman import KalmanModel
from hedge_fund.signals.ttm_squeeze import TtmSqueezeModel
from hedge_fund.signals.highpass import HighpassModel
from hedge_fund.signals.vzo import VzoModel
from hedge_fund.signals.waddah import WaddahModel
from hedge_fund.signals.percent_rank import PercentRankModel
from hedge_fund.signals.dual_thrust import DualThrustModel
from hedge_fund.signals.accel_bands import AccelBandsModel
from hedge_fund.signals.choppiness import ChoppinessModel
from hedge_fund.signals.jma import JmaModel
from hedge_fund.signals.vhf import VhfModel
from hedge_fund.signals.darvas import DarvasModel
from hedge_fund.signals.twin_range import TwinRangeModel
from hedge_fund.signals.zero_lag_macd import ZeroLagMacdModel
from hedge_fund.signals.hilbert import HilbertModel
from hedge_fund.signals.projection import ProjectionModel
from hedge_fund.signals.mesa_phase import MesaPhaseModel
from hedge_fund.signals.volume_flow import VolumeFlowModel
from hedge_fund.signals.adaptive_cci import AdaptiveCciModel
from hedge_fund.signals.ravi import RaviModel
from hedge_fund.signals.ehlers_cg import EhlersCgModel
from hedge_fund.signals.price_channel import PriceChannelModel
from hedge_fund.signals.elder_therm import ElderThermModel
from hedge_fund.signals.gap_thrust import GapThrustModel
from hedge_fund.signals.fractal_dim import FractalDimModel
from hedge_fund.signals.residual_vol import ResidualVolModel
from hedge_fund.signals.correlation_break import CorrelationBreakModel
from hedge_fund.signals.residual_sharpe import ResidualSharpeModel
from hedge_fund.signals.beta_break import BetaBreakModel
from hedge_fund.signals.upside_capture import UpsideCaptureModel
from hedge_fund.signals.trend_r2 import TrendR2Model
from hedge_fund.signals.adaptive_mom import AdaptiveMomModel
from hedge_fund.signals.adv_trend import AdvTrendModel
from hedge_fund.signals.downside_capture import DownsideCaptureModel
from hedge_fund.signals.sortino import SortinoModel
from hedge_fund.signals.mom_atr import MomAtrModel
from hedge_fund.signals.omega import OmegaModel
from hedge_fund.signals.calmar import CalmarModel
from hedge_fund.signals.tail_ratio import TailRatioModel
from hedge_fund.signals.vol_ratio import VolRatioModel
from hedge_fund.signals.volume_breakout import VolumeBreakoutModel
from hedge_fund.signals.jensen_alpha import JensenAlphaModel
from hedge_fund.signals.idio_sortino import IdioSortinoModel
from hedge_fund.signals.residual_skew import ResidualSkewModel
from hedge_fund.signals.er_momentum import ErMomentumModel
from hedge_fund.signals.downside_beta import DownsideBetaModel
from hedge_fund.signals.treynor import TreynorModel
from hedge_fund.signals.coskew import CoskewModel
from hedge_fund.signals.residual_kurtosis import ResidualKurtosisModel
from hedge_fund.signals.beta_stability import BetaStabilityModel
from hedge_fund.signals.price_volume_corr import PriceVolumeCorrModel
from hedge_fund.signals.net_pressure import NetPressureModel
from hedge_fund.signals.range_expansion import RangeExpansionModel
from hedge_fund.signals.closing_strength import ClosingStrengthModel
from hedge_fund.signals.idio_slope import IdioSlopeModel
from hedge_fund.signals.overnight_drift import OvernightDriftModel
from hedge_fund.signals.intraday_mom import IntradayMomModel
from hedge_fund.signals.residual_accel import ResidualAccelModel
from hedge_fund.signals.vw_momentum import VwMomentumModel
from hedge_fund.signals.return_entropy import ReturnEntropyModel
from hedge_fund.signals.drawdown_recovery import DrawdownRecoveryModel
from hedge_fund.signals.residual_corr import ResidualCorrModel
from hedge_fund.signals.high_low_ratio import HighLowRatioModel
from hedge_fund.signals.volume_thrust import VolumeThrustModel
from hedge_fund.signals.gap_momentum import GapMomentumModel
from hedge_fund.signals.body_momentum import BodyMomentumModel
from hedge_fund.signals.spy_excess_mom import SpyExcessMomModel
from hedge_fund.signals.residual_er import ResidualErModel
from hedge_fund.signals.vp_confirm import VpConfirmModel
from hedge_fund.signals.idio_er import IdioErModel
from hedge_fund.signals.upside_resid import UpsideResidModel
from hedge_fund.signals.clv_trend import ClvTrendModel
from hedge_fund.signals.low_corr_mom import LowCorrMomModel
from hedge_fund.signals.alpha_tstat import AlphaTstatModel
from hedge_fund.signals.residual_hit import ResidualHitModel
from hedge_fund.signals.atr_squeeze_mom import AtrSqueezeMomModel
from hedge_fund.signals.resid_range import ResidRangeModel
from hedge_fund.signals.beta_adj_clv import BetaAdjClvModel
from hedge_fund.signals.resid_persistence import ResidPersistenceModel
from hedge_fund.signals.resid_skew_mom import ResidSkewMomModel
from hedge_fund.signals.ols_ir import OlsIrModel
from hedge_fund.signals.clv_volume import ClvVolumeModel
from hedge_fund.signals.downside_resid import DownsideResidModel
from hedge_fund.signals.resid_breadth import ResidBreadthModel
from hedge_fund.signals.vol_scaled_clv import VolScaledClvModel
from hedge_fund.signals.up_resid import UpResidModel
from hedge_fund.signals.volume_resid import VolumeResidModel
from hedge_fund.signals.clv_resid import ClvResidModel
from hedge_fund.signals.ols_ir_fast import OlsIrFastModel
from hedge_fund.signals.ols_sortino import OlsSortinoModel
from hedge_fund.signals.resid_slope import ResidSlopeModel
from hedge_fund.signals.resid_pos_frac import ResidPosFracModel
from hedge_fund.signals.resid_vol_contract import ResidVolContractModel
from hedge_fund.signals.resid_sum import ResidSumModel
from hedge_fund.signals.resid_ewm import ResidEwmModel
from hedge_fund.signals.resid_median import ResidMedianModel
from hedge_fund.signals.resid_sum63 import ResidSum63Model
from hedge_fund.signals.resid_sum10 import ResidSum10Model
from hedge_fund.signals.ols_calmar import OlsCalmarModel
from hedge_fund.signals.vol_resid_sum import VolResidSumModel
from hedge_fund.signals.resid_delta import ResidDeltaModel
from hedge_fund.signals.resid_ewm5 import ResidEwm5Model
from hedge_fund.signals.resid_trim import ResidTrimModel
from hedge_fund.signals.resid_winsor import ResidWinsorModel
from hedge_fund.signals.resid_hmean import ResidHmeanModel
from hedge_fund.signals.resid_iqr import ResidIqrModel
from hedge_fund.signals.resid_breakout import ResidBreakoutModel
from hedge_fund.signals.beta_resid_sum import BetaResidSumModel
from hedge_fund.signals.low_beta_mom import LowBetaMomModel
from hedge_fund.signals.rs_vol import RsVolModel
from hedge_fund.signals.dollar_thrust import DollarThrustModel
from hedge_fund.signals.turnover_mom import TurnoverMomModel
from hedge_fund.signals.up_gap_hold import UpGapHoldModel
from hedge_fund.signals.vol_scaled_mom import VolScaledMomModel
from hedge_fund.signals.resid_pos_sum import ResidPosSumModel
from hedge_fund.signals.resid_l1 import ResidL1Model
from hedge_fund.signals.resid_ewm21 import ResidEwm21Model
from hedge_fund.signals.ols_ir_mid import OlsIrMidModel
from hedge_fund.signals.resid_sum30 import ResidSum30Model
from hedge_fund.signals.resid_sum15 import ResidSum15Model
from hedge_fund.signals.ols_sortino_fast import OlsSortinoFastModel
from hedge_fund.signals.ols_sortino_mid import OlsSortinoMidModel
from hedge_fund.signals.resid_median_fast import ResidMedianFastModel
from hedge_fund.signals.resid_slope_fast import ResidSlopeFastModel
from hedge_fund.signals.resid_trim_fast import ResidTrimFastModel
from hedge_fund.signals.resid_trim_mid import ResidTrimMidModel
from hedge_fund.signals.resid_delta_fast import ResidDeltaFastModel
from hedge_fund.signals.resid_median_mid import ResidMedianMidModel
from hedge_fund.signals.efficiency_ratio import EfficiencyRatioModel
from hedge_fund.signals.mean_reversion import MeanReversionModel
from hedge_fund.signals.momentum import MomentumModel
from hedge_fund.signals.pair_distance import PairDistanceModel
from hedge_fund.signals.quality_hold import QualityHoldModel
from hedge_fund.signals.relative_volume import RelativeVolumeModel
from hedge_fund.signals.residual_momentum import ResidualMomentumModel
from hedge_fund.signals.stat_arb import StatArbModel
from hedge_fund.validation.distinct_trials import (
    DEFAULT_CHAMPION,
    DEFAULT_DISTINCT_TRIALS,
    DistinctTrialSpec,
    assert_structurally_distinct,
)
from hedge_fund.validation.gate import TrialCurve, run_validation_gate

_REPO = Path(__file__).resolve().parents[2]
_ABS_MOM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-abs-mom.yaml"
_RESIDMOM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-residmom.yaml"
_PAIR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-pair.yaml"
_QUALITY_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-quality.yaml"
_MEANREV_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-meanrev.yaml"
_STATARB_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-statarb.yaml"
_DONCHIAN_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-donchian.yaml"
_ER_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-efficiency-ratio.yaml"
_RELVOL_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-relative-volume.yaml"
_CLV_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-close-location.yaml"
_GAP_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-overnight-gap.yaml"
_ATR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-atr-breakout.yaml"
_BZ_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-bollinger-z.yaml"
_ACCEL_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-return-accel.yaml"
_SMA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-sma-distance.yaml"
_STREAK_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-up-streak.yaml"
_EMA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ema-spread.yaml"
_ATRR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-atr-ratio.yaml"
_CPCT_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-close-percentile.yaml"
_FADE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-gap-fade.yaml"
_BODY_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-body-ratio.yaml"
_WICK_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-lower-wick.yaml"
_SQUEEZE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vol-contraction.yaml"
_TYP_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-typical-momentum.yaml"
_RANGE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-range-momentum.yaml"
_SUW_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-short-upper-wick.yaml"
_MID_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-mid-momentum.yaml"
_HIGH_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-high-momentum.yaml"
_LOW_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-low-momentum.yaml"
_OPEN_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-open-momentum.yaml"
_DSTREAK_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-down-streak.yaml"
_VTREND_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-volume-trend.yaml"
_NR7_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-nr7.yaml"
_AMIHUD_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-amihud.yaml"
_STOCH_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-stochastic.yaml"
_CMF_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-cmf.yaml"
_OBV_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-obv.yaml"
_RSI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-rsi-osc.yaml"
_MFI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-mfi.yaml"
_CCI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-cci.yaml"
_WR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-williams-r.yaml"
_ADX_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-adx.yaml"
_FI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-force-index.yaml"
_MACD_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-macd.yaml"
_AROON_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-aroon.yaml"
_UO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ultimate-osc.yaml"
_KELTNER_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-keltner.yaml"
_TRIX_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-trix.yaml"
_PPO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ppo.yaml"
_ST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-supertrend.yaml"
_ERAY_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-elder-ray.yaml"
_DPO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-dpo.yaml"
_VORTEX_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vortex.yaml"
_MI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-mass-index.yaml"
_ROC_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-roc.yaml"
_CHO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-chaikin-osc.yaml"
_COPPOCK_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-coppock.yaml"
_FISHER_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-fisher.yaml"
_KST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-kst.yaml"
_CMO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-cmo.yaml"
_BOP_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-bop.yaml"
_EMV_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-emv.yaml"
_AWESOME_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-awesome.yaml"
_LINREG_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-linreg.yaml"
_QSTICK_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-qstick.yaml"
_NVI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-nvi.yaml"
_PSAR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-psar.yaml"
_HV_RANK_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-hv-rank.yaml"
_RET_Z_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ret-z.yaml"
_PVI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-pvi.yaml"
_SCHAFF_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-schaff.yaml"
_RVI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-rvi.yaml"
_DEMARKER_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-demarker.yaml"
_ICHIMOKU_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ichimoku.yaml"
_CHANDE_FO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-chande-fo.yaml"
_VWAP_DIST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vwap-dist.yaml"
_STOCH_RSI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-stoch-rsi.yaml"
_II_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ii.yaml"
_TSI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-tsi.yaml"
_CHAIKIN_VOL_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-chaikin-vol.yaml"
_PGO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-pgo.yaml"
_WAD_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-wad.yaml"
_SMI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-smi.yaml"
_CONNORS_RSI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-connors-rsi.yaml"
_VPT_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vpt.yaml"
_ASI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-asi.yaml"
_LAGUERRE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-laguerre.yaml"
_HEIKIN_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-heikin.yaml"
_VOL_OSC_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vol-osc.yaml"
_PIVOT_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-pivot.yaml"
_RWI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-rwi.yaml"
_KLINGER_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-klinger.yaml"
_COG_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-cog.yaml"
_CYBER_CYCLE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-cyber-cycle.yaml"
_ALLIGATOR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-alligator.yaml"
_VIDYA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vidya.yaml"
_ZLEMA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-zlema.yaml"
_GATOR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-gator.yaml"
_TEMA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-tema.yaml"
_FRACTAL_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-fractal.yaml"
_AD_LINE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ad-line.yaml"
_MCGINLEY_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-mcginley.yaml"
_TWIGGS_MF_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-twiggs-mf.yaml"
_FRAMA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-frama.yaml"
_RAINBOW_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-rainbow.yaml"
_ROOFING_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-roofing.yaml"
_ALMA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-alma.yaml"
_BANDPASS_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-bandpass.yaml"
_MAMA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-mama.yaml"
_SINEWAVE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-sinewave.yaml"
_ITREND_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-itrend.yaml"
_STIFFNESS_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-stiffness.yaml"
_KALMAN_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-kalman.yaml"
_TTM_SQUEEZE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ttm-squeeze.yaml"
_HIGHPASS_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-highpass.yaml"
_VZO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vzo.yaml"
_WADDAH_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-waddah.yaml"
_PERCENT_RANK_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-percent-rank.yaml"
_DUAL_THRUST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-dual-thrust.yaml"
_ACCEL_BANDS_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-accel-bands.yaml"
_CHOPPINESS_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-choppiness.yaml"
_JMA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-jma.yaml"
_VHF_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vhf.yaml"
_DARVAS_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-darvas.yaml"
_TWIN_RANGE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-twin-range.yaml"
_ZERO_LAG_MACD_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-zero-lag-macd.yaml"
_HILBERT_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-hilbert.yaml"
_PROJECTION_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-projection.yaml"
_MESA_PHASE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-mesa-phase.yaml"
_VOLUME_FLOW_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-volume-flow.yaml"
_ADAPTIVE_CCI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-adaptive-cci.yaml"
_RAVI_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ravi.yaml"
_EHLERS_CG_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ehlers-cg.yaml"
_PRICE_CHANNEL_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-price-channel.yaml"
_ELDER_THERM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-elder-therm.yaml"
_GAP_THRUST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-gap-thrust.yaml"
_FRACTAL_DIM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-fractal-dim.yaml"
_RESIDUAL_VOL_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-residual-vol.yaml"
_CORRELATION_BREAK_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-correlation-break.yaml"
_RESIDUAL_SHARPE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-residual-sharpe.yaml"
_BETA_BREAK_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-beta-break.yaml"
_UPSIDE_CAPTURE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-upside-capture.yaml"
_TREND_R2_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-trend-r2.yaml"
_ADAPTIVE_MOM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-adaptive-mom.yaml"
_ADV_TREND_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-adv-trend.yaml"
_DOWNSIDE_CAPTURE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-downside-capture.yaml"
_SORTINO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-sortino.yaml"
_MOM_ATR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-mom-atr.yaml"
_OMEGA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-omega.yaml"
_CALMAR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-calmar.yaml"
_TAIL_RATIO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-tail-ratio.yaml"
_VOL_RATIO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vol-ratio.yaml"
_VOLUME_BREAKOUT_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-volume-breakout.yaml"
_JENSEN_ALPHA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-jensen-alpha.yaml"
_IDIO_SORTINO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-idio-sortino.yaml"
_RESIDUAL_SKEW_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-residual-skew.yaml"
_ER_MOMENTUM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-er-momentum.yaml"
_DOWNSIDE_BETA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-downside-beta.yaml"
_TREYNOR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-treynor.yaml"
_COSKEW_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-coskew.yaml"
_RESIDUAL_KURTOSIS_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-residual-kurtosis.yaml"
_BETA_STABILITY_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-beta-stability.yaml"
_PRICE_VOLUME_CORR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-price-volume-corr.yaml"
_NET_PRESSURE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-net-pressure.yaml"
_RANGE_EXPANSION_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-range-expansion.yaml"
_CLOSING_STRENGTH_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-closing-strength.yaml"
_IDIO_SLOPE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-idio-slope.yaml"
_OVERNIGHT_DRIFT_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-overnight-drift.yaml"
_INTRADAY_MOM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-intraday-mom.yaml"
_RESIDUAL_ACCEL_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-residual-accel.yaml"
_VW_MOMENTUM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vw-momentum.yaml"
_RETURN_ENTROPY_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-return-entropy.yaml"
_DRAWDOWN_RECOVERY_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-drawdown-recovery.yaml"
_RESIDUAL_CORR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-residual-corr.yaml"
_HIGH_LOW_RATIO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-high-low-ratio.yaml"
_VOLUME_THRUST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-volume-thrust.yaml"
_GAP_MOMENTUM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-gap-momentum.yaml"
_BODY_MOMENTUM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-body-momentum.yaml"
_SPY_EXCESS_MOM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-spy-excess-mom.yaml"
_RESIDUAL_ER_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-residual-er.yaml"
_VP_CONFIRM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vp-confirm.yaml"
_IDIO_ER_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-idio-er.yaml"
_UPSIDE_RESID_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-upside-resid.yaml"
_CLV_TREND_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-clv-trend.yaml"
_LOW_CORR_MOM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-low-corr-mom.yaml"
_ALPHA_TSTAT_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-alpha-tstat.yaml"
_RESIDUAL_HIT_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-residual-hit.yaml"
_ATR_SQUEEZE_MOM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-atr-squeeze-mom.yaml"
_RESID_RANGE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-range.yaml"
_BETA_ADJ_CLV_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-beta-adj-clv.yaml"
_RESID_PERSISTENCE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-persistence.yaml"
_RESID_SKEW_MOM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-skew-mom.yaml"
_OLS_IR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ols-ir.yaml"
_CLV_VOLUME_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-clv-volume.yaml"
_DOWNSIDE_RESID_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-downside-resid.yaml"
_RESID_BREADTH_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-breadth.yaml"
_VOL_SCALED_CLV_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vol-scaled-clv.yaml"
_UP_RESID_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-up-resid.yaml"
_VOLUME_RESID_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-volume-resid.yaml"
_CLV_RESID_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-clv-resid.yaml"
_OLS_IR_FAST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ols-ir-fast.yaml"
_OLS_SORTINO_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ols-sortino.yaml"
_RESID_SLOPE_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-slope.yaml"
_RESID_POS_FRAC_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-pos-frac.yaml"
_RESID_VOL_CONTRACT_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-vol-contract.yaml"
_RESID_SUM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-sum.yaml"
_RESID_EWM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-ewm.yaml"
_RESID_MEDIAN_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-median.yaml"
_RESID_SUM63_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-sum63.yaml"
_RESID_SUM10_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-sum10.yaml"
_OLS_CALMAR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ols-calmar.yaml"
_VOL_RESID_SUM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vol-resid-sum.yaml"
_RESID_DELTA_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-delta.yaml"
_RESID_EWM5_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-ewm5.yaml"
_RESID_TRIM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-trim.yaml"
_RESID_WINSOR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-winsor.yaml"
_RESID_HMEAN_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-hmean.yaml"
_RESID_IQR_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-iqr.yaml"
_RESID_BREAKOUT_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-breakout.yaml"
_BETA_RESID_SUM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-beta-resid-sum.yaml"
_LOW_BETA_MOM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-low-beta-mom.yaml"
_RS_VOL_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-rs-vol.yaml"
_DOLLAR_THRUST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-dollar-thrust.yaml"
_TURNOVER_MOM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-turnover-mom.yaml"
_UP_GAP_HOLD_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-up-gap-hold.yaml"
_VOL_SCALED_MOM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-vol-scaled-mom.yaml"
_RESID_POS_SUM_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-pos-sum.yaml"
_RESID_L1_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-l1.yaml"
_RESID_EWM21_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-ewm21.yaml"
_OLS_IR_MID_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ols-ir-mid.yaml"
_RESID_SUM30_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-sum30.yaml"
_RESID_SUM15_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-sum15.yaml"
_OLS_SORTINO_FAST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ols-sortino-fast.yaml"
_OLS_SORTINO_MID_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-ols-sortino-mid.yaml"
_RESID_MEDIAN_FAST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-median-fast.yaml"
_RESID_SLOPE_FAST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-slope-fast.yaml"
_RESID_TRIM_FAST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-trim-fast.yaml"
_RESID_TRIM_MID_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-trim-mid.yaml"
_RESID_DELTA_FAST_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-delta-fast.yaml"
_RESID_MEDIAN_MID_MANDATE = _REPO / "docs/rsi/mandates/sim-1m-resid-median-mid.yaml"
_US20 = _REPO / "docs/rsi/universes/us20.yaml"
_US50 = _REPO / "docs/rsi/universes/us50.yaml"


def _tickers(path: Path) -> list[str]:
    return list(yaml.safe_load(path.read_text())["tickers"])


def _fund_for(spec_path: Path, trial: DistinctTrialSpec) -> Fund:
    fund = Fund(load_spec(spec_path), blind=True)
    _sspec, models = fund.strategies[0]
    if trial.kind == "momentum":
        lookback = 120 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale_kw = {} if trial.scale is None else {"scale": float(trial.scale)}
        skip_kw = {} if trial.skip_days is None else {"skip_days": int(trial.skip_days)}
        models[0] = MomentumModel(
            lookback_days=lookback,
            tilt=tilt,
            halflife_days=trial.halflife_days,
            **scale_kw,
            **skip_kw,
        )
    elif trial.kind == "residual_momentum":
        lookback = 120 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale_kw = {} if trial.scale is None else {"scale": float(trial.scale)}
        skip_kw = {} if trial.skip_days is None else {"skip_days": int(trial.skip_days)}
        models[0] = ResidualMomentumModel(
            lookback_days=lookback,
            tilt=tilt,
            halflife_days=trial.halflife_days,
            **scale_kw,
            **skip_kw,
        )
    elif trial.kind == "pair_distance":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        models[0] = PairDistanceModel(lookback_days=lookback, tilt=tilt)
    elif trial.kind == "mean_reversion":
        lookback = 5 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        models[0] = MeanReversionModel(lookback_days=lookback, tilt=tilt)
    elif trial.kind == "stat_arb":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale_kw = {} if trial.scale is None else {"scale": float(trial.scale)}
        models[0] = StatArbModel(
            lookback_days=lookback,
            tilt=tilt,
            halflife_days=trial.halflife_days,
            **scale_kw,
        )
    elif trial.kind == "quality_hold":
        # Keep constructor defaults; env veto stays off for research grids.
        models[0] = QualityHoldModel()
    elif trial.kind == "donchian":
        lookback = 55 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        models[0] = DonchianModel(lookback_days=lookback, tilt=tilt, soft_floor=0.95)
    elif trial.kind == "efficiency_ratio":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        models[0] = EfficiencyRatioModel(lookback_days=lookback, tilt=tilt)
    elif trial.kind == "relative_volume":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        models[0] = RelativeVolumeModel(
            lookback_days=lookback, tilt=tilt, min_rel_volume=1.5
        )
    elif trial.kind == "close_location":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        models[0] = CloseLocationModel(lookback_days=lookback, tilt=tilt)
    elif trial.kind == "overnight_gap":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale_kw = {} if trial.scale is None else {"scale": float(trial.scale)}
        models[0] = OvernightGapModel(tilt=tilt, **scale_kw)
    elif trial.kind == "atr_breakout":
        lookback = 55 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        models[0] = AtrBreakoutModel(
            lookback_days=lookback, atr_days=14, tilt=tilt, soft_floor=0.95, min_atr_ratio=1.1
        )
    elif trial.kind == "bollinger_z":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 2.0 if trial.scale is None else float(trial.scale)
        models[0] = BollingerZModel(lookback_days=lookback, tilt=tilt, scale=scale)
    elif trial.kind == "return_accel":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.10 if trial.scale is None else float(trial.scale)
        models[0] = ReturnAccelModel(lookback_days=lookback, tilt=tilt, scale=scale)
    elif trial.kind == "sma_distance":
        lookback = 50 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.05 if trial.scale is None else float(trial.scale)
        models[0] = SmaDistanceModel(lookback_days=lookback, tilt=tilt, scale=scale)
    elif trial.kind == "up_streak":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 5.0 if trial.scale is None else float(trial.scale)
        models[0] = UpStreakModel(tilt=tilt, scale=scale)
    elif trial.kind == "ema_spread":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.03 if trial.scale is None else float(trial.scale)
        models[0] = EmaSpreadModel(tilt=tilt, scale=scale)
    elif trial.kind == "atr_ratio":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.0 if trial.scale is None else float(trial.scale)
        models[0] = AtrRatioModel(tilt=tilt, scale=scale, min_atr_ratio=1.0)
    elif trial.kind == "close_percentile":
        lookback = 55 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        models[0] = ClosePercentileModel(lookback_days=lookback, tilt=tilt, min_percentile=0.5)
    elif trial.kind == "gap_fade":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = GapFadeModel(tilt=tilt, scale=scale)
    elif trial.kind == "body_ratio":
        lookback = 5 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        models[0] = BodyRatioModel(lookback_days=lookback, tilt=tilt, min_body=0.3)
    elif trial.kind == "lower_wick":
        lookback = 5 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        models[0] = LowerWickModel(lookback_days=lookback, tilt=tilt, min_wick=0.2)
    elif trial.kind == "vol_contraction":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = VolContractionModel(tilt=tilt, scale=scale, max_atr_ratio=1.0)
    elif trial.kind == "typical_momentum":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.20 if trial.scale is None else float(trial.scale)
        models[0] = TypicalMomentumModel(lookback_days=lookback, tilt=tilt, scale=scale)
    elif trial.kind == "range_momentum":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = RangeMomentumModel(lookback_days=lookback, tilt=tilt, scale=scale)
    elif trial.kind == "short_upper_wick":
        lookback = 5 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        models[0] = ShortUpperWickModel(lookback_days=lookback, tilt=tilt, max_upper=0.25)
    elif trial.kind == "mid_momentum":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.20 if trial.scale is None else float(trial.scale)
        models[0] = MidMomentumModel(lookback_days=lookback, tilt=tilt, scale=scale)
    elif trial.kind == "high_momentum":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.20 if trial.scale is None else float(trial.scale)
        models[0] = HighMomentumModel(lookback_days=lookback, tilt=tilt, scale=scale)
    elif trial.kind == "low_momentum":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.20 if trial.scale is None else float(trial.scale)
        models[0] = LowMomentumModel(lookback_days=lookback, tilt=tilt, scale=scale)
    elif trial.kind == "open_momentum":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.20 if trial.scale is None else float(trial.scale)
        models[0] = OpenMomentumModel(lookback_days=lookback, tilt=tilt, scale=scale)
    elif trial.kind == "down_streak":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 5.0 if trial.scale is None else float(trial.scale)
        models[0] = DownStreakModel(tilt=tilt, scale=scale, min_streak=2)
    elif trial.kind == "volume_trend":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = VolumeTrendModel(tilt=tilt, scale=scale, min_ratio=1.0)
    elif trial.kind == "nr7":
        lookback = 7 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        models[0] = Nr7Model(lookback_days=lookback, tilt=tilt, require_upper_half=True)
    elif trial.kind == "amihud":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = AmihudModel(lookback_days=lookback, tilt=tilt, scale=scale, max_ratio=1.0)
    elif trial.kind == "stochastic":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.30 if trial.scale is None else float(trial.scale)
        models[0] = StochasticModel(lookback_days=lookback, tilt=tilt, scale=scale, max_k=0.30)
    elif trial.kind == "cmf":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.20 if trial.scale is None else float(trial.scale)
        models[0] = CmfModel(lookback_days=lookback, tilt=tilt, scale=scale, min_cmf=0.0)
    elif trial.kind == "obv":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.20 if trial.scale is None else float(trial.scale)
        models[0] = ObvModel(lookback_days=lookback, tilt=tilt, scale=scale)
    elif trial.kind == "rsi_osc":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 30.0 if trial.scale is None else float(trial.scale)
        models[0] = RsiOscModel(lookback_days=lookback, tilt=tilt, scale=scale, max_rsi=30.0)
    elif trial.kind == "mfi":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 30.0 if trial.scale is None else float(trial.scale)
        models[0] = MfiModel(lookback_days=lookback, tilt=tilt, scale=scale, max_mfi=30.0)
    elif trial.kind == "cci":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 100.0 if trial.scale is None else float(trial.scale)
        models[0] = CciModel(lookback_days=lookback, tilt=tilt, scale=scale, max_cci=-100.0)
    elif trial.kind == "williams_r":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 20.0 if trial.scale is None else float(trial.scale)
        models[0] = WilliamsRModel(lookback_days=lookback, tilt=tilt, scale=scale, max_r=-80.0)
    elif trial.kind == "adx":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 25.0 if trial.scale is None else float(trial.scale)
        models[0] = AdxModel(lookback_days=lookback, tilt=tilt, scale=scale, min_adx=25.0)
    elif trial.kind == "force_index":
        lookback = 13 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = ForceIndexModel(lookback_days=lookback, tilt=tilt, scale=scale, max_fi=0.0)
    elif trial.kind == "macd":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = MacdModel(tilt=tilt, scale=scale, max_hist=0.0)
    elif trial.kind == "aroon":
        lookback = 25 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 30.0 if trial.scale is None else float(trial.scale)
        models[0] = AroonModel(lookback_days=lookback, tilt=tilt, scale=scale, min_aroon=70.0)
    elif trial.kind == "ultimate_osc":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 30.0 if trial.scale is None else float(trial.scale)
        models[0] = UltimateOscModel(tilt=tilt, scale=scale, max_uo=30.0)
    elif trial.kind == "keltner":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = KeltnerModel(lookback_days=lookback, tilt=tilt, scale=scale, atr_mult=1.5)
    elif trial.kind == "trix":
        lookback = 15 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.005 if trial.scale is None else float(trial.scale)
        models[0] = TrixModel(lookback_days=lookback, tilt=tilt, scale=scale, min_trix=0.0)
    elif trial.kind == "ppo":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 2.0 if trial.scale is None else float(trial.scale)
        models[0] = PpoModel(tilt=tilt, scale=scale, min_ppo=0.0)
    elif trial.kind == "supertrend":
        lookback = 10 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.05 if trial.scale is None else float(trial.scale)
        models[0] = SupertrendModel(lookback_days=lookback, tilt=tilt, scale=scale, atr_mult=3.0)
    elif trial.kind == "elder_ray":
        lookback = 13 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.03 if trial.scale is None else float(trial.scale)
        models[0] = ElderRayModel(lookback_days=lookback, tilt=tilt, scale=scale, min_bull=0.0)
    elif trial.kind == "dpo":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.05 if trial.scale is None else float(trial.scale)
        models[0] = DpoModel(lookback_days=lookback, tilt=tilt, scale=scale, max_dpo=0.0)
    elif trial.kind == "vortex":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.3 if trial.scale is None else float(trial.scale)
        models[0] = VortexModel(lookback_days=lookback, tilt=tilt, scale=scale, min_diff=0.0)
    elif trial.kind == "mass_index":
        lookback = 25 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 3.0 if trial.scale is None else float(trial.scale)
        models[0] = MassIndexModel(lookback_days=lookback, tilt=tilt, scale=scale, min_mi=27.0)
    elif trial.kind == "roc":
        lookback = 12 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.10 if trial.scale is None else float(trial.scale)
        models[0] = RocModel(lookback_days=lookback, tilt=tilt, scale=scale, min_roc=0.0)
    elif trial.kind == "chaikin_osc":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.0 if trial.scale is None else float(trial.scale)
        models[0] = ChaikinOscModel(tilt=tilt, scale=scale, max_osc=0.0)
    elif trial.kind == "coppock":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.05 if trial.scale is None else float(trial.scale)
        models[0] = CoppockModel(tilt=tilt, scale=scale, min_coppock=0.0)
    elif trial.kind == "fisher":
        lookback = 10 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 2.0 if trial.scale is None else float(trial.scale)
        models[0] = FisherModel(lookback_days=lookback, tilt=tilt, scale=scale, max_fisher=0.0)
    elif trial.kind == "kst":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.05 if trial.scale is None else float(trial.scale)
        models[0] = KstModel(tilt=tilt, scale=scale, min_kst=0.0)
    elif trial.kind == "cmo":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 50.0 if trial.scale is None else float(trial.scale)
        models[0] = CmoModel(lookback_days=lookback, tilt=tilt, scale=scale, min_cmo=0.0)
    elif trial.kind == "bop":
        smooth = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = BopModel(smooth_days=smooth, tilt=tilt, scale=scale, min_bop=0.0)
    elif trial.kind == "emv":
        smooth = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.0 if trial.scale is None else float(trial.scale)
        models[0] = EmvModel(smooth_days=smooth, tilt=tilt, scale=scale, min_emv=0.0)
    elif trial.kind == "awesome":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 5.0 if trial.scale is None else float(trial.scale)
        models[0] = AwesomeModel(tilt=tilt, scale=scale, min_ao=0.0)
    elif trial.kind == "linreg":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = LinregModel(lookback_days=lookback, tilt=tilt, scale=scale, min_slope=0.0)
    elif trial.kind == "qstick":
        lookback = 10 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 2.0 if trial.scale is None else float(trial.scale)
        models[0] = QstickModel(lookback_days=lookback, tilt=tilt, scale=scale, max_qstick=0.0)
    elif trial.kind == "nvi":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.05 if trial.scale is None else float(trial.scale)
        models[0] = NviModel(lookback_days=lookback, tilt=tilt, scale=scale, min_nvi_chg=0.0)
    elif trial.kind == "psar":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.05 if trial.scale is None else float(trial.scale)
        models[0] = PsarModel(tilt=tilt, scale=scale, min_gap=0.0)
    elif trial.kind == "hv_rank":
        vol_days = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.3 if trial.scale is None else float(trial.scale)
        models[0] = HvRankModel(vol_days=vol_days, tilt=tilt, scale=scale, max_rank=0.3)
    elif trial.kind == "ret_z":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.5 if trial.scale is None else float(trial.scale)
        models[0] = RetZModel(lookback_days=lookback, tilt=tilt, scale=scale, max_z=0.0)
    elif trial.kind == "pvi":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.05 if trial.scale is None else float(trial.scale)
        models[0] = PviModel(lookback_days=lookback, tilt=tilt, scale=scale, min_pvi_chg=0.0)
    elif trial.kind == "schaff":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.25 if trial.scale is None else float(trial.scale)
        cycle = 10 if trial.lookback_days is None else int(trial.lookback_days)
        models[0] = SchaffModel(cycle_days=cycle, tilt=tilt, scale=scale, max_stc=0.25)
    elif trial.kind == "rvi":
        lookback = 10 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = RviModel(lookback_days=lookback, tilt=tilt, scale=scale, min_rvi=0.0)
    elif trial.kind == "demarker":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.30 if trial.scale is None else float(trial.scale)
        models[0] = DemarkerModel(lookback_days=lookback, tilt=tilt, scale=scale, max_dem=0.30)
    elif trial.kind == "ichimoku":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.03 if trial.scale is None else float(trial.scale)
        models[0] = IchimokuModel(tilt=tilt, scale=scale, min_spread=0.0)
    elif trial.kind == "chande_fo":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 2.0 if trial.scale is None else float(trial.scale)
        models[0] = ChandeFoModel(lookback_days=lookback, tilt=tilt, scale=scale, max_cfo=0.0)
    elif trial.kind == "vwap_dist":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.03 if trial.scale is None else float(trial.scale)
        models[0] = VwapDistModel(lookback_days=lookback, tilt=tilt, scale=scale, max_dist=0.0)
    elif trial.kind == "stoch_rsi":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.20 if trial.scale is None else float(trial.scale)
        models[0] = StochRsiModel(
            rsi_days=lookback, stoch_days=lookback, tilt=tilt, scale=scale, max_k=0.20
        )
    elif trial.kind == "intraday_intensity":
        lookback = 21 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = IntradayIntensityModel(
            lookback_days=lookback, tilt=tilt, scale=scale, min_ii=0.0
        )
    elif trial.kind == "tsi":
        lookback = 25 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 25.0 if trial.scale is None else float(trial.scale)
        models[0] = TsiModel(
            long_days=lookback, short_days=13, tilt=tilt, scale=scale, min_tsi=0.0
        )
    elif trial.kind == "chaikin_vol":
        lookback = 10 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.15 if trial.scale is None else float(trial.scale)
        models[0] = ChaikinVolModel(
            ema_days=lookback, roc_days=lookback, tilt=tilt, scale=scale, max_cv=0.0
        )
    elif trial.kind == "pgo":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.5 if trial.scale is None else float(trial.scale)
        models[0] = PgoModel(lookback_days=lookback, tilt=tilt, scale=scale, min_pgo=0.0)
    elif trial.kind == "wad":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 5.0 if trial.scale is None else float(trial.scale)
        models[0] = WadModel(lookback_days=lookback, tilt=tilt, scale=scale, min_delta=0.0)
    elif trial.kind == "smi":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 40.0 if trial.scale is None else float(trial.scale)
        models[0] = SmiModel(
            lookback_days=lookback, smooth_days=5, tilt=tilt, scale=scale, max_smi=-20.0
        )
    elif trial.kind == "connors_rsi":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 20.0 if trial.scale is None else float(trial.scale)
        models[0] = ConnorsRsiModel(tilt=tilt, scale=scale, max_crsi=20.0)
    elif trial.kind == "vpt":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 5.0 if trial.scale is None else float(trial.scale)
        models[0] = VptModel(lookback_days=lookback, tilt=tilt, scale=scale, min_delta=0.0)
    elif trial.kind == "asi":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 10.0 if trial.scale is None else float(trial.scale)
        models[0] = AsiModel(lookback_days=lookback, tilt=tilt, scale=scale, min_delta=0.0)
    elif trial.kind == "laguerre":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 20.0 if trial.scale is None else float(trial.scale)
        models[0] = LaguerreModel(tilt=tilt, scale=scale, max_lrsi=20.0, gamma=0.5)
    elif trial.kind == "heikin":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.08 if trial.scale is None else float(trial.scale)
        models[0] = HeikinModel(lookback_days=lookback, tilt=tilt, scale=scale, min_roc=0.0)
    elif trial.kind == "vol_osc":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.30 if trial.scale is None else float(trial.scale)
        models[0] = VolOscModel(tilt=tilt, scale=scale, min_vo=0.0)
    elif trial.kind == "pivot":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.03 if trial.scale is None else float(trial.scale)
        models[0] = PivotModel(tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "rwi":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.0 if trial.scale is None else float(trial.scale)
        models[0] = RwiModel(lookback_days=lookback, tilt=tilt, scale=scale, min_rwi=1.0)
    elif trial.kind == "klinger":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1e7 if trial.scale is None else float(trial.scale)
        models[0] = KlingerModel(tilt=tilt, scale=scale, min_kvo=0.0)
    elif trial.kind == "cog":
        lookback = 10 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 2.0 if trial.scale is None else float(trial.scale)
        models[0] = CogModel(lookback_days=lookback, tilt=tilt, scale=scale, max_cg=-3.0)
    elif trial.kind == "cyber_cycle":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = CyberCycleModel(tilt=tilt, scale=scale, max_cycle=0.0, alpha=0.07)
    elif trial.kind == "alligator":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = AlligatorModel(tilt=tilt, scale=scale, min_spread=0.0)
    elif trial.kind == "vidya":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.05 if trial.scale is None else float(trial.scale)
        models[0] = VidyaModel(lookback_days=lookback, tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "zlema":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.04 if trial.scale is None else float(trial.scale)
        models[0] = ZlemaModel(lookback_days=lookback, tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "gator":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.005 if trial.scale is None else float(trial.scale)
        models[0] = GatorModel(tilt=tilt, scale=scale, min_expand=0.0)
    elif trial.kind == "tema":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.04 if trial.scale is None else float(trial.scale)
        models[0] = TemaModel(lookback_days=lookback, tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "fractal":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.03 if trial.scale is None else float(trial.scale)
        models[0] = FractalModel(tilt=tilt, scale=scale, min_break=0.0)
    elif trial.kind == "ad_line":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = AdLineModel(lookback_days=lookback, tilt=tilt, scale=scale, min_slope=0.0)
    elif trial.kind == "mcginley":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.04 if trial.scale is None else float(trial.scale)
        models[0] = McginleyModel(lookback_days=lookback, tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "twiggs_mf":
        lookback = 21 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.3 if trial.scale is None else float(trial.scale)
        models[0] = TwiggsMfModel(lookback_days=lookback, tilt=tilt, scale=scale, min_tmf=0.0)
    elif trial.kind == "frama":
        lookback = 16 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.04 if trial.scale is None else float(trial.scale)
        models[0] = FramaModel(lookback_days=lookback, tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "rainbow":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = RainbowModel(tilt=tilt, scale=scale, min_spread=0.0)
    elif trial.kind == "roofing":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = RoofingModel(tilt=tilt, scale=scale, min_roof=0.0)
    elif trial.kind == "alma":
        lookback = 9 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.04 if trial.scale is None else float(trial.scale)
        models[0] = AlmaModel(lookback_days=lookback, tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "bandpass":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = BandpassModel(tilt=tilt, scale=scale, min_bp=0.0)
    elif trial.kind == "mama":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.04 if trial.scale is None else float(trial.scale)
        models[0] = MamaModel(tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "sinewave":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = SinewaveModel(tilt=tilt, scale=scale, min_sine=0.0)
    elif trial.kind == "itrend":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.04 if trial.scale is None else float(trial.scale)
        models[0] = ItrendModel(lookback_days=lookback, tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "stiffness":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.3 if trial.scale is None else float(trial.scale)
        models[0] = StiffnessModel(lookback_days=lookback, tilt=tilt, scale=scale, min_stiff=0.5)
    elif trial.kind == "kalman":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.04 if trial.scale is None else float(trial.scale)
        models[0] = KalmanModel(tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "ttm_squeeze":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = TtmSqueezeModel(tilt=tilt, scale=scale, min_mom=0.0)
    elif trial.kind == "highpass":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = HighpassModel(tilt=tilt, scale=scale, min_hp=0.0)
    elif trial.kind == "vzo":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 40.0 if trial.scale is None else float(trial.scale)
        models[0] = VzoModel(lookback_days=lookback, tilt=tilt, scale=scale, min_vzo=0.0)
    elif trial.kind == "waddah":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.0 if trial.scale is None else float(trial.scale)
        models[0] = WaddahModel(tilt=tilt, scale=scale, min_excess=0.0)
    elif trial.kind == "percent_rank":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.4 if trial.scale is None else float(trial.scale)
        models[0] = PercentRankModel(lookback_days=lookback, tilt=tilt, scale=scale, min_rank=0.5)
    elif trial.kind == "dual_thrust":
        lookback = 4 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = DualThrustModel(lookback_days=lookback, tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "accel_bands":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = AccelBandsModel(lookback_days=lookback, tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "choppiness":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.3 if trial.scale is None else float(trial.scale)
        models[0] = ChoppinessModel(lookback_days=lookback, tilt=tilt, scale=scale, min_trend=0.4)
    elif trial.kind == "jma":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.04 if trial.scale is None else float(trial.scale)
        models[0] = JmaModel(lookback_days=lookback, tilt=tilt, scale=scale, min_dist=0.0)
    elif trial.kind == "vhf":
        lookback = 28 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.3 if trial.scale is None else float(trial.scale)
        models[0] = VhfModel(lookback_days=lookback, tilt=tilt, scale=scale, min_vhf=0.3)
    elif trial.kind == "darvas":
        form = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.15 if trial.scale is None else float(trial.scale)
        models[0] = DarvasModel(form_days=form, tilt=tilt, scale=scale, min_excess=0.0)
    elif trial.kind == "twin_range":
        lookback = 27 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = TwinRangeModel(lookback_days=lookback, tilt=tilt, scale=scale, min_excess=0.0)
    elif trial.kind == "zero_lag_macd":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.005 if trial.scale is None else float(trial.scale)
        models[0] = ZeroLagMacdModel(tilt=tilt, scale=scale, min_hist=0.0)
    elif trial.kind == "hilbert":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = HilbertModel(tilt=tilt, scale=scale, min_disc=0.0)
    elif trial.kind == "projection":
        lookback = 14 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.0 if trial.scale is None else float(trial.scale)
        models[0] = ProjectionModel(lookback_days=lookback, tilt=tilt, scale=scale, min_z=0.0)
    elif trial.kind == "mesa_phase":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.2 if trial.scale is None else float(trial.scale)
        models[0] = MesaPhaseModel(tilt=tilt, scale=scale, min_dphase=0.0)
    elif trial.kind == "volume_flow":
        lookback = 26 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.3 if trial.scale is None else float(trial.scale)
        models[0] = VolumeFlowModel(lookback_days=lookback, tilt=tilt, scale=scale, min_vfi=0.0)
    elif trial.kind == "adaptive_cci":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 100.0 if trial.scale is None else float(trial.scale)
        models[0] = AdaptiveCciModel(tilt=tilt, scale=scale, min_cci=50.0)
    elif trial.kind == "ravi":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.05 if trial.scale is None else float(trial.scale)
        models[0] = RaviModel(tilt=tilt, scale=scale, min_ravi=0.01)
    elif trial.kind == "ehlers_cg":
        lookback = 10 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 2.0 if trial.scale is None else float(trial.scale)
        models[0] = EhlersCgModel(lookback_days=lookback, tilt=tilt, scale=scale, min_cg=-6.0)
    elif trial.kind == "price_channel":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = PriceChannelModel(lookback_days=lookback, tilt=tilt, scale=scale, min_pos=0.0)
    elif trial.kind == "elder_therm":
        lookback = 22 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = ElderThermModel(lookback_days=lookback, tilt=tilt, scale=scale, min_cool=0.0)
    elif trial.kind == "gap_thrust":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = GapThrustModel(tilt=tilt, scale=scale, min_gap=0.005, min_thrust=0.6)
    elif trial.kind == "fractal_dim":
        lookback = 50 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.4 if trial.scale is None else float(trial.scale)
        models[0] = FractalDimModel(lookback_days=lookback, tilt=tilt, scale=scale, max_fd=1.6)
    elif trial.kind == "residual_vol":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.015 if trial.scale is None else float(trial.scale)
        models[0] = ResidualVolModel(lookback_days=lookback, tilt=tilt, scale=scale, max_vol=0.025)
    elif trial.kind == "correlation_break":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = CorrelationBreakModel(lookback_days=lookback, tilt=tilt, scale=scale, max_corr=0.5)
    elif trial.kind == "residual_sharpe":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.15 if trial.scale is None else float(trial.scale)
        models[0] = ResidualSharpeModel(lookback_days=lookback, tilt=tilt, scale=scale, min_ir=0.05)
    elif trial.kind == "beta_break":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = BetaBreakModel(lookback_days=lookback, tilt=tilt, scale=scale, max_beta=0.7)
    elif trial.kind == "upside_capture":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = UpsideCaptureModel(lookback_days=lookback, tilt=tilt, scale=scale, min_capture=1.0)
    elif trial.kind == "trend_r2":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.4 if trial.scale is None else float(trial.scale)
        models[0] = TrendR2Model(lookback_days=lookback, tilt=tilt, scale=scale, min_r2=0.5)
    elif trial.kind == "adaptive_mom":
        er_period = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.15 if trial.scale is None else float(trial.scale)
        models[0] = AdaptiveMomModel(er_period=er_period, tilt=tilt, scale=scale, min_ret=0.0)
    elif trial.kind == "adv_trend":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.3 if trial.scale is None else float(trial.scale)
        models[0] = AdvTrendModel(tilt=tilt, scale=scale, min_ratio=1.0)
    elif trial.kind == "downside_capture":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.4 if trial.scale is None else float(trial.scale)
        models[0] = DownsideCaptureModel(lookback_days=lookback, tilt=tilt, scale=scale, max_capture=0.9)
    elif trial.kind == "sortino":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.2 if trial.scale is None else float(trial.scale)
        models[0] = SortinoModel(lookback_days=lookback, tilt=tilt, scale=scale, min_sortino=0.05)
    elif trial.kind == "mom_atr":
        mom_days = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 2.0 if trial.scale is None else float(trial.scale)
        models[0] = MomAtrModel(mom_days=mom_days, tilt=tilt, scale=scale, min_score=0.5)
    elif trial.kind == "omega":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.0 if trial.scale is None else float(trial.scale)
        models[0] = OmegaModel(lookback_days=lookback, tilt=tilt, scale=scale, min_omega=1.2)
    elif trial.kind == "calmar":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 3.0 if trial.scale is None else float(trial.scale)
        models[0] = CalmarModel(lookback_days=lookback, tilt=tilt, scale=scale, min_calmar=1.0)
    elif trial.kind == "tail_ratio":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.0 if trial.scale is None else float(trial.scale)
        models[0] = TailRatioModel(lookback_days=lookback, tilt=tilt, scale=scale, min_ratio=1.0)
    elif trial.kind == "vol_ratio":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = VolRatioModel(lookback_days=lookback, tilt=tilt, scale=scale, max_ratio=1.0)
    elif trial.kind == "volume_breakout":
        adv_days = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.0 if trial.scale is None else float(trial.scale)
        models[0] = VolumeBreakoutModel(adv_days=adv_days, tilt=tilt, scale=scale, min_rel_vol=1.5, min_clv=0.6)
    elif trial.kind == "jensen_alpha":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.002 if trial.scale is None else float(trial.scale)
        models[0] = JensenAlphaModel(lookback_days=lookback, tilt=tilt, scale=scale, min_alpha=0.0005)
    elif trial.kind == "idio_sortino":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.2 if trial.scale is None else float(trial.scale)
        models[0] = IdioSortinoModel(lookback_days=lookback, tilt=tilt, scale=scale, min_score=0.05)
    elif trial.kind == "residual_skew":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.0 if trial.scale is None else float(trial.scale)
        models[0] = ResidualSkewModel(lookback_days=lookback, tilt=tilt, scale=scale, min_skew=0.2)
    elif trial.kind == "er_momentum":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.10 if trial.scale is None else float(trial.scale)
        models[0] = ErMomentumModel(lookback_days=lookback, tilt=tilt, scale=scale, min_score=0.02)
    elif trial.kind == "downside_beta":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.4 if trial.scale is None else float(trial.scale)
        models[0] = DownsideBetaModel(lookback_days=lookback, tilt=tilt, scale=scale, max_beta=0.9)
    elif trial.kind == "treynor":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.002 if trial.scale is None else float(trial.scale)
        models[0] = TreynorModel(lookback_days=lookback, tilt=tilt, scale=scale, min_treynor=0.0005)
    elif trial.kind == "coskew":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = CoskewModel(lookback_days=lookback, tilt=tilt, scale=scale, max_coskew=0.0)
    elif trial.kind == "residual_kurtosis":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 2.0 if trial.scale is None else float(trial.scale)
        models[0] = ResidualKurtosisModel(lookback_days=lookback, tilt=tilt, scale=scale, max_kurt=1.0)
    elif trial.kind == "beta_stability":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.3 if trial.scale is None else float(trial.scale)
        models[0] = BetaStabilityModel(lookback_days=lookback, tilt=tilt, scale=scale, min_stability=0.7)
    elif trial.kind == "price_volume_corr":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.4 if trial.scale is None else float(trial.scale)
        models[0] = PriceVolumeCorrModel(lookback_days=lookback, tilt=tilt, scale=scale, min_corr=0.15)
    elif trial.kind == "net_pressure":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.25 if trial.scale is None else float(trial.scale)
        models[0] = NetPressureModel(lookback_days=lookback, tilt=tilt, scale=scale, min_pressure=0.05)
    elif trial.kind == "range_expansion":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.8 if trial.scale is None else float(trial.scale)
        models[0] = RangeExpansionModel(lookback_days=lookback, tilt=tilt, scale=scale, min_ratio=1.2)
    elif trial.kind == "closing_strength":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.4 if trial.scale is None else float(trial.scale)
        models[0] = ClosingStrengthModel(lookback_days=lookback, tilt=tilt, scale=scale, min_clv=0.1)
    elif trial.kind == "idio_slope":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.001 if trial.scale is None else float(trial.scale)
        models[0] = IdioSlopeModel(lookback_days=lookback, tilt=tilt, scale=scale, min_slope=0.0002)
    elif trial.kind == "overnight_drift":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.002 if trial.scale is None else float(trial.scale)
        models[0] = OvernightDriftModel(lookback_days=lookback, tilt=tilt, scale=scale, min_drift=0.0005)
    elif trial.kind == "intraday_mom":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.003 if trial.scale is None else float(trial.scale)
        models[0] = IntradayMomModel(lookback_days=lookback, tilt=tilt, scale=scale, min_mom=0.0005)
    elif trial.kind == "residual_accel":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.001 if trial.scale is None else float(trial.scale)
        models[0] = ResidualAccelModel(lookback_days=lookback, tilt=tilt, scale=scale, min_accel=0.0002)
    elif trial.kind == "vw_momentum":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.01 if trial.scale is None else float(trial.scale)
        models[0] = VwMomentumModel(lookback_days=lookback, tilt=tilt, scale=scale, min_mom=0.001)
    elif trial.kind == "return_entropy":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.4 if trial.scale is None else float(trial.scale)
        models[0] = ReturnEntropyModel(lookback_days=lookback, tilt=tilt, scale=scale, max_entropy=0.9)
    elif trial.kind == "drawdown_recovery":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.4 if trial.scale is None else float(trial.scale)
        models[0] = DrawdownRecoveryModel(lookback_days=lookback, tilt=tilt, scale=scale, min_recovery=0.5)
    elif trial.kind == "residual_corr":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.3 if trial.scale is None else float(trial.scale)
        models[0] = ResidualCorrModel(lookback_days=lookback, tilt=tilt, scale=scale, max_ac1=-0.05)
    elif trial.kind == "high_low_ratio":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.08 if trial.scale is None else float(trial.scale)
        models[0] = HighLowRatioModel(lookback_days=lookback, tilt=tilt, scale=scale, min_score=0.02)
    elif trial.kind == "volume_thrust":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.2 if trial.scale is None else float(trial.scale)
        models[0] = VolumeThrustModel(lookback_days=lookback, tilt=tilt, scale=scale, min_thrust=0.55)
    elif trial.kind == "gap_momentum":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.04 if trial.scale is None else float(trial.scale)
        models[0] = GapMomentumModel(lookback_days=lookback, tilt=tilt, scale=scale, min_gap=0.01)
    elif trial.kind == "body_momentum":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.25 if trial.scale is None else float(trial.scale)
        models[0] = BodyMomentumModel(lookback_days=lookback, tilt=tilt, scale=scale, min_score=0.05)
    elif trial.kind == "spy_excess_mom":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.15 if trial.scale is None else float(trial.scale)
        models[0] = SpyExcessMomModel(lookback_days=lookback, tilt=tilt, scale=scale, min_excess=0.02)
    elif trial.kind == "residual_er":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.35 if trial.scale is None else float(trial.scale)
        models[0] = ResidualErModel(lookback_days=lookback, tilt=tilt, scale=scale, er_window=21, min_er=0.15)
    elif trial.kind == "vp_confirm":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = VpConfirmModel(lookback_days=lookback, tilt=tilt, scale=scale, min_rel_vol=1.1, min_clv=0.15)
    elif trial.kind == "idio_er":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = IdioErModel(lookback_days=lookback, tilt=tilt, scale=scale, er_window=21, min_ratio=1.1)
    elif trial.kind == "upside_resid":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.003 if trial.scale is None else float(trial.scale)
        models[0] = UpsideResidModel(lookback_days=lookback, tilt=tilt, scale=scale, min_mean=0.0005)
    elif trial.kind == "clv_trend":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = ClvTrendModel(lookback_days=lookback, tilt=tilt, scale=scale, min_slope=0.005)
    elif trial.kind == "low_corr_mom":
        lookback = 60 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.15 if trial.scale is None else float(trial.scale)
        models[0] = LowCorrMomModel(lookback_days=lookback, tilt=tilt, scale=scale, max_corr=0.55, min_ret=0.03)
    elif trial.kind == "alpha_tstat":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.5 if trial.scale is None else float(trial.scale)
        models[0] = AlphaTstatModel(lookback_days=lookback, tilt=tilt, scale=scale, min_tstat=0.5)
    elif trial.kind == "residual_hit":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.15 if trial.scale is None else float(trial.scale)
        models[0] = ResidualHitModel(lookback_days=lookback, tilt=tilt, scale=scale, min_hit=0.55)
    elif trial.kind == "atr_squeeze_mom":
        lookback = 40 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.25 if trial.scale is None else float(trial.scale)
        models[0] = AtrSqueezeMomModel(lookback_days=lookback, tilt=tilt, scale=scale, max_ratio=0.85, min_ret=0.02)
    elif trial.kind == "resid_range":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.25 if trial.scale is None else float(trial.scale)
        models[0] = ResidRangeModel(lookback_days=lookback, tilt=tilt, scale=scale, min_share=0.55)
    elif trial.kind == "beta_adj_clv":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = BetaAdjClvModel(tilt=tilt, scale=scale, beta_lookback=42, min_clv=0.2, max_beta=1.1)
    elif trial.kind == "resid_persistence":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.25 if trial.scale is None else float(trial.scale)
        models[0] = ResidPersistenceModel(lookback_days=lookback, tilt=tilt, scale=scale, min_acf=0.05)
    elif trial.kind == "resid_skew_mom":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.8 if trial.scale is None else float(trial.scale)
        models[0] = ResidSkewMomModel(lookback_days=lookback, tilt=tilt, scale=scale, min_skew=0.15)
    elif trial.kind == "ols_ir":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.15 if trial.scale is None else float(trial.scale)
        models[0] = OlsIrModel(lookback_days=lookback, tilt=tilt, scale=scale, min_ir=0.05)
    elif trial.kind == "clv_volume":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.6 if trial.scale is None else float(trial.scale)
        models[0] = ClvVolumeModel(tilt=tilt, scale=scale, vol_lookback=20, min_clv=0.1, min_rel_vol=1.05)
    elif trial.kind == "downside_resid":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.003 if trial.scale is None else float(trial.scale)
        models[0] = DownsideResidModel(lookback_days=lookback, tilt=tilt, scale=scale, min_mean=0.0003)
    elif trial.kind == "resid_breadth":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.2 if trial.scale is None else float(trial.scale)
        models[0] = ResidBreadthModel(lookback_days=lookback, tilt=tilt, scale=scale, min_hit=0.55)
    elif trial.kind == "vol_scaled_clv":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 40.0 if trial.scale is None else float(trial.scale)
        models[0] = VolScaledClvModel(tilt=tilt, scale=scale, atr_days=14, min_score=5.0, min_clv=0.1)
    elif trial.kind == "up_resid":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.003 if trial.scale is None else float(trial.scale)
        models[0] = UpResidModel(lookback_days=lookback, tilt=tilt, scale=scale, min_mean=0.0005)
    elif trial.kind == "volume_resid":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.01 if trial.scale is None else float(trial.scale)
        models[0] = VolumeResidModel(lookback_days=lookback, tilt=tilt, scale=scale, min_resid=0.001, min_rel_vol=1.1)
    elif trial.kind == "clv_resid":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.008 if trial.scale is None else float(trial.scale)
        models[0] = ClvResidModel(lookback_days=lookback, tilt=tilt, scale=scale, min_clv=0.15, min_resid=0.0005)
    elif trial.kind == "ols_ir_fast":
        lookback = 21 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.2 if trial.scale is None else float(trial.scale)
        models[0] = OlsIrFastModel(lookback_days=lookback, tilt=tilt, scale=scale, min_ir=0.08)
    elif trial.kind == "ols_sortino":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.25 if trial.scale is None else float(trial.scale)
        models[0] = OlsSortinoModel(lookback_days=lookback, tilt=tilt, scale=scale, min_sortino=0.08)
    elif trial.kind == "resid_slope":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.0004 if trial.scale is None else float(trial.scale)
        models[0] = ResidSlopeModel(lookback_days=lookback, tilt=tilt, scale=scale, min_slope=0.00005, min_mean=0.0003)
    elif trial.kind == "resid_pos_frac":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.2 if trial.scale is None else float(trial.scale)
        models[0] = ResidPosFracModel(lookback_days=lookback, tilt=tilt, scale=scale, min_frac=0.55, min_mean=0.0003)
    elif trial.kind == "resid_vol_contract":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.35 if trial.scale is None else float(trial.scale)
        models[0] = ResidVolContractModel(lookback_days=lookback, tilt=tilt, scale=scale, max_ratio=0.85, min_mean=0.0004)
    elif trial.kind == "resid_sum":
        lookback = 21 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.08 if trial.scale is None else float(trial.scale)
        models[0] = ResidSumModel(lookback_days=lookback, tilt=tilt, scale=scale, min_sum=0.02)
    elif trial.kind == "resid_ewm":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.004 if trial.scale is None else float(trial.scale)
        models[0] = ResidEwmModel(lookback_days=lookback, tilt=tilt, scale=scale, min_ewm=0.001, halflife=10.0)
    elif trial.kind == "resid_median":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.003 if trial.scale is None else float(trial.scale)
        models[0] = ResidMedianModel(lookback_days=lookback, tilt=tilt, scale=scale, min_median=0.0008)
    elif trial.kind == "resid_sum63":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.15 if trial.scale is None else float(trial.scale)
        models[0] = ResidSum63Model(lookback_days=lookback, tilt=tilt, scale=scale, min_sum=0.04)
    elif trial.kind == "resid_sum10":
        lookback = 10 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.05 if trial.scale is None else float(trial.scale)
        models[0] = ResidSum10Model(lookback_days=lookback, tilt=tilt, scale=scale, min_sum=0.012)
    elif trial.kind == "ols_calmar":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = OlsCalmarModel(lookback_days=lookback, tilt=tilt, scale=scale, min_calmar=0.15)
    elif trial.kind == "vol_resid_sum":
        lookback = 21 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.08 if trial.scale is None else float(trial.scale)
        models[0] = VolResidSumModel(lookback_days=lookback, tilt=tilt, scale=scale, min_sum=0.02, min_rel_vol=1.05)
    elif trial.kind == "resid_delta":
        window = 10 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.06 if trial.scale is None else float(trial.scale)
        models[0] = ResidDeltaModel(window=window, tilt=tilt, scale=scale, min_delta=0.01)
    elif trial.kind == "resid_ewm5":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.005 if trial.scale is None else float(trial.scale)
        models[0] = ResidEwm5Model(lookback_days=lookback, tilt=tilt, scale=scale, min_ewm=0.0012, halflife=5.0)
    elif trial.kind == "resid_trim":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.003 if trial.scale is None else float(trial.scale)
        models[0] = ResidTrimModel(lookback_days=lookback, tilt=tilt, scale=scale, min_trim=0.0008, trim=0.2)
    elif trial.kind == "resid_winsor":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.003 if trial.scale is None else float(trial.scale)
        models[0] = ResidWinsorModel(lookback_days=lookback, tilt=tilt, scale=scale, min_mean=0.0008)
    elif trial.kind == "resid_hmean":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.0025 if trial.scale is None else float(trial.scale)
        models[0] = ResidHmeanModel(lookback_days=lookback, tilt=tilt, scale=scale, min_mean=0.0006, damp=50.0)
    elif trial.kind == "resid_iqr":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.5 if trial.scale is None else float(trial.scale)
        models[0] = ResidIqrModel(lookback_days=lookback, tilt=tilt, scale=scale, min_score=0.15)
    elif trial.kind == "resid_breakout":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = ResidBreakoutModel(lookback_days=lookback, tilt=tilt, scale=scale, max_drawdown=0.02)
    elif trial.kind == "beta_resid_sum":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.08 if trial.scale is None else float(trial.scale)
        models[0] = BetaResidSumModel(tilt=tilt, scale=scale, min_sum=0.015, max_beta_ratio=0.9)
    elif trial.kind == "low_beta_mom":
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.25 if trial.scale is None else float(trial.scale)
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        models[0] = LowBetaMomModel(mom_days=lookback, beta_days=lookback, tilt=tilt, scale=scale, min_mom=0.08, max_beta=0.85)
    elif trial.kind == "rs_vol":
        lookback = 21 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.12 if trial.scale is None else float(trial.scale)
        models[0] = RsVolModel(lookback_days=lookback, tilt=tilt, scale=scale, min_excess=0.03, min_rel_vol=1.1)
    elif trial.kind == "dollar_thrust":
        lookback = 20 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.2 if trial.scale is None else float(trial.scale)
        models[0] = DollarThrustModel(lookback_days=lookback, tilt=tilt, scale=scale, min_thrust=0.55)
    elif trial.kind == "turnover_mom":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.08 if trial.scale is None else float(trial.scale)
        models[0] = TurnoverMomModel(lookback_days=lookback, tilt=tilt, scale=scale, min_sum=0.02)
    elif trial.kind == "up_gap_hold":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.02 if trial.scale is None else float(trial.scale)
        models[0] = UpGapHoldModel(lookback_days=lookback, tilt=tilt, scale=scale, min_hold=0.005)
    elif trial.kind == "vol_scaled_mom":
        lookback = 63 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 1.5 if trial.scale is None else float(trial.scale)
        models[0] = VolScaledMomModel(lookback_days=lookback, tilt=tilt, scale=scale, min_ir=0.4)
    elif trial.kind == "resid_pos_sum":
        lookback = 21 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.1 if trial.scale is None else float(trial.scale)
        models[0] = ResidPosSumModel(lookback_days=lookback, tilt=tilt, scale=scale, min_sum=0.03)
    elif trial.kind == "resid_l1":
        lookback = 21 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.12 if trial.scale is None else float(trial.scale)
        models[0] = ResidL1Model(lookback_days=lookback, tilt=tilt, scale=scale, min_l1=0.04)
    elif trial.kind == "resid_ewm21":
        lookback = 84 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.003 if trial.scale is None else float(trial.scale)
        hl = 21.0 if trial.halflife_days is None else float(trial.halflife_days)
        models[0] = ResidEwm21Model(lookback_days=lookback, tilt=tilt, scale=scale, halflife=hl, min_ewm=0.0008)
    elif trial.kind == "ols_ir_mid":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.18 if trial.scale is None else float(trial.scale)
        models[0] = OlsIrMidModel(lookback_days=lookback, tilt=tilt, scale=scale, min_ir=0.06)
    elif trial.kind == "resid_sum30":
        lookback = 30 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.09 if trial.scale is None else float(trial.scale)
        models[0] = ResidSum30Model(lookback_days=lookback, tilt=tilt, scale=scale, min_sum=0.025)
    elif trial.kind == "resid_sum15":
        lookback = 15 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.06 if trial.scale is None else float(trial.scale)
        models[0] = ResidSum15Model(lookback_days=lookback, tilt=tilt, scale=scale, min_sum=0.015)
    elif trial.kind == "ols_sortino_fast":
        lookback = 21 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.3 if trial.scale is None else float(trial.scale)
        models[0] = OlsSortinoFastModel(lookback_days=lookback, tilt=tilt, scale=scale, min_sortino=0.1)
    elif trial.kind == "ols_sortino_mid":
        lookback = 42 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.28 if trial.scale is None else float(trial.scale)
        models[0] = OlsSortinoMidModel(lookback_days=lookback, tilt=tilt, scale=scale, min_sortino=0.09)
    elif trial.kind == "resid_median_fast":
        lookback = 21 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.004 if trial.scale is None else float(trial.scale)
        models[0] = ResidMedianFastModel(lookback_days=lookback, tilt=tilt, scale=scale, min_median=0.001)
    elif trial.kind == "resid_slope_fast":
        lookback = 21 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.0005 if trial.scale is None else float(trial.scale)
        models[0] = ResidSlopeFastModel(lookback_days=lookback, tilt=tilt, scale=scale, min_slope=0.00008, min_mean=0.0004)
    elif trial.kind == "resid_trim_fast":
        lookback = 21 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.004 if trial.scale is None else float(trial.scale)
        models[0] = ResidTrimFastModel(lookback_days=lookback, tilt=tilt, scale=scale, min_trim=0.001)
    elif trial.kind == "resid_trim_mid":
        lookback = 30 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.0035 if trial.scale is None else float(trial.scale)
        models[0] = ResidTrimMidModel(lookback_days=lookback, tilt=tilt, scale=scale, min_trim=0.0009)
    elif trial.kind == "resid_delta_fast":
        window = 5 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.05 if trial.scale is None else float(trial.scale)
        models[0] = ResidDeltaFastModel(window=window, tilt=tilt, scale=scale, min_delta=0.008)
    elif trial.kind == "resid_median_mid":
        lookback = 30 if trial.lookback_days is None else int(trial.lookback_days)
        tilt = 0.5 if trial.tilt is None else float(trial.tilt)
        scale = 0.0035 if trial.scale is None else float(trial.scale)
        models[0] = ResidMedianMidModel(lookback_days=lookback, tilt=tilt, scale=scale, min_median=0.0009)
    else:
        raise ValueError(f"unknown trial kind {trial.kind!r}")
    return fund


def _with_rebalance(spec_path: Path, rebalance: str, dest: Path) -> Path:
    raw = yaml.safe_load(spec_path.read_text())
    raw["rebalance"] = rebalance
    dest.write_text(yaml.safe_dump(raw, sort_keys=False))
    return dest


def run_trial(
    trial: DistinctTrialSpec,
    *,
    data: CachedDataClient,
    start: str,
    end: str,
    tmp_dir: Path,
) -> tuple[list[float], list[float], dict[str, Any]]:
    if trial.kind == "momentum":
        mandate = _with_rebalance(_ABS_MOM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "residual_momentum":
        mandate = _with_rebalance(_RESIDMOM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "pair_distance":
        mandate = _with_rebalance(_PAIR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "mean_reversion":
        mandate = _with_rebalance(_MEANREV_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "stat_arb":
        mandate = _with_rebalance(_STATARB_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "donchian":
        mandate = _with_rebalance(_DONCHIAN_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "efficiency_ratio":
        mandate = _with_rebalance(_ER_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "relative_volume":
        mandate = _with_rebalance(_RELVOL_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "close_location":
        mandate = _with_rebalance(_CLV_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "overnight_gap":
        mandate = _with_rebalance(_GAP_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "atr_breakout":
        mandate = _with_rebalance(_ATR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "bollinger_z":
        mandate = _with_rebalance(_BZ_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "return_accel":
        mandate = _with_rebalance(_ACCEL_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "sma_distance":
        mandate = _with_rebalance(_SMA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "up_streak":
        mandate = _with_rebalance(_STREAK_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ema_spread":
        mandate = _with_rebalance(_EMA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "atr_ratio":
        mandate = _with_rebalance(_ATRR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "close_percentile":
        mandate = _with_rebalance(_CPCT_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "gap_fade":
        mandate = _with_rebalance(_FADE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "body_ratio":
        mandate = _with_rebalance(_BODY_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "lower_wick":
        mandate = _with_rebalance(_WICK_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vol_contraction":
        mandate = _with_rebalance(_SQUEEZE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "typical_momentum":
        mandate = _with_rebalance(_TYP_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "range_momentum":
        mandate = _with_rebalance(_RANGE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "short_upper_wick":
        mandate = _with_rebalance(_SUW_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "mid_momentum":
        mandate = _with_rebalance(_MID_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "high_momentum":
        mandate = _with_rebalance(_HIGH_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "low_momentum":
        mandate = _with_rebalance(_LOW_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "open_momentum":
        mandate = _with_rebalance(_OPEN_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "down_streak":
        mandate = _with_rebalance(_DSTREAK_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "volume_trend":
        mandate = _with_rebalance(_VTREND_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "nr7":
        mandate = _with_rebalance(_NR7_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "amihud":
        mandate = _with_rebalance(_AMIHUD_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "stochastic":
        mandate = _with_rebalance(_STOCH_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "cmf":
        mandate = _with_rebalance(_CMF_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "obv":
        mandate = _with_rebalance(_OBV_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "rsi_osc":
        mandate = _with_rebalance(_RSI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "mfi":
        mandate = _with_rebalance(_MFI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "cci":
        mandate = _with_rebalance(_CCI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "williams_r":
        mandate = _with_rebalance(_WR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "adx":
        mandate = _with_rebalance(_ADX_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "force_index":
        mandate = _with_rebalance(_FI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "macd":
        mandate = _with_rebalance(_MACD_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "aroon":
        mandate = _with_rebalance(_AROON_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ultimate_osc":
        mandate = _with_rebalance(_UO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "keltner":
        mandate = _with_rebalance(_KELTNER_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "trix":
        mandate = _with_rebalance(_TRIX_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ppo":
        mandate = _with_rebalance(_PPO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "supertrend":
        mandate = _with_rebalance(_ST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "elder_ray":
        mandate = _with_rebalance(_ERAY_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "dpo":
        mandate = _with_rebalance(_DPO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vortex":
        mandate = _with_rebalance(_VORTEX_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "mass_index":
        mandate = _with_rebalance(_MI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "roc":
        mandate = _with_rebalance(_ROC_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "chaikin_osc":
        mandate = _with_rebalance(_CHO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "coppock":
        mandate = _with_rebalance(_COPPOCK_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "fisher":
        mandate = _with_rebalance(_FISHER_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "kst":
        mandate = _with_rebalance(_KST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "cmo":
        mandate = _with_rebalance(_CMO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "bop":
        mandate = _with_rebalance(_BOP_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "emv":
        mandate = _with_rebalance(_EMV_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "awesome":
        mandate = _with_rebalance(_AWESOME_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "linreg":
        mandate = _with_rebalance(_LINREG_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "qstick":
        mandate = _with_rebalance(_QSTICK_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "nvi":
        mandate = _with_rebalance(_NVI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "psar":
        mandate = _with_rebalance(_PSAR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "hv_rank":
        mandate = _with_rebalance(_HV_RANK_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ret_z":
        mandate = _with_rebalance(_RET_Z_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "pvi":
        mandate = _with_rebalance(_PVI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "schaff":
        mandate = _with_rebalance(_SCHAFF_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "rvi":
        mandate = _with_rebalance(_RVI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "demarker":
        mandate = _with_rebalance(_DEMARKER_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ichimoku":
        mandate = _with_rebalance(_ICHIMOKU_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "chande_fo":
        mandate = _with_rebalance(_CHANDE_FO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vwap_dist":
        mandate = _with_rebalance(_VWAP_DIST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "stoch_rsi":
        mandate = _with_rebalance(_STOCH_RSI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "intraday_intensity":
        mandate = _with_rebalance(_II_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "tsi":
        mandate = _with_rebalance(_TSI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "chaikin_vol":
        mandate = _with_rebalance(_CHAIKIN_VOL_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "pgo":
        mandate = _with_rebalance(_PGO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "wad":
        mandate = _with_rebalance(_WAD_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "smi":
        mandate = _with_rebalance(_SMI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "connors_rsi":
        mandate = _with_rebalance(_CONNORS_RSI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vpt":
        mandate = _with_rebalance(_VPT_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "asi":
        mandate = _with_rebalance(_ASI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "laguerre":
        mandate = _with_rebalance(_LAGUERRE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "heikin":
        mandate = _with_rebalance(_HEIKIN_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vol_osc":
        mandate = _with_rebalance(_VOL_OSC_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "pivot":
        mandate = _with_rebalance(_PIVOT_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "rwi":
        mandate = _with_rebalance(_RWI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "klinger":
        mandate = _with_rebalance(_KLINGER_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "cog":
        mandate = _with_rebalance(_COG_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "cyber_cycle":
        mandate = _with_rebalance(_CYBER_CYCLE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "alligator":
        mandate = _with_rebalance(_ALLIGATOR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vidya":
        mandate = _with_rebalance(_VIDYA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "zlema":
        mandate = _with_rebalance(_ZLEMA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "gator":
        mandate = _with_rebalance(_GATOR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "tema":
        mandate = _with_rebalance(_TEMA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "fractal":
        mandate = _with_rebalance(_FRACTAL_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ad_line":
        mandate = _with_rebalance(_AD_LINE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "mcginley":
        mandate = _with_rebalance(_MCGINLEY_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "twiggs_mf":
        mandate = _with_rebalance(_TWIGGS_MF_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "frama":
        mandate = _with_rebalance(_FRAMA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "rainbow":
        mandate = _with_rebalance(_RAINBOW_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "roofing":
        mandate = _with_rebalance(_ROOFING_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "alma":
        mandate = _with_rebalance(_ALMA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "bandpass":
        mandate = _with_rebalance(_BANDPASS_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "mama":
        mandate = _with_rebalance(_MAMA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "sinewave":
        mandate = _with_rebalance(_SINEWAVE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "itrend":
        mandate = _with_rebalance(_ITREND_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "stiffness":
        mandate = _with_rebalance(_STIFFNESS_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "kalman":
        mandate = _with_rebalance(_KALMAN_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ttm_squeeze":
        mandate = _with_rebalance(_TTM_SQUEEZE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "highpass":
        mandate = _with_rebalance(_HIGHPASS_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vzo":
        mandate = _with_rebalance(_VZO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "waddah":
        mandate = _with_rebalance(_WADDAH_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "percent_rank":
        mandate = _with_rebalance(_PERCENT_RANK_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "dual_thrust":
        mandate = _with_rebalance(_DUAL_THRUST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "accel_bands":
        mandate = _with_rebalance(_ACCEL_BANDS_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "choppiness":
        mandate = _with_rebalance(_CHOPPINESS_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "jma":
        mandate = _with_rebalance(_JMA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vhf":
        mandate = _with_rebalance(_VHF_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "darvas":
        mandate = _with_rebalance(_DARVAS_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "twin_range":
        mandate = _with_rebalance(_TWIN_RANGE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "zero_lag_macd":
        mandate = _with_rebalance(_ZERO_LAG_MACD_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "hilbert":
        mandate = _with_rebalance(_HILBERT_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "projection":
        mandate = _with_rebalance(_PROJECTION_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "mesa_phase":
        mandate = _with_rebalance(_MESA_PHASE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "volume_flow":
        mandate = _with_rebalance(_VOLUME_FLOW_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "adaptive_cci":
        mandate = _with_rebalance(_ADAPTIVE_CCI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ravi":
        mandate = _with_rebalance(_RAVI_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ehlers_cg":
        mandate = _with_rebalance(_EHLERS_CG_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "price_channel":
        mandate = _with_rebalance(_PRICE_CHANNEL_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "elder_therm":
        mandate = _with_rebalance(_ELDER_THERM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "gap_thrust":
        mandate = _with_rebalance(_GAP_THRUST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "fractal_dim":
        mandate = _with_rebalance(_FRACTAL_DIM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "residual_vol":
        mandate = _with_rebalance(_RESIDUAL_VOL_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "correlation_break":
        mandate = _with_rebalance(_CORRELATION_BREAK_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "residual_sharpe":
        mandate = _with_rebalance(_RESIDUAL_SHARPE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "beta_break":
        mandate = _with_rebalance(_BETA_BREAK_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "upside_capture":
        mandate = _with_rebalance(_UPSIDE_CAPTURE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "trend_r2":
        mandate = _with_rebalance(_TREND_R2_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "adaptive_mom":
        mandate = _with_rebalance(_ADAPTIVE_MOM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "adv_trend":
        mandate = _with_rebalance(_ADV_TREND_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "downside_capture":
        mandate = _with_rebalance(_DOWNSIDE_CAPTURE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "sortino":
        mandate = _with_rebalance(_SORTINO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "mom_atr":
        mandate = _with_rebalance(_MOM_ATR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "omega":
        mandate = _with_rebalance(_OMEGA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "calmar":
        mandate = _with_rebalance(_CALMAR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "tail_ratio":
        mandate = _with_rebalance(_TAIL_RATIO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vol_ratio":
        mandate = _with_rebalance(_VOL_RATIO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "volume_breakout":
        mandate = _with_rebalance(_VOLUME_BREAKOUT_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "jensen_alpha":
        mandate = _with_rebalance(_JENSEN_ALPHA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "idio_sortino":
        mandate = _with_rebalance(_IDIO_SORTINO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "residual_skew":
        mandate = _with_rebalance(_RESIDUAL_SKEW_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "er_momentum":
        mandate = _with_rebalance(_ER_MOMENTUM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "downside_beta":
        mandate = _with_rebalance(_DOWNSIDE_BETA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "treynor":
        mandate = _with_rebalance(_TREYNOR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "coskew":
        mandate = _with_rebalance(_COSKEW_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "residual_kurtosis":
        mandate = _with_rebalance(_RESIDUAL_KURTOSIS_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "beta_stability":
        mandate = _with_rebalance(_BETA_STABILITY_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "price_volume_corr":
        mandate = _with_rebalance(_PRICE_VOLUME_CORR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "net_pressure":
        mandate = _with_rebalance(_NET_PRESSURE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "range_expansion":
        mandate = _with_rebalance(_RANGE_EXPANSION_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "closing_strength":
        mandate = _with_rebalance(_CLOSING_STRENGTH_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "idio_slope":
        mandate = _with_rebalance(_IDIO_SLOPE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "overnight_drift":
        mandate = _with_rebalance(_OVERNIGHT_DRIFT_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "intraday_mom":
        mandate = _with_rebalance(_INTRADAY_MOM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "residual_accel":
        mandate = _with_rebalance(_RESIDUAL_ACCEL_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vw_momentum":
        mandate = _with_rebalance(_VW_MOMENTUM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "return_entropy":
        mandate = _with_rebalance(_RETURN_ENTROPY_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "drawdown_recovery":
        mandate = _with_rebalance(_DRAWDOWN_RECOVERY_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "residual_corr":
        mandate = _with_rebalance(_RESIDUAL_CORR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "high_low_ratio":
        mandate = _with_rebalance(_HIGH_LOW_RATIO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "volume_thrust":
        mandate = _with_rebalance(_VOLUME_THRUST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "gap_momentum":
        mandate = _with_rebalance(_GAP_MOMENTUM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "body_momentum":
        mandate = _with_rebalance(_BODY_MOMENTUM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "spy_excess_mom":
        mandate = _with_rebalance(_SPY_EXCESS_MOM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "residual_er":
        mandate = _with_rebalance(_RESIDUAL_ER_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vp_confirm":
        mandate = _with_rebalance(_VP_CONFIRM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "idio_er":
        mandate = _with_rebalance(_IDIO_ER_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "upside_resid":
        mandate = _with_rebalance(_UPSIDE_RESID_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "clv_trend":
        mandate = _with_rebalance(_CLV_TREND_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "low_corr_mom":
        mandate = _with_rebalance(_LOW_CORR_MOM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "alpha_tstat":
        mandate = _with_rebalance(_ALPHA_TSTAT_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "residual_hit":
        mandate = _with_rebalance(_RESIDUAL_HIT_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "atr_squeeze_mom":
        mandate = _with_rebalance(_ATR_SQUEEZE_MOM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_range":
        mandate = _with_rebalance(_RESID_RANGE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "beta_adj_clv":
        mandate = _with_rebalance(_BETA_ADJ_CLV_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_persistence":
        mandate = _with_rebalance(_RESID_PERSISTENCE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_skew_mom":
        mandate = _with_rebalance(_RESID_SKEW_MOM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ols_ir":
        mandate = _with_rebalance(_OLS_IR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "clv_volume":
        mandate = _with_rebalance(_CLV_VOLUME_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "downside_resid":
        mandate = _with_rebalance(_DOWNSIDE_RESID_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_breadth":
        mandate = _with_rebalance(_RESID_BREADTH_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vol_scaled_clv":
        mandate = _with_rebalance(_VOL_SCALED_CLV_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "up_resid":
        mandate = _with_rebalance(_UP_RESID_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "volume_resid":
        mandate = _with_rebalance(_VOLUME_RESID_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "clv_resid":
        mandate = _with_rebalance(_CLV_RESID_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ols_ir_fast":
        mandate = _with_rebalance(_OLS_IR_FAST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ols_sortino":
        mandate = _with_rebalance(_OLS_SORTINO_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_slope":
        mandate = _with_rebalance(_RESID_SLOPE_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_pos_frac":
        mandate = _with_rebalance(_RESID_POS_FRAC_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_vol_contract":
        mandate = _with_rebalance(_RESID_VOL_CONTRACT_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_sum":
        mandate = _with_rebalance(_RESID_SUM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_ewm":
        mandate = _with_rebalance(_RESID_EWM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_median":
        mandate = _with_rebalance(_RESID_MEDIAN_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_sum63":
        mandate = _with_rebalance(_RESID_SUM63_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_sum10":
        mandate = _with_rebalance(_RESID_SUM10_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ols_calmar":
        mandate = _with_rebalance(_OLS_CALMAR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vol_resid_sum":
        mandate = _with_rebalance(_VOL_RESID_SUM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_delta":
        mandate = _with_rebalance(_RESID_DELTA_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_ewm5":
        mandate = _with_rebalance(_RESID_EWM5_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_trim":
        mandate = _with_rebalance(_RESID_TRIM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_winsor":
        mandate = _with_rebalance(_RESID_WINSOR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_hmean":
        mandate = _with_rebalance(_RESID_HMEAN_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_iqr":
        mandate = _with_rebalance(_RESID_IQR_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_breakout":
        mandate = _with_rebalance(_RESID_BREAKOUT_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "beta_resid_sum":
        mandate = _with_rebalance(_BETA_RESID_SUM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "low_beta_mom":
        mandate = _with_rebalance(_LOW_BETA_MOM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "rs_vol":
        mandate = _with_rebalance(_RS_VOL_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "dollar_thrust":
        mandate = _with_rebalance(_DOLLAR_THRUST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "turnover_mom":
        mandate = _with_rebalance(_TURNOVER_MOM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "up_gap_hold":
        mandate = _with_rebalance(_UP_GAP_HOLD_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "vol_scaled_mom":
        mandate = _with_rebalance(_VOL_SCALED_MOM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_pos_sum":
        mandate = _with_rebalance(_RESID_POS_SUM_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_l1":
        mandate = _with_rebalance(_RESID_L1_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_ewm21":
        mandate = _with_rebalance(_RESID_EWM21_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ols_ir_mid":
        mandate = _with_rebalance(_OLS_IR_MID_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_sum30":
        mandate = _with_rebalance(_RESID_SUM30_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_sum15":
        mandate = _with_rebalance(_RESID_SUM15_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ols_sortino_fast":
        mandate = _with_rebalance(_OLS_SORTINO_FAST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "ols_sortino_mid":
        mandate = _with_rebalance(_OLS_SORTINO_MID_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_median_fast":
        mandate = _with_rebalance(_RESID_MEDIAN_FAST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_slope_fast":
        mandate = _with_rebalance(_RESID_SLOPE_FAST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_trim_fast":
        mandate = _with_rebalance(_RESID_TRIM_FAST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_trim_mid":
        mandate = _with_rebalance(_RESID_TRIM_MID_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_delta_fast":
        mandate = _with_rebalance(_RESID_DELTA_FAST_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    elif trial.kind == "resid_median_mid":
        mandate = _with_rebalance(_RESID_MEDIAN_MID_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US20)
    else:
        mandate = _with_rebalance(_QUALITY_MANDATE, trial.rebalance, tmp_dir / f"{trial.name}.yaml")
        universe = _tickers(_US50)
    fund = _fund_for(mandate, trial)
    result = backtest_fund(fund, start, end, data, universe)
    meta = {
        "name": trial.name,
        "kind": trial.kind,
        "final_nav": result.nav[-1],
        "total_return": result.metrics.total_return_pct,
        "bench_return": result.metrics.benchmark_return_pct,
        "sharpe": result.metrics.sharpe_ratio,
        "max_dd": result.metrics.max_drawdown_pct,
        "n_sessions": len(result.dates),
    }
    return result.nav, result.benchmark_nav, meta


def run_distinct_pbo_grid(
    *,
    start: str = "2021-01-01",
    end: str = "2025-12-31",
    champion: str = DEFAULT_CHAMPION,
    trials: tuple[DistinctTrialSpec, ...] = DEFAULT_DISTINCT_TRIALS,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    assert_structurally_distinct(trials)
    out_dir = out_dir or Path.home() / ".hedge-fund" / "research"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = out_dir / "_tmp_mandates"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    curves: list[TrialCurve] = []
    metas: list[dict[str, Any]] = []
    with FutuClient() as raw:
        data = CachedDataClient(raw)
        for trial in trials:
            print(f"running {trial.name} …", flush=True)
            nav, bench, meta = run_trial(trial, data=data, start=start, end=end, tmp_dir=tmp_dir)
            metas.append(meta)
            curves.append(TrialCurve(trial.name, nav, bench))
            print(
                f"  {trial.name}: fund={meta['total_return']:+.1%} "
                f"spy={meta['bench_return']:+.1%} sharpe={meta['sharpe']:.2f}",
                flush=True,
            )

    # Align on shortest common length (quality/momentum calendars should match).
    n = min(len(c.nav) for c in curves)
    aligned = [TrialCurve(c.name, c.nav[:n], c.benchmark_nav[:n]) for c in curves]
    report = run_validation_gate(aligned, champion=champion, n_groups=5, n_test_groups=2, purge=5, embargo=5)

    payload = {
        "window": {"start": start, "end": end, "nav_len": n},
        "trials": metas,
        "gate": {
            "champion": report.champion,
            "n_paths": report.n_paths,
            "n_groups": report.n_groups,
            "n_test_groups": report.n_test_groups,
            "purge": 5,
            "embargo": 5,
            "pbo": report.pbo,
            "champion_oos_beat_rate": report.champion_oos_beat_rate,
            "champion_oos_excess_median": report.champion_oos_excess_median,
            "path_omegas": report.path_omegas,
            "trial_names": report.trial_names,
        },
    }
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    path = out_dir / f"validation-gate-distinct-{stamp}.json"
    path.write_text(json.dumps(payload, indent=2))
    payload["artifact"] = str(path)
    return payload


def main() -> None:
    os.environ.setdefault("HEDGE_FUND_DATA_PROVIDER", "futu")
    os.environ.setdefault("HEDGE_FUND_QUALITY_LLM", "off")
    payload = run_distinct_pbo_grid()
    gate = payload["gate"]
    print(
        f"PBO={gate['pbo']:.1%} champion_oos_beat={gate['champion_oos_beat_rate']:.0%} "
        f"median_excess={gate['champion_oos_excess_median']:+.1%}",
        flush=True,
    )
    print(f"artifact {payload['artifact']}", flush=True)


if __name__ == "__main__":
    main()

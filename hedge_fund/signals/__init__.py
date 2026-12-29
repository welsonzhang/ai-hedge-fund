"""Registered alpha models and their static investment approaches."""

from __future__ import annotations

from typing import cast

from hedge_fund.signals.base import AlphaModel, InvestmentApproach, QuantModel
from hedge_fund.signals.atr_breakout import AtrBreakoutModel
from hedge_fund.signals.atr_ratio import AtrRatioModel
from hedge_fund.signals.aswath_damodaran import AswathDamodaranAgent
from hedge_fund.signals.bill_ackman import BillAckmanAgent
from hedge_fund.signals.body_ratio import BodyRatioModel
from hedge_fund.signals.bollinger_z import BollingerZModel
from hedge_fund.signals.buffett import BuffettAgent
from hedge_fund.signals.cathie_wood import CathieWoodAgent
from hedge_fund.signals.close_location import CloseLocationModel
from hedge_fund.signals.close_percentile import ClosePercentileModel
from hedge_fund.signals.overnight_gap import OvernightGapModel
from hedge_fund.signals.donchian import DonchianModel
from hedge_fund.signals.druckenmiller import DruckenmillerAgent
from hedge_fund.signals.efficiency_ratio import EfficiencyRatioModel
from hedge_fund.signals.ema_spread import EmaSpreadModel
from hedge_fund.signals.gap_fade import GapFadeModel
from hedge_fund.signals.graham import GrahamAgent
from hedge_fund.signals.llm_agent import LLMAgent
from hedge_fund.signals.lower_wick import LowerWickModel
from hedge_fund.signals.lynch import LynchAgent
from hedge_fund.signals.market_regime import MarketRegimeModel
from hedge_fund.signals.mean_reversion import MeanReversionModel
from hedge_fund.signals.michael_burry import MichaelBurryAgent
from hedge_fund.signals.mohnish_pabrai import MohnishPabraiAgent
from hedge_fund.signals.momentum import MomentumModel
from hedge_fund.signals.munger import MungerAgent
from hedge_fund.signals.nassim_taleb import NassimTalebAgent
from hedge_fund.signals.pair_distance import PairDistanceModel
from hedge_fund.signals.pead import PEADModel
from hedge_fund.signals.phil_fisher import PhilFisherAgent
from hedge_fund.signals.quality_hold import QualityHoldModel
from hedge_fund.signals.rakesh_jhunjhunwala import RakeshJhunjhunwalaAgent
from hedge_fund.signals.relative_volume import RelativeVolumeModel
from hedge_fund.signals.residual_momentum import ResidualMomentumModel
from hedge_fund.signals.return_accel import ReturnAccelModel
from hedge_fund.signals.sma_distance import SmaDistanceModel
from hedge_fund.signals.stat_arb import StatArbModel
from hedge_fund.signals.up_streak import UpStreakModel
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
from hedge_fund.signals.hull import HullModel
from hedge_fund.signals.tema import TemaModel
from hedge_fund.signals.dema import DemaModel
from hedge_fund.signals.ssf import SsfModel
from hedge_fund.signals.bb_pctb import BbPctbModel
from hedge_fund.signals.fractal import FractalModel
from hedge_fund.signals.kama import KamaModel
from hedge_fund.signals.chandelier import ChandelierModel
from hedge_fund.signals.ad_line import AdLineModel
from hedge_fund.signals.mcginley import McginleyModel
from hedge_fund.signals.twiggs_mf import TwiggsMfModel
from hedge_fund.signals.decycler import DecyclerModel
from hedge_fund.signals.t3 import T3Model
from hedge_fund.signals.rs_spy import RsSpyModel
from hedge_fund.signals.frama import FramaModel
from hedge_fund.signals.hurst import HurstModel
from hedge_fund.signals.autocorr import AutocorrModel
from hedge_fund.signals.elder_impulse import ElderImpulseModel
from hedge_fund.signals.rainbow import RainbowModel
from hedge_fund.signals.ulcer import UlcerModel
from hedge_fund.signals.skew import SkewModel
from hedge_fund.signals.vol_roc import VolRocModel
from hedge_fund.signals.roofing import RoofingModel
from hedge_fund.signals.wadl import WadlModel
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

ALPHA_MODEL_REGISTRY: dict[str, type[AlphaModel]] = {
    # Quant models
    "pead": PEADModel,
    "momentum": MomentumModel,
    "mean_reversion": MeanReversionModel,
    "quality_hold": QualityHoldModel,
    "market_regime": MarketRegimeModel,
    "stat_arb": StatArbModel,
    "residual_momentum": ResidualMomentumModel,
    "pair_distance": PairDistanceModel,
    "donchian": DonchianModel,
    "efficiency_ratio": EfficiencyRatioModel,
    "relative_volume": RelativeVolumeModel,
    "close_location": CloseLocationModel,
    "overnight_gap": OvernightGapModel,
    "atr_breakout": AtrBreakoutModel,
    "bollinger_z": BollingerZModel,
    "return_accel": ReturnAccelModel,
    "sma_distance": SmaDistanceModel,
    "up_streak": UpStreakModel,
    "ema_spread": EmaSpreadModel,
    "atr_ratio": AtrRatioModel,
    "close_percentile": ClosePercentileModel,
    "gap_fade": GapFadeModel,
    "body_ratio": BodyRatioModel,
    "lower_wick": LowerWickModel,
    "vol_contraction": VolContractionModel,
    "typical_momentum": TypicalMomentumModel,
    "range_momentum": RangeMomentumModel,
    "short_upper_wick": ShortUpperWickModel,
    "mid_momentum": MidMomentumModel,
    "high_momentum": HighMomentumModel,
    "low_momentum": LowMomentumModel,
    "open_momentum": OpenMomentumModel,
    "down_streak": DownStreakModel,
    "volume_trend": VolumeTrendModel,
    "nr7": Nr7Model,
    "amihud": AmihudModel,
    "stochastic": StochasticModel,
    "cmf": CmfModel,
    "obv": ObvModel,
    "rsi_osc": RsiOscModel,
    "mfi": MfiModel,
    "cci": CciModel,
    "williams_r": WilliamsRModel,
    "adx": AdxModel,
    "force_index": ForceIndexModel,
    "macd": MacdModel,
    "aroon": AroonModel,
    "ultimate_osc": UltimateOscModel,
    "keltner": KeltnerModel,
    "trix": TrixModel,
    "ppo": PpoModel,
    "supertrend": SupertrendModel,
    "elder_ray": ElderRayModel,
    "dpo": DpoModel,
    "vortex": VortexModel,
    "mass_index": MassIndexModel,
    "roc": RocModel,
    "chaikin_osc": ChaikinOscModel,
    "coppock": CoppockModel,
    "fisher": FisherModel,
    "kst": KstModel,
    "cmo": CmoModel,
    "bop": BopModel,
    "emv": EmvModel,
    "awesome": AwesomeModel,
    "linreg": LinregModel,
    "qstick": QstickModel,
    "nvi": NviModel,
    "psar": PsarModel,
    "hv_rank": HvRankModel,
    "ret_z": RetZModel,
    "pvi": PviModel,
    "schaff": SchaffModel,
    "rvi": RviModel,
    "demarker": DemarkerModel,
    "ichimoku": IchimokuModel,
    "chande_fo": ChandeFoModel,
    "vwap_dist": VwapDistModel,
    "stoch_rsi": StochRsiModel,
    "intraday_intensity": IntradayIntensityModel,
    "tsi": TsiModel,
    "chaikin_vol": ChaikinVolModel,
    "pgo": PgoModel,
    "wad": WadModel,
    "smi": SmiModel,
    "connors_rsi": ConnorsRsiModel,
    "vpt": VptModel,
    "asi": AsiModel,
    "laguerre": LaguerreModel,
    "heikin": HeikinModel,
    "vol_osc": VolOscModel,
    "pivot": PivotModel,
    "rwi": RwiModel,
    "klinger": KlingerModel,
    "cog": CogModel,
    "cyber_cycle": CyberCycleModel,
    "alligator": AlligatorModel,
    "vidya": VidyaModel,
    "zlema": ZlemaModel,
    "gator": GatorModel,
    "hull": HullModel,
    "tema": TemaModel,
    "dema": DemaModel,
    "ssf": SsfModel,
    "bb_pctb": BbPctbModel,
    "fractal": FractalModel,
    "kama": KamaModel,
    "chandelier": ChandelierModel,
    "ad_line": AdLineModel,
    "mcginley": McginleyModel,
    "twiggs_mf": TwiggsMfModel,
    "decycler": DecyclerModel,
    "t3": T3Model,
    "rs_spy": RsSpyModel,
    "frama": FramaModel,
    "hurst": HurstModel,
    "autocorr": AutocorrModel,
    "elder_impulse": ElderImpulseModel,
    "rainbow": RainbowModel,
    "ulcer": UlcerModel,
    "skew": SkewModel,
    "vol_roc": VolRocModel,
    "roofing": RoofingModel,
    "wadl": WadlModel,
    "alma": AlmaModel,
    "bandpass": BandpassModel,
    "mama": MamaModel,
    "sinewave": SinewaveModel,
    "itrend": ItrendModel,
    "stiffness": StiffnessModel,
    "kalman": KalmanModel,
    "ttm_squeeze": TtmSqueezeModel,
    "highpass": HighpassModel,
    "vzo": VzoModel,
    "waddah": WaddahModel,
    "percent_rank": PercentRankModel,
    "dual_thrust": DualThrustModel,
    "accel_bands": AccelBandsModel,
    "choppiness": ChoppinessModel,
    "jma": JmaModel,
    "vhf": VhfModel,
    "darvas": DarvasModel,
    "twin_range": TwinRangeModel,
    "zero_lag_macd": ZeroLagMacdModel,
    "hilbert": HilbertModel,
    "projection": ProjectionModel,
    "mesa_phase": MesaPhaseModel,
    "volume_flow": VolumeFlowModel,
    "adaptive_cci": AdaptiveCciModel,
    "ravi": RaviModel,
    "ehlers_cg": EhlersCgModel,
    "price_channel": PriceChannelModel,
    "elder_therm": ElderThermModel,
    "gap_thrust": GapThrustModel,
    "fractal_dim": FractalDimModel,
    "residual_vol": ResidualVolModel,
    "correlation_break": CorrelationBreakModel,
    "residual_sharpe": ResidualSharpeModel,
    "beta_break": BetaBreakModel,
    "upside_capture": UpsideCaptureModel,
    "trend_r2": TrendR2Model,
    "adaptive_mom": AdaptiveMomModel,
    "adv_trend": AdvTrendModel,
    "downside_capture": DownsideCaptureModel,
    "sortino": SortinoModel,
    "mom_atr": MomAtrModel,
    "omega": OmegaModel,
    "calmar": CalmarModel,
    "tail_ratio": TailRatioModel,
    "vol_ratio": VolRatioModel,
    "volume_breakout": VolumeBreakoutModel,
    "jensen_alpha": JensenAlphaModel,
    "idio_sortino": IdioSortinoModel,
    "residual_skew": ResidualSkewModel,
    "er_momentum": ErMomentumModel,
    "downside_beta": DownsideBetaModel,
    "treynor": TreynorModel,
    "coskew": CoskewModel,
    "residual_kurtosis": ResidualKurtosisModel,
    "beta_stability": BetaStabilityModel,
    "price_volume_corr": PriceVolumeCorrModel,
    "net_pressure": NetPressureModel,
    "range_expansion": RangeExpansionModel,
    "closing_strength": ClosingStrengthModel,
    "idio_slope": IdioSlopeModel,
    "overnight_drift": OvernightDriftModel,
    "intraday_mom": IntradayMomModel,
    "residual_accel": ResidualAccelModel,
    "vw_momentum": VwMomentumModel,
    "return_entropy": ReturnEntropyModel,
    "drawdown_recovery": DrawdownRecoveryModel,
    "residual_corr": ResidualCorrModel,
    "high_low_ratio": HighLowRatioModel,
    "volume_thrust": VolumeThrustModel,
    "gap_momentum": GapMomentumModel,
    "body_momentum": BodyMomentumModel,
    "spy_excess_mom": SpyExcessMomModel,
    "residual_er": ResidualErModel,
    "vp_confirm": VpConfirmModel,
    "idio_er": IdioErModel,
    "upside_resid": UpsideResidModel,
    "clv_trend": ClvTrendModel,
    "low_corr_mom": LowCorrMomModel,
    "alpha_tstat": AlphaTstatModel,
    "residual_hit": ResidualHitModel,
    "atr_squeeze_mom": AtrSqueezeMomModel,
    "resid_range": ResidRangeModel,
    "beta_adj_clv": BetaAdjClvModel,
    "resid_persistence": ResidPersistenceModel,
    "resid_skew_mom": ResidSkewMomModel,
    "ols_ir": OlsIrModel,
    "clv_volume": ClvVolumeModel,
    "downside_resid": DownsideResidModel,
    "resid_breadth": ResidBreadthModel,
    "vol_scaled_clv": VolScaledClvModel,
    "up_resid": UpResidModel,
    "volume_resid": VolumeResidModel,
    "clv_resid": ClvResidModel,
    "ols_ir_fast": OlsIrFastModel,
    "ols_sortino": OlsSortinoModel,
    "resid_slope": ResidSlopeModel,
    "resid_pos_frac": ResidPosFracModel,
    "resid_vol_contract": ResidVolContractModel,
    "resid_sum": ResidSumModel,
    "resid_ewm": ResidEwmModel,
    "resid_median": ResidMedianModel,
    "resid_sum63": ResidSum63Model,
    "resid_sum10": ResidSum10Model,
    "ols_calmar": OlsCalmarModel,
    "vol_resid_sum": VolResidSumModel,
    "resid_delta": ResidDeltaModel,
    "resid_ewm5": ResidEwm5Model,
    "resid_trim": ResidTrimModel,
    "resid_winsor": ResidWinsorModel,
    "resid_hmean": ResidHmeanModel,
    "resid_iqr": ResidIqrModel,
    "resid_breakout": ResidBreakoutModel,
    "beta_resid_sum": BetaResidSumModel,
    "low_beta_mom": LowBetaMomModel,
    "rs_vol": RsVolModel,
    "dollar_thrust": DollarThrustModel,
    "turnover_mom": TurnoverMomModel,
    "up_gap_hold": UpGapHoldModel,
    "vol_scaled_mom": VolScaledMomModel,
    "resid_pos_sum": ResidPosSumModel,
    "resid_l1": ResidL1Model,
    "resid_ewm21": ResidEwm21Model,
    "ols_ir_mid": OlsIrMidModel,
    "resid_sum30": ResidSum30Model,
    "resid_sum15": ResidSum15Model,
    "ols_sortino_fast": OlsSortinoFastModel,
    "ols_sortino_mid": OlsSortinoMidModel,
    "resid_median_fast": ResidMedianFastModel,
    "resid_slope_fast": ResidSlopeFastModel,
    "resid_trim_fast": ResidTrimFastModel,
    "resid_trim_mid": ResidTrimMidModel,
    "resid_delta_fast": ResidDeltaFastModel,
    "resid_median_mid": ResidMedianMidModel,
    # LLM investor agents
    "buffett": BuffettAgent,
    "munger": MungerAgent,
    "graham": GrahamAgent,
    "lynch": LynchAgent,
    "druckenmiller": DruckenmillerAgent,
    "cathie_wood": CathieWoodAgent,
    "michael_burry": MichaelBurryAgent,
    "bill_ackman": BillAckmanAgent,
    "aswath_damodaran": AswathDamodaranAgent,
    "phil_fisher": PhilFisherAgent,
    "mohnish_pabrai": MohnishPabraiAgent,
    "nassim_taleb": NassimTalebAgent,
    "rakesh_jhunjhunwala": RakeshJhunjhunwalaAgent,
}


def get_investment_approach(name: str) -> InvestmentApproach:
    """Read an analyst's declared approach without constructing a model or client.

    Raise ValueError for an unknown analyst or missing or invalid metadata.
    Profiles must be declared on the registered class, not inherited.
    """
    if name not in ALPHA_MODEL_REGISTRY:
        raise ValueError(f"unknown analyst {name!r}; available: {', '.join(sorted(ALPHA_MODEL_REGISTRY))}")
    approach = vars(ALPHA_MODEL_REGISTRY[name]).get("investment_approach")
    if approach not in ("long_only", "long_short"):
        raise ValueError(f"analyst {name!r} must declare investment_approach as long_only or long_short")
    return cast(InvestmentApproach, approach)


def get_horizon_days(name: str) -> int:
    """Read an analyst's declared horizon, in trading days, without constructing it.

    Raise ValueError for an unknown analyst or a horizon that is missing,
    inherited, or not a positive whole number of days.
    """
    if name not in ALPHA_MODEL_REGISTRY:
        raise ValueError(f"unknown analyst {name!r}; available: {', '.join(sorted(ALPHA_MODEL_REGISTRY))}")
    horizon = vars(ALPHA_MODEL_REGISTRY[name]).get("horizon_days")
    if type(horizon) is not int or horizon <= 0:
        raise ValueError(f"analyst {name!r} must declare horizon_days as a positive number of trading days")
    return horizon


__all__ = [
    "AlphaModel",
    "InvestmentApproach",
    "QuantModel",
    "LLMAgent",
    "BuffettAgent",
    "MungerAgent",
    "GrahamAgent",
    "LynchAgent",
    "DruckenmillerAgent",
    "CathieWoodAgent",
    "MichaelBurryAgent",
    "BillAckmanAgent",
    "AswathDamodaranAgent",
    "PhilFisherAgent",
    "MohnishPabraiAgent",
    "NassimTalebAgent",
    "RakeshJhunjhunwalaAgent",
    "PEADModel",
    "MomentumModel",
    "MeanReversionModel",
    "QualityHoldModel",
    "MarketRegimeModel",
    "StatArbModel",
    "ResidualMomentumModel",
    "PairDistanceModel",
    "DonchianModel",
    "EfficiencyRatioModel",
    "RelativeVolumeModel",
    "CloseLocationModel",
    "OvernightGapModel",
    "AtrBreakoutModel",
    "ALPHA_MODEL_REGISTRY",
    "get_investment_approach",
    "get_horizon_days",
]

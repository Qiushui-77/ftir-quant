"""ftir-quant: FTIR semi-quantitative analysis via internal standard normalization."""

__version__ = "0.1.0"

from .io import load_ftir
from .analysis import integrate_peak, analyze_spectrum, normalize, compare_pair
from .presets import PRESETS, get_preset, list_presets

__all__ = [
    "load_ftir",
    "integrate_peak",
    "analyze_spectrum",
    "normalize",
    "compare_pair",
    "PRESETS",
    "get_preset",
    "list_presets",
]

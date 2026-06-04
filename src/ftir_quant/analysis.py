"""
FTIR analysis — peak integration, normalization, and comparison.
"""
from typing import Dict, List, Optional, Tuple
import numpy as np


def integrate_peak(
    wn: np.ndarray,
    A: np.ndarray,
    center: float,
    half_width: float = 30,
) -> float:
    """Integrate a peak using tangent baseline method.

    Draws a baseline between the edges of the integration window
    and integrates the area above it.

    Args:
        wn: Wavenumber array
        A: Absorbance array
        center: Peak center (cm⁻¹)
        half_width: Integration window half-width (cm⁻¹)

    Returns:
        Integrated peak area
    """
    mask = (wn >= center - half_width) & (wn <= center + half_width)
    x = wn[mask]
    y = A[mask]

    if len(x) < 3:
        return 0.0

    # Tangent baseline: straight line between window edges
    baseline = np.interp(x, [x[0], x[-1]], [y[0], y[-1]])
    y_corr = np.maximum(y - baseline, 0)

    return float(np.trapezoid(y_corr, x))


def analyze_spectrum(
    wn: np.ndarray,
    A: np.ndarray,
    peaks: List[Tuple[str, float, float]],
) -> Dict[str, float]:
    """Integrate all defined peaks in a spectrum.

    Args:
        wn: Wavenumber array
        A: Absorbance array
        peaks: List of (name, center, half_width) tuples

    Returns:
        Dict mapping peak name → integrated area
    """
    return {name: integrate_peak(wn, A, center, hw)
            for name, center, hw in peaks}


def normalize(
    areas: Dict[str, float],
    internal_standard: str,
) -> Dict[str, float]:
    """Normalize all peak areas by an internal standard.

    Args:
        areas: Peak name → area dict
        internal_standard: Name of peak to use as denominator

    Returns:
        Dict mapping peak name → normalized value (relative to IS)
    """
    is_area = areas.get(internal_standard, 0)
    if is_area == 0:
        raise ValueError(
            f"Internal standard '{internal_standard}' has zero area — "
            f"cannot normalize"
        )
    return {name: area / is_area for name, area in areas.items()}


def compare_pair(
    front_areas: Dict[str, float],
    back_areas: Dict[str, float],
    internal_standard: str,
) -> Dict[str, float]:
    """Calculate back-to-front ratios for each peak.

    Args:
        front_areas: Normalized (or raw) areas for front/sample A
        back_areas: Normalized (or raw) areas for back/sample B
        internal_standard: IS name (for annotation only)

    Returns:
        Dict mapping peak name → B/F ratio
    """
    ratios = {}
    for name in front_areas:
        f_val = front_areas[name]
        b_val = back_areas.get(name, 0)
        ratios[name] = b_val / f_val if f_val != 0 else float('nan')
    return ratios

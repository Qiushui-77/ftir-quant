"""Tests for ftir_quant."""
import numpy as np
import pytest
from ftir_quant.analysis import integrate_peak, analyze_spectrum, normalize, compare_pair
from ftir_quant.presets import get_preset, PRESETS


def _gaussian(x, center, height, sigma):
    """Generate a Gaussian peak on a flat baseline."""
    return height * np.exp(-0.5 * ((x - center) / sigma) ** 2)


class TestIntegratePeak:
    def test_single_gaussian(self):
        x = np.linspace(1500, 1800, 300)
        y = _gaussian(x, 1700, 1.0, 15)
        area = integrate_peak(x, y, 1700, half_width=40)
        # Tangent-baseline area < full Gaussian area.
        # Full Gaussian: height * sigma * sqrt(2π) ≈ 37.6
        # With tangent baseline at edges (non-zero tails), expect ~34.9
        expected = 34.9
        assert abs(area - expected) / expected < 0.03  # within 3%

    def test_two_peaks(self):
        """Two overlapping peaks — tangent baseline should work."""
        x = np.linspace(1500, 1800, 300)
        y = (_gaussian(x, 1635, 0.8, 15) +
             _gaussian(x, 1700, 1.0, 20))
        area1 = integrate_peak(x, y, 1635, half_width=30)
        area2 = integrate_peak(x, y, 1700, half_width=35)
        assert area1 > 0
        assert area2 > 0
        # 1700 peak is taller + wider → should be larger
        assert area2 > area1

    def test_no_peak(self):
        """Flat baseline should give near-zero area."""
        x = np.linspace(1500, 1800, 100)
        y = np.ones_like(x) * 0.01
        area = integrate_peak(x, y, 1700, half_width=30)
        assert area < 0.01

    def test_few_points(self):
        """Too few points in window — returns 0."""
        x = np.array([1690, 1700, 1710])
        y = np.array([0.5, 0.1, 0.5])  # inverted peak
        area = integrate_peak(x, y, 1700, half_width=5)
        assert area >= 0  # window too narrow, should handle gracefully


class TestAnalyzeSpectrum:
    def test_all_peaks_present(self):
        x = np.linspace(1000, 1800, 800)
        y = np.zeros_like(x)
        for _, center, _ in PRESETS['cs-ta']['peaks']:
            y += _gaussian(x, center, 1.0, 12)
        y += 0.05  # baseline

        areas = analyze_spectrum(x, y, PRESETS['cs-ta']['peaks'])
        for name in areas:
            assert areas[name] > 0, f"{name} should have positive area"


class TestNormalize:
    def test_basic(self):
        areas = {'A': 10, 'B': 5, 'C': 20}
        norm = normalize(areas, 'A')
        assert norm['A'] == 1.0
        assert norm['B'] == 0.5
        assert norm['C'] == 2.0

    def test_zero_is(self):
        areas = {'A': 0, 'B': 5}
        with pytest.raises(ValueError):
            normalize(areas, 'A')


class TestComparePair:
    def test_basic(self):
        a = {'peak1': 1.0, 'peak2': 2.0}
        b = {'peak1': 2.0, 'peak2': 1.0}
        ratios = compare_pair(a, b, 'IS')
        assert ratios['peak1'] == 2.0
        assert ratios['peak2'] == 0.5


class TestPresets:
    def test_all_presets_load(self):
        for name in PRESETS:
            preset = get_preset(name)
            assert 'peaks' in preset
            assert 'internal_standard' in preset
            assert len(preset['peaks']) > 0

    def test_unknown_preset(self):
        with pytest.raises(KeyError):
            get_preset('nonexistent')

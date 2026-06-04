"""
Predefined peak sets and internal standards for common polymer systems.

Peaks are defined as (name, center_wavenumber, half_width).
"""
from typing import Dict, List, Tuple


PeakDef = Tuple[str, float, float]  # (name, center cm⁻¹, half-width cm⁻¹)


# ═══════════════════════════════════════════════════════════
# Peak libraries
# ═══════════════════════════════════════════════════════════

PEAKS_CS_TA: List[PeakDef] = [
    ('C=O (TA ester)',    1715, 30),
    ('Amide I (CS)',      1645, 30),
    ('Amide II (CS)',     1550, 25),
    ('C-O (TA phenolic)', 1205, 30),
    ('C-O-C (CS sacch.)', 1070, 35),
]

PEAKS_GENERAL_POLYMER: List[PeakDef] = [
    ('C=O stretch',       1720, 30),
    ('Amide I',           1645, 30),
    ('Amide II',          1545, 25),
    ('C-O-C',             1100, 40),
    ('O-H bend',          3400, 60),
]


# ═══════════════════════════════════════════════════════════
# Presets (peak set + recommended internal standard)
# ═══════════════════════════════════════════════════════════

PRESETS: Dict[str, Dict] = {
    'cs-ta': {
        'description': 'Chitosan/Tannic acid blend — normalized by Amide I (CS)',
        'peaks': PEAKS_CS_TA,
        'internal_standard': 'Amide I (CS)',
        'note': 'For chitosan-based blends. Amide I reflects CS backbone content.'
    },
    'cs-ta-sacch': {
        'description': 'Chitosan/Tannic acid blend — normalized by C-O-C saccharide (1070 cm⁻¹)',
        'peaks': PEAKS_CS_TA,
        'internal_standard': 'C-O-C (CS sacch.)',
        'note': 'Wet/hydrated samples. 1070 cm⁻¹ avoids water bend overlap at ~1640 cm⁻¹.'
    },
    'general': {
        'description': 'General polymer — normalized by C-O-C (1100 cm⁻¹)',
        'peaks': PEAKS_GENERAL_POLYMER,
        'internal_standard': 'C-O-C',
        'note': 'Generic polymer characterization.'
    },
}


def get_preset(name: str) -> Dict:
    """Get a preset by name. Raises KeyError if not found."""
    if name not in PRESETS:
        available = ', '.join(PRESETS.keys())
        raise KeyError(f"Unknown preset '{name}'. Available: {available}")
    return PRESETS[name]


def list_presets() -> str:
    """Return a formatted list of available presets."""
    lines = []
    for name, info in PRESETS.items():
        lines.append(f"  {name:12s} — {info['description']}")
        lines.append(f"  {'':12s}   IS: {info['internal_standard']}")
        lines.append(f"  {'':12s}   {info['note']}")
        lines.append("")
    return '\n'.join(lines)

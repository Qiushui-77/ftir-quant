# ftir-quant

**FTIR semi-quantitative analysis via internal standard normalization.**

A lightweight Python CLI tool for comparing FTIR spectra using tangent-baseline peak integration and internal-standard normalization. Designed for polymer and materials science labs — compare functional group ratios between two samples without full curve fitting.

## Installation

```bash
pip install ftir-quant
```

For Excel (.xlsx) support:

```bash
pip install ftir-quant[excel]
```

## Quick Start

### Compare two spectra

```bash
ftir-quant compare sample_a.csv sample_b.csv
```

Output:

```
Loading A: sample_a.csv
Loading B: sample_b.csv

----------------------------------------------------------------------
  Internal standard: Amide I (CS)
----------------------------------------------------------------------
Peak                   A(raw)     B(raw)     A(norm)     B(norm)     B/A
----------------------------------------------------------------------
C=O (TA ester)          12.50      25.30       1.250       2.530     2.02
Amide I (CS)            10.00      10.00       1.000       1.000     1.00 <-- IS
Amide II (CS)            5.20       8.10       0.520       0.810     1.56
C-O (TA phenolic)        3.40       5.60       0.340       0.560     1.65
C-O-C (CS sacch.)        8.90       9.10       0.890       0.910     1.02
----------------------------------------------------------------------
  B C=O (TA ester) = 2.0x A
  -> B is richer in this component
```

### Analyze a single spectrum

```bash
ftir-quant analyze sample.csv
```

### List available presets

```bash
ftir-quant list-presets
```

### Save results

```bash
ftir-quant compare sample_a.csv sample_b.csv -o results.csv
```

## Presets

Three built-in presets for common polymer systems:

| Preset | Internal Standard | Use Case |
|--------|-------------------|----------|
| `cs-ta` (default) | Amide I (1645 cm⁻¹) | Dry chitosan/tannic acid blends |
| `cs-ta-sacch` | C-O-C saccharide (1070 cm⁻¹) | Wet/hydrated samples (avoids water interference) |
| `general` | C-O-C (1100 cm⁻¹) | General polymers |

Override the internal standard:

```bash
ftir-quant compare a.csv b.csv -p cs-ta-sacch -s "C=O (TA ester)"
```

## How It Works

1. **Load** — Reads CSV (comma/tab/space) or Excel files with wavenumber and T% (or absorbance)
2. **Convert** — T% -> absorbance: A = 2 - log10(T)
3. **Integrate** — Tangent-baseline method: draws a straight line between the edges of a +/-half-width window around each peak center, integrates the area above it
4. **Normalize** — Divides all peak areas by the internal standard peak area
5. **Compare** — Computes B/A ratios for each peak

### Why internal standard normalization?

Absolute peak areas vary with sample thickness, contact quality, and instrument settings. Normalizing to an internal standard peak cancels out these variables — the ratios directly reflect relative chemical composition.

## Input Format

Two-column data: **wavenumber (cm-1)** and **transmittance (T%)** (or absorbance).

CSV example:
```
4000,98.5
3998,98.3
3996,98.1
...
```

Auto-detects:
- Delimiter: comma, tab, or whitespace
- Header rows (skipped automatically)
- Absorbance vs T% (A > 2 assumed to be T%)

## Python API

```python
from ftir_quant import load_ftir, analyze_spectrum, normalize, compare_pair, get_preset

# Load preset
preset = get_preset('cs-ta-sacch')
peaks = preset['peaks']
is_name = preset['internal_standard']

# Load and analyze
wn_a, A_a = load_ftir('sample_a.csv')
wn_b, A_b = load_ftir('sample_b.csv')

areas_a = analyze_spectrum(wn_a, A_a, peaks)
areas_b = analyze_spectrum(wn_b, A_b, peaks)

norm_a = normalize(areas_a, is_name)
norm_b = normalize(areas_b, is_name)

ratios = compare_pair(norm_a, norm_b, is_name)
# -> {'C=O (TA ester)': 2.02, 'Amide I (CS)': 1.0, ...}
```

## Custom Peaks

Define your own peak set:

```python
from ftir_quant.analysis import analyze_spectrum, normalize
from ftir_quant.io import load_ftir

my_peaks = [
    ('C=O (ester)',  1735, 25),
    ('C=C (phenyl)', 1600, 20),
    ('C-O',          1180, 30),
]

wn, A = load_ftir('sample.csv')
areas = analyze_spectrum(wn, A, my_peaks)
norm = normalize(areas, 'C-O')
```

## Requirements

- Python >= 3.9
- NumPy
- openpyxl (optional, for Excel files)

## License

MIT

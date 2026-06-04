"""
FTIR data I/O — load spectra from CSV or Excel.
"""
import sys
from pathlib import Path
from typing import Tuple

import numpy as np


def load_ftir(path: str) -> Tuple[np.ndarray, np.ndarray]:
    """Load FTIR spectrum from CSV or Excel file.

    Expects two columns: wavenumber (cm⁻¹) and transmittance (T%).
    Returns (wavenumber, absorbance).

    Auto-detects:
    - CSV delimiter (comma, tab, space)
    - Header rows (skips text, finds where numeric data starts)
    - Direct absorbance input (A > 1 detected as already in absorbance)
    """
    ext = Path(path).suffix.lower()

    if ext in ('.xlsx', '.xls'):
        data = _load_excel(path)
    else:
        data = _load_csv(path)

    if data.ndim != 2 or data.shape[1] < 2:
        raise ValueError(
            f"Expected two columns (wavenumber, T% or A) in {path}, "
            f"got shape {data.shape}"
        )

    wn = data[:, 0]
    raw = data[:, 1]

    # Auto-detect: if max value <= ~10, treat as absorbance already
    if np.max(raw) <= 10 and np.max(raw) > 2:
        print(f"  (detected absorbance data — skipping T%→A conversion)")
        A = raw
    else:
        T = np.clip(raw, 0.01, None)
        A = 2 - np.log10(T)

    return wn, A


def _load_csv(path: str) -> np.ndarray:
    """Load CSV with auto delimiter detection."""
    with open(path, 'r') as f:
        first_line = f.readline()

    # Detect delimiter
    if '\t' in first_line:
        delim = '\t'
    elif ',' in first_line:
        delim = ','
    else:
        delim = None  # whitespace

    try:
        data = np.loadtxt(path, delimiter=delim)
    except ValueError:
        # Try skipping header row
        data = np.loadtxt(path, delimiter=delim, skiprows=1)

    return data


def _load_excel(path: str) -> np.ndarray:
    """Load numeric data from Excel, skipping header rows."""
    try:
        import openpyxl
    except ImportError:
        print("Need openpyxl for Excel support. Install: pip install openpyxl")
        sys.exit(1)

    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(min_row=1, values_only=True))

    data_rows = []
    for row in rows:
        try:
            float(row[0])
            float(row[1])
            data_rows.append(row)
        except (ValueError, TypeError, IndexError):
            continue

    if not data_rows:
        raise ValueError(f"No numeric data found in {path}")

    return np.array(data_rows, dtype=float)

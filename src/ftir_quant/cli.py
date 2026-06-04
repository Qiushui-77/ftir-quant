"""
CLI for ftir-quant — FTIR semi-quantitative analysis via internal standard normalization.

Usage:
    ftir-quant compare sample_a.csv sample_b.csv              # pairwise comparison
    ftir-quant compare sample_a.csv sample_b.csv -p cs-ta-sacch  # use saccharide preset
    ftir-quant analyze sample.csv                        # single file analysis
    ftir-quant list-presets                              # show available presets
"""
import argparse
import sys
from pathlib import Path

from .io import load_ftir
from .analysis import analyze_spectrum, normalize, compare_pair
from .presets import get_preset, list_presets, PRESETS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='ftir-quant',
        description='FTIR semi-quantitative analysis via internal standard normalization.',
    )
    sub = parser.add_subparsers(dest='command')

    # ── compare ──
    cmp = sub.add_parser('compare', help='Compare two spectra (e.g. front vs back)')
    cmp.add_argument('sample_a', help='First spectrum (CSV or Excel)')
    cmp.add_argument('sample_b', help='Second spectrum (CSV or Excel)')
    cmp.add_argument('-p', '--preset', default='cs-ta',
                     choices=list(PRESETS.keys()),
                     help='Peak preset to use')
    cmp.add_argument('-s', '--standard', default=None,
                     help='Internal standard peak name (overrides preset default)')
    cmp.add_argument('-o', '--output', default=None,
                     help='Save results to CSV file')
    cmp.add_argument('-q', '--quiet', action='store_true',
                     help='Suppress table output (useful with -o)')

    # ── analyze ──
    an = sub.add_parser('analyze', help='Analyze a single spectrum')
    an.add_argument('sample', help='Spectrum file (CSV or Excel)')
    an.add_argument('-p', '--preset', default='cs-ta',
                    choices=list(PRESETS.keys()),
                    help='Peak preset to use')
    an.add_argument('-s', '--standard', default=None,
                    help='Internal standard peak name (overrides preset default)')
    an.add_argument('-q', '--quiet', action='store_true',
                     help='Machine-readable output (peak<TAB>area)')

    # ── list-presets ──
    sub.add_parser('list-presets', help='Show available peak presets')

    return parser


def _print_table(areas_a, areas_b, norm_a, norm_b, ratios, is_name, label_a, label_b):
    """Print formatted comparison table."""
    header = (f"{'Peak':<22} "
              f"{label_a + '(raw)':>10} "
              f"{label_b + '(raw)':>10} "
              f"{label_a + '(norm)':>12} "
              f"{label_b + '(norm)':>12} "
              f"{'B/A':>8}")
    sep = '-' * len(header)

    print()
    print(sep)
    print(f"  Internal standard: {is_name}")
    print(sep)
    print(header)
    print(sep)

    for name in areas_a:
        a_val = areas_a[name]
        b_val = areas_b.get(name, 0)
        n_a = norm_a[name]
        n_b = norm_b.get(name, 0)
        ratio = ratios.get(name, float('nan'))
        star = ' <-- IS' if name == is_name else ''
        print(f"{name:<22} {a_val:>10.2f} {b_val:>10.2f} "
              f"{n_a:>12.3f} {n_b:>12.3f} {ratio:>8.2f}{star}")

    print(sep)

    # Key ratio summary
    for key_peak in ['C=O (TA ester)', 'C=O stretch', 'Amide I (CS)', 'Amide I']:
        if key_peak in ratios:
            r = ratios[key_peak]
            if r > 1.5:
                print(f"  {label_b} {key_peak} = {r:.1f}× {label_a}")
                print(f"  → {label_b} is richer in this component")
            elif r < 0.67:
                print(f"  {label_a} {key_peak} = {1/r:.1f}× {label_b}")
                print(f"  → {label_a} is richer in this component")
            else:
                print(f"  {label_a}/{label_b} similar ({key_peak} ratio = {r:.2f})")
            break

    print()


def _save_csv(areas_a, areas_b, norm_a, norm_b, ratios, is_name,
              label_a, label_b, path):
    """Save results as CSV."""
    with open(path, 'w') as f:
        f.write(f"Internal standard: {is_name}\n")
        f.write(f"Peak,{label_a}(raw),{label_b}(raw),"
                f"{label_a}(norm),{label_b}(norm),B/A_ratio,IS\n")
        for name in areas_a:
            a_val = areas_a[name]
            b_val = areas_b.get(name, 0)
            n_a = norm_a[name]
            n_b = norm_b.get(name, 0)
            ratio = ratios.get(name, float('nan'))
            is_mark = 'yes' if name == is_name else ''
            f.write(f"{name},{a_val:.4f},{b_val:.4f},"
                    f"{n_a:.4f},{n_b:.4f},{ratio:.4f},{is_mark}\n")
    print(f"Results saved to: {path}")


def cmd_compare(args):
    """Handle the 'compare' subcommand."""
    preset = get_preset(args.preset)
    peaks = preset['peaks']
    is_name = args.standard or preset['internal_standard']

    # Load both spectra
    print(f"Loading A: {args.sample_a}")
    wn_a, A_a = load_ftir(args.sample_a)
    print(f"Loading B: {args.sample_b}")
    wn_b, A_b = load_ftir(args.sample_b)

    # Analyze
    areas_a = analyze_spectrum(wn_a, A_a, peaks)
    areas_b = analyze_spectrum(wn_b, A_b, peaks)

    # Normalize
    norm_a = normalize(areas_a, is_name)
    norm_b = normalize(areas_b, is_name)

    # Compare
    ratios = compare_pair(norm_a, norm_b, is_name)

    # Derive labels from filenames
    label_a = Path(args.sample_a).stem[:8]
    label_b = Path(args.sample_b).stem[:8]

    if not args.quiet:
        _print_table(areas_a, areas_b, norm_a, norm_b, ratios,
                     is_name, label_a, label_b)

    if args.output:
        _save_csv(areas_a, areas_b, norm_a, norm_b, ratios,
                  is_name, label_a, label_b, args.output)


def cmd_analyze(args):
    """Handle the 'analyze' subcommand."""
    preset = get_preset(args.preset)
    peaks = preset['peaks']
    is_name = args.standard or preset['internal_standard']

    wn, A = load_ftir(args.sample)
    areas = analyze_spectrum(wn, A, peaks)
    norm = normalize(areas, is_name)

    if args.quiet:
        for name in areas:
            print(f"{name}\t{areas[name]:.4f}\t{norm[name]:.4f}")
    else:
        print(f"\nSpectrum: {args.sample}")
        print(f"Internal standard: {is_name} ({areas[is_name]:.2f})\n")
        print(f"{'Peak':<22} {'Area':>10} {'Normalized':>12}")
        print('-' * 46)
        for name in areas:
            star = ' <-- IS' if name == is_name else ''
            print(f"{name:<22} {areas[name]:>10.2f} {norm[name]:>12.4f}{star}")


def cmd_list_presets(args):
    """Handle the 'list-presets' subcommand."""
    print("\nAvailable presets:\n")
    print(list_presets())


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.command == 'compare':
        cmd_compare(args)
    elif args.command == 'analyze':
        cmd_analyze(args)
    elif args.command == 'list-presets':
        cmd_list_presets(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()

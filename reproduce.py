"""Reproduce the six source tables and Figure 1 in a new results directory."""
from pathlib import Path
import argparse
import csv
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
NAMES = (
    'candidate_inventory.csv', 'figure1_source.csv',
    'previously_catalogued_probability_comparison.csv',
    'published_value_crosscheck.csv', 'association_window_check.csv',
    'raw_file_inventory.csv',
)


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        return reader.fieldnames, list(reader)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=HERE/'results')
    parser.add_argument('--raw-dir', type=Path, default=HERE/'inputs')
    parser.add_argument('--reference-dir', type=Path,
                        default=HERE/'source_data')
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        parser.error('Output must be a new or empty directory; existing results are preserved.')
    output.mkdir(parents=True, exist_ok=True)
    analysis = subprocess.run(
        [sys.executable, str(HERE/'analyse_o2.py'), '--raw-dir', str(args.raw_dir.resolve()),
         '--outdir', str(output/'source_data')], check=True, capture_output=True, text=True)
    plot = subprocess.run(
        [sys.executable, str(HERE/'plot_o2.py'), '--input', str(output/'source_data/figure1_source.csv'),
         '--outdir', str(output/'figures')], check=True, capture_output=True, text=True)
    checks = {'input_checksums': 'passed', 'tables': {}, 'reference_comparison': 'not available'}
    reference_available = all((args.reference_dir/name).is_file() for name in NAMES)
    for name in NAMES:
        fields, rows = read_csv(output/'source_data'/name)
        entry = {'rows': len(rows), 'columns': len(fields)}
        if reference_available:
            reference = read_csv(args.reference_dir/name)
            entry['all_fields_and_order_match'] = (fields, rows) == reference
        checks['tables'][name] = entry
    if reference_available:
        passed = all(v['all_fields_and_order_match'] for v in checks['tables'].values())
        checks['reference_comparison'] = 'passed' if passed else 'failed'
    else:
        passed = True
    (output/'reproduction_checks.json').write_text(json.dumps(checks, indent=2), encoding='utf-8')
    print(json.dumps(checks, indent=2))
    if not passed:
        raise SystemExit('Generated table differs from its supplied reference; see reproduction_checks.json.')


if __name__ == '__main__':
    main()

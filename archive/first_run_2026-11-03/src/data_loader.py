from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pandas as pd

from config import DATA_INSPECTION_REPORT, OUTPUT_DIR, RAW_DATA


def read_csv_with_schema(path: Path) -> pd.DataFrame:
    """Read the source CSV files using the actual delimiter used in the dataset."""
    df = pd.read_csv(path, sep=';', encoding='utf-8-sig', engine='python')
    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
    return df


def inspect_dataset(df: pd.DataFrame, dataset_name: str) -> Dict[str, object]:
    info = {
        'dataset': dataset_name,
        'shape': df.shape,
        'columns': list(df.columns),
        'missing_values': df.isna().sum().sort_values(ascending=False).to_dict(),
        'duplicate_rows': int(df.duplicated().sum()),
        'sample_rows': df.head(3).to_dict(orient='records'),
    }

    if 'stakeholder_group' in df.columns:
        info['stakeholder_counts'] = df['stakeholder_group'].value_counts(dropna=False).to_dict()
    return info


def save_inspection_report() -> Dict[str, object]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    datasets = {}
    for name, path in RAW_DATA.items():
        if path.exists():
            df = read_csv_with_schema(path)
            datasets[name] = inspect_dataset(df, name)

    report_lines: List[str] = []
    report_lines.append('Dataset inspection report')
    report_lines.append('========================')

    for name in ['unfiltered', 'filtered', 'subreddits']:
        if name not in datasets:
            report_lines.append(f'{name}: file not found')
            continue
        info = datasets[name]
        report_lines.append(f"\nDataset: {name}")
        report_lines.append(f"Number of rows: {info['shape'][0]}")
        report_lines.append(f"Number of columns: {info['shape'][1]}")
        report_lines.append(f"Columns: {', '.join(info['columns'])}")
        report_lines.append(f"Duplicate rows: {info['duplicate_rows']}")
        if 'stakeholder_counts' in info:
            counts = ', '.join(f'{k}={v}' for k, v in info['stakeholder_counts'].items())
            report_lines.append(f"Stakeholder counts: {counts}")

        missing = info['missing_values']
        if missing:
            missing_summary = ', '.join(f'{key}={value}' for key, value in list(missing.items())[:10])
            report_lines.append(f"Missing values (preview): {missing_summary}")

    DATA_INSPECTION_REPORT.write_text('\n'.join(report_lines), encoding='utf-8')
    return datasets


def load_raw_datasets() -> Dict[str, pd.DataFrame]:
    return {
        name: read_csv_with_schema(path)
        for name, path in RAW_DATA.items()
        if path.exists()
    }

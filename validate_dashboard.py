"""Controleer de bronberekeningen en alle HTML-exports; schrijf een anoniem verslag."""

import argparse
import base64
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
import re

import numpy as np
import pandas as pd

from conversion import (
    COVERAGE, SENIOR_EVENTS, conversion_series, event_rows, first_results,
    origin_eligible, origin_thresholds, prepare_results,
)


def read_plot(path):
    html = path.read_text(encoding='utf-8')
    offset = html.index('Plotly.newPlot(') + len('Plotly.newPlot(')
    decoder = json.JSONDecoder()
    values = []
    for i in range(3):
        tail = html[offset:].lstrip()
        value, length = decoder.raw_decode(tail)
        values.append(value)
        offset = len(html) - len(tail) + length
        if i < 2:
            offset = html.index(',', offset) + 1
    return values[1], values[2]


def numeric_array(value):
    if isinstance(value, dict) and 'bdata' in value:
        return np.frombuffer(base64.b64decode(value['bdata']), dtype=value['dtype'])
    return np.array([np.nan if v is None else v for v in value], dtype=float)


def validate_exports(directory):
    records = {}
    expected = re.findall(r'href="(plots/[^"#]+\.html)"', Path('index.html').read_text(encoding='utf-8'))
    assert len(set(expected)) == 54, 'Het dashboard moet 54 verschillende grafieken koppelen'
    for relative in expected:
        path = directory / Path(relative).name
        traces, layout = read_plot(path)
        metadata = layout.get('meta', {})
        assert metadata, f'Ontbrekende rekenmetadata: {path.name}'
        for w in metadata.get('windows', {}).values():
            if w['mean_years'] is None:
                assert w['a_end_year'] is None
            else:
                assert w['mean_years'] > 0
                assert w['followup_years'] == max(1, math.ceil(w['mean_years']))
                assert w['a_end_year'] <= w['b_end_year'] - w['followup_years']
        for trace in traces:
            if trace['type'] == 'bar':
                y = numeric_array(trace['y'])
                assert ((y[np.isfinite(y)] >= 0) & (y[np.isfinite(y)] <= 100)).all()
        records[path.name] = metadata
    return records


def validate_source(df):
    checks = []
    for gender in ['Men', 'Women']:
        data = prepare_results(df, gender)
        for event in COVERAGE:
            for a_rank, b_rank in [(99, 3), (7, 3), (5, 3), (3, 3), (3, 7), (3, 5), (3, 99)]:
                pairs, window = conversion_series(
                    data, [event], SENIOR_EVENTS, a_rank, b_rank, b_end=2026)
                assert pairs['Athlete'].is_unique
                if not pairs.empty:
                    assert pairs['A_Year_num'].le(window.a_end_year).all()
                    first_a = first_results(event_rows(data, [event], a_rank)).set_index('Athlete')
                    dates = pairs.set_index('Athlete')['A_Event_Date']
                    assert dates.eq(first_a.loc[dates.index, 'Event_Date']).all()
                    converted = pairs.dropna(subset=['B_Event_Date'])
                    assert converted['B_Event_Date'].gt(converted['A_Event_Date']).all()
                    # Controleer minimum B onafhankelijk van first_pairs.
                    candidates = event_rows(data, SENIOR_EVENTS, b_rank, end=2026, coverage=False)
                    candidates = candidates.merge(pairs[['Athlete', 'A_Event_Date']], on='Athlete')
                    candidates = candidates[candidates['Event_Date'].gt(candidates['A_Event_Date'])]
                    expected = candidates.groupby('Athlete')['Event_Date'].min()
                    actual = converted.set_index('Athlete')['B_Event_Date']
                    assert actual.eq(expected.reindex(actual.index)).all()
                checks.append({'gender': gender, 'event_a': event, 'a_rank': a_rank, 'b_rank': b_rank,
                               'athletes_in_denominator': len(pairs),
                               'conversions': int(pairs['B_Event_Date'].notna().sum()),
                               'window': asdict(window), 'status': 'geslaagd'})
            eligible = origin_eligible(data, [event])
            limit = origin_thresholds(data, [event])[gender]
            assert eligible['Birth_Lower'].notna().all()
            assert eligible['Birth_Lower'].ge(limit).all()
    return checks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', default='f305075de2044181a8c7897b9b1641ea.csv')
    parser.add_argument('--output', default='plots')
    args = parser.parse_args()
    source = Path(args.data)
    directory = Path(args.output)
    df = pd.read_csv(source, low_memory=False)
    report = {
        'rule_version': '2026-12-07',
        'source': {'file': source.name, 'sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                   'rows': len(df), 'columns': len(df.columns)},
        'scope': 'Rekenregels en exportconsistentie; geen volledige audit van uitslagdekking of identiteit',
        'series_checks': validate_source(df),
        'exports': validate_exports(directory),
    }
    path = directory / 'validation_report.json'
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Geslaagd: {len(report['series_checks'])} bronreeksen en {len(report['exports'])} HTML-exports.")
    print(f'Verslag: {path}')


if __name__ == '__main__':
    main()

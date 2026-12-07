"""Plotly-weergaven van de gedeelde conversie- en herkomstregels."""

from dataclasses import asdict
from html import escape

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from conversion import (
    SENIOR_EVENTS, Window, conversion_series, conversion_window, event_rows,
    first_pairs, first_results, origin_eligible, origin_series, origin_thresholds,
    prepare_results, window_text,
)

TIERS = [('Part', 99, 'Deelname'), ('T7', 7, 'Top 7'), ('T5', 5, 'Top 5'), ('T3', 3, 'Medaille')]
FLOW_GROUP_ORDER = [
    '1e', '2e', '3e', 'Podium', '5e', '7e', 'Top 8', 'Deelname',
    'Geen podium', 'Geen top 8', 'Geen eerdere deelname', 'Geen latere deelname',
]
NAMES = {
    'World Cadet Championships': 'WK Cadetten',
    'European Judo Championships Cadets': 'EK Cadetten',
    'World Junior Championships': 'WK Junioren',
    'European Judo Championships Juniors': 'EK Junioren',
    'European Judo Championships U23': 'EK U23',
    'World Senior Championships': 'WK Senioren', 'Olympic Games': 'Olympische Spelen',
}
FONT = 'HK Grotesk, Open Sans, sans-serif'


def event_name(events):
    return ', '.join(NAMES.get(e, e) for e in events)


def selection_text(gender, european_only=False, dutch_only=False):
    region = 'Nederland' if dutch_only else ('Europa' if european_only else 'wereldwijd')
    return f'{gender}; {region}'


def label(year, event):
    return f'{int(year)} {NAMES.get(event, event)}'


def hover_athletes(pairs):
    converted = pairs.dropna(subset=['B_Event_Date'])
    entries = [f'{escape(str(r.A_Person))}: {r.A_Event_Date:%d-%m-%Y} → '
               f'{r.B_Event_Date:%d-%m-%Y} ({r.Conversion_Time:.2f} jr)'
               for r in converted.itertuples()]
    return '<br>'.join(entries) if entries else 'Geen'


def decorate(fig, title, subtitle, metadata=None):
    fig.update_layout(
        title=dict(text=f'<b>{title}</b><br><span style="font-size:12px">{subtitle}</span>',
                   x=0.01, xanchor='left', y=0.98, yanchor='top'),
        font=dict(family=FONT, size=11), height=850,
        margin=dict(t=180, b=170, l=70, r=35),
        legend=dict(orientation='h', yanchor='top', y=-0.16, x=0),
        meta=metadata or {},
    )
    return fig


def finish(fig, table, export_html_path=None):
    if export_html_path:
        fig.write_html(export_html_path, include_plotlyjs='cdn')
    fig.show()
    return fig, table


def add_conversion_trace(fig, table, prefix, name, color):
    if table.empty:
        return
    customdata = table[[f'{prefix}_Conv', f'{prefix}_Total', f'{prefix}_Hov']].to_numpy()
    percentages = table[f'{prefix}_Pct']
    fig.add_trace(go.Bar(
        name=name, x=table['Event_Label'], y=percentages, marker_color=color,
        text=[f'{p:.0f}%' if pd.notna(p) and p > 0 else '' for p in percentages],
        textposition='auto', customdata=customdata,
        hovertemplate=('<b>%{x}</b><br>' + name + ': %{customdata[0]} / %{customdata[1]}'
                       ' (%{y:.1f}%)<br>%{customdata[2]}<extra></extra>'),
    ))


def conversion_bars(data, events_a, events_b, specifications, start, end):
    series, windows = {}, {}
    for prefix, a_rank, b_rank in specifications:
        series[prefix], windows[prefix] = conversion_series(
            data, events_a, events_b, a_rank, b_rank, start=start, b_end=end)
    # In iedere reeks heeft een judoka precies één A-cohort. Reeksen mogen
    # verschillende eerste A-jaren en observatietermijnen hebben.
    keys = set()
    for pairs in series.values():
        keys.update(zip(pairs['A_Year_num'], pairs['A_Comp.SetDetail']))
    results = []
    for year, event in sorted(keys):
        row = {'Event_Label': label(year, event), 'Year': int(year), 'Event': event}
        for prefix, _, _ in specifications:
            pairs = series[prefix]
            cohort = pairs[pairs['A_Year_num'].eq(year) & pairs['A_Comp.SetDetail'].eq(event)]
            count = int(cohort['B_Event_Date'].notna().sum())
            total = len(cohort)
            row.update({f'{prefix}_Conv': count, f'{prefix}_Total': total,
                        f'{prefix}_Pct': 100 * count / total if total else np.nan,
                        f'{prefix}_Hov': hover_athletes(cohort)})
        results.append(row)
    table = pd.DataFrame(results)
    table.attrs['windows'] = {k: asdict(w) for k, w in windows.items()}
    return table, windows


def plot_forward_conversion_bar_chart(df, cadet_events=None, senior_events=None,
                                     start_year=2009, end_year=2026, gender='All',
                                     european_only=False, dutch_only=False):
    events_a = cadet_events or ['World Cadet Championships']
    events_b = senior_events or SENIOR_EVENTS
    data = prepare_results(df, gender, european_only, dutch_only)
    specs = [(p, 3, rank) for p, rank, _ in TIERS]
    table, windows = conversion_bars(data, events_a, events_b, specs, start_year, end_year)
    fig = go.Figure()
    for (prefix, _, tier), alpha in zip(TIERS, [0.35, 0.55, 0.75, 1]):
        add_conversion_trace(fig, table, prefix, tier, f'rgba(255,102,0,{alpha})')
    # Compatibele kolommen voor bestaande notebookanalyses.
    if not table.empty:
        table['Total_Cohort'] = table['T3_Total']
        for prefix, _, _ in TIERS:
            table[f'{prefix}_Count'] = table[f'{prefix}_Conv']
            table[f'{prefix}_Hover'] = table[f'{prefix}_Hov']
    subtitle = f'{selection_text(gender, european_only, dutch_only)}; eerste A-medaille → eerste latere B per niveau<br>'
    subtitle += '<br>'.join(f'{tier}: {window_text(windows[p])}' for p, _, tier in TIERS)
    decorate(fig, f'Conversie vanaf medaille: {event_name(events_a)} → {event_name(events_b)}',
             subtitle, table.attrs)
    fig.update_layout(barmode='group', yaxis=dict(range=[0, 105], title='Conversie (%)'),
                      xaxis_title='Toernooi en jaar van de eerste A-medaille', margin_t=220)
    return finish(fig, table)


def plot_cohort_to_medal_conversion(df, event_a_list=None, event_b_list=None,
                                  start_year=2000, end_year=2026, gender='All',
                                  european_only=False, dutch_only=False, export_html_path=None):
    events_a = event_a_list or ['World Cadet Championships']
    events_b = event_b_list or SENIOR_EVENTS
    data = prepare_results(df, gender, european_only, dutch_only)
    specs = [(p, rank, 3) for p, rank, _ in TIERS]
    table, windows = conversion_bars(data, events_a, events_b, specs, start_year, end_year)
    fig = go.Figure()
    for (prefix, _, tier), alpha in zip(TIERS, [0.35, 0.55, 0.75, 1]):
        add_conversion_trace(fig, table, prefix, tier, f'rgba(0,55,138,{alpha})')
    subtitle = f'{selection_text(gender, european_only, dutch_only)}; eerste kwalificerende A per niveau → eerste latere B-medaille<br>'
    subtitle += '<br>'.join(f'{tier}: {window_text(windows[p])}' for p, _, tier in TIERS)
    decorate(fig, f'Conversie naar medaille: {event_name(events_a)} → {event_name(events_b)}',
             subtitle, table.attrs)
    fig.update_layout(barmode='group', yaxis=dict(range=[0, 105], title='Conversie naar medaille (%)'),
                      xaxis_title='Toernooi en jaar van de eerste kwalificerende A-prestatie', margin_t=220)
    return finish(fig, table, export_html_path)


def plot_european_youth_conversion_bar_chart(df, start_year=2016, gender='All',
                                           european_only=True, u18_events=None, u21_events=None):
    u18 = u18_events or ['European Judo Championships Cadets', 'EYOF', 'World Cadet Championships']
    u21 = u21_events or ['European Judo Championships Juniors', 'World Junior Championships']
    data = prepare_results(df, gender, european_only)
    # Eén leeftijdspopulatie per A-bronnencombinatie, ook voor de noemer.
    series, limits = {}, {}
    for group, events in [('U18_Comb', u18), ('U21_Comb', u21)]:
        eligible = origin_eligible(data, events, rank=99)
        limits[group] = origin_thresholds(data, events, rank=99)
        for prefix, rank, _ in TIERS:
            series[group, prefix] = origin_series(
                eligible, events, SENIOR_EVENTS, a_rank=rank, b_rank=3, b_start=start_year)
    keys = set()
    for base in series.values():
        keys.update(zip(base['Year_num'], base['Comp.SetDetail']))
    results = []
    for year, event in sorted(keys):
        row = {'Event': label(year, event), 'Year': int(year)}
        for (group, prefix), base in series.items():
            cohort = base[base['Year_num'].eq(year) & base['Comp.SetDetail'].eq(event)]
            achieved = cohort.dropna(subset=['A_Event_Date'])
            total, count = len(cohort), len(achieved)
            entries = [f'{escape(str(r.Person))}: {r.A_Event_Date:%d-%m-%Y} → '
                       f'{r.Event_Date:%d-%m-%Y}' for r in achieved.itertuples()]
            row.update({f'{group}_{prefix}_Total': total,
                        f'{group}_{prefix}_Count': count,
                        f'{group}_{prefix}_Pct': count / total * 100 if total else np.nan,
                        f'{group}_{prefix}_Hover': '<br>'.join(entries) or 'Geen'})
        results.append(row)
    table = pd.DataFrame(results)
    table.attrs['birth_year_thresholds'] = limits
    fig = go.Figure()
    for group, name, rgb in [('U18_Comb', 'U18', '255,102,0'), ('U21_Comb', 'U21', '0,55,138')]:
        for (prefix, _, tier), alpha in zip(TIERS, [0.35, 0.55, 0.75, 1]):
            if table.empty:
                continue
            fig.add_trace(go.Bar(
                name=f'{name} {tier}', x=table['Event'], y=table[f'{group}_{prefix}_Pct'],
                marker_color=f'rgba({rgb},{alpha})',
                customdata=table[[f'{group}_{prefix}_Count', f'{group}_{prefix}_Total',
                                  f'{group}_{prefix}_Hover']].to_numpy(),
                hovertemplate=('<b>%{x}</b><br>' + f'{name} {tier}: '
                               '%{customdata[0]} / %{customdata[1]} (%{y:.1f}%)<br>'
                               '%{customdata[2]}<extra></extra>'),
            ))
    birth_text = '; '.join(f'{g.replace("_Comb", "")}: geboren vanaf '
                           + '/'.join(f'{sex} {year}' for sex, year in lim.items())
                           for g, lim in limits.items())
    decorate(fig, 'Herkomst van WK/OS-medaillewinnaars',
             f'{selection_text(gender, european_only)}; per niveau eenmaal; eerste kwalificerende A → eerste strikt latere B-medaille<br>'
             f'U18: {event_name(u18)}<br>U21: {event_name(u21)}<br>'
             f'{birth_text}; onbekende leeftijd uitgesloten; noemer per reeks', table.attrs)
    fig.update_layout(barmode='group', yaxis=dict(range=[0, 105], title='Herkomst (%)'),
                      xaxis_title='Toernooi en jaar van de gekozen B-medaille', margin_t=220)
    if len(fig.data) == 8:
        fig.update_layout(updatemenus=[dict(type='dropdown', x=0, y=-0.29,
            buttons=[dict(label='Alle niveaus', method='restyle', args=[{'visible': [True] * 8}])]
            + [dict(label=tier, method='restyle',
                    args=[{'visible': [j % 4 == i for j in range(8)]}])
               for i, (_, _, tier) in enumerate(TIERS)])])
    return finish(fig, table)


def placement(rank):
    return f'{int(rank)}e' if pd.notna(rank) and rank in (1, 2, 3, 5, 7) else 'Deelname'


def a_representatives(rows, grouping):
    """Disjuncte flowgroepen; kies de EERSTE prestatie binnen de A-groep."""
    if grouping == 'podium':
        good = first_results(rows[rows['Rank_num'].between(1, 3)])
        rest = first_results(rows[~rows['Athlete'].isin(good['Athlete'])])
        good['A_Group'], rest['A_Group'] = 'Podium', 'Geen podium'
    elif grouping == 'top8':
        good = first_results(rows[rows['Rank_num'].between(1, 8)])
        rest = first_results(rows[~rows['Athlete'].isin(good['Athlete'])])
        good['A_Group'], rest['A_Group'] = 'Top 8', 'Geen top 8'
    else:
        # Iedere plaats is een afzonderlijk kwalificerend niveau.
        best = rows.groupby('Athlete')['Rank_Level'].transform('min')
        good = first_results(rows[rows['Rank_Level'].eq(best)])
        good['A_Group'] = good['Rank_num'].map(placement)
        rest = rows.iloc[:0].copy()
        rest['A_Group'] = pd.Series(dtype=str)
    return pd.concat([good, rest], ignore_index=True)


def build_flow(data, events_a, events_b, grouping, b_target, direction,
               a_start=None, a_end=None, b_start=None, b_end=None, min_birth_year=None):
    target_rank = 8 if b_target == 'top8' else 3
    b = event_rows(data, events_b, 99, start=b_start, end=b_end, coverage=False)
    b_qualifying = b[b['Rank_num'].between(1, target_rank)]
    if direction == 'origination':
        data = origin_eligible(data, events_a, 99, a_start, min_birth_year)
        b = b[b['Athlete'].isin(data['Athlete'])]
        b_qualifying = b_qualifying[b_qualifying['Athlete'].isin(data['Athlete'])]
    a = event_rows(data, events_a, 99, end=(a_end if direction == 'origination' else b_end))
    representatives = a_representatives(a, grouping)
    if a_start is not None:
        representatives = representatives[representatives['Year_num'].ge(a_start)].copy()
    windows = {}
    if direction == 'conversion':
        eligible_parts = []
        for group, rows in representatives.groupby('A_Group'):
            window = conversion_window(rows, b_qualifying, a_end, b_end)
            windows[group] = asdict(window)
            if window.a_end_year is not None:
                eligible_parts.append(rows[rows['Year_num'].le(window.a_end_year)])
        representatives = (pd.concat(eligible_parts) if eligible_parts else representatives.iloc[:0]).copy()
    # Gebruik voor iedere A-groep eerste latere B op het gekozen doelniveau.
    # Zonder doelprestatie blijft eerste latere B-deelname zichtbaar.
    pairs = first_pairs(representatives, b_qualifying)
    fallback = first_pairs(representatives, b)
    paired_ids = pairs.loc[pairs['B_Event_Date'].notna(), 'Athlete']
    replace = fallback[~fallback['Athlete'].isin(paired_ids)]
    pairs = pd.concat([pairs[pairs['Athlete'].isin(paired_ids)], replace], ignore_index=True)
    pairs = pairs.merge(representatives[['Athlete', 'A_Group']], on='Athlete', validate='one_to_one')
    pairs['B_Group'] = pairs['B_Rank_num'].map(
        lambda r: ('Top 8' if 1 <= r <= 8 else 'Geen top 8') if b_target == 'top8'
        else ('Podium' if 1 <= r <= 3 else 'Geen podium'))
    pairs.loc[pairs['B_Event_Date'].isna(), 'B_Group'] = 'Geen latere deelname'
    if direction == 'origination':
        # B-deelnemers zonder voorafgaande A blijven in de herkomstnoemer.
        valid = pairs[pairs['B_Event_Date'].notna()].copy()
        base = first_results(b)
        unpaired = base[~base['Athlete'].isin(valid['Athlete'])]
        missing = pd.DataFrame({
            'Athlete': unpaired['Athlete'], 'A_Group': 'Geen eerdere deelname',
            'B_Person': unpaired['Person'], 'B_Event_Date': unpaired['Event_Date'],
            'B_Year_num': unpaired['Year_num'], 'B_Rank_num': unpaired['Rank_num'],
            'B_Comp.SetDetail': unpaired['Comp.SetDetail'], 'B_Source_Row': unpaired['Source_Row'],
            'B_Group': unpaired['Rank_num'].map(
                lambda r: ('Top 8' if 1 <= r <= 8 else 'Geen top 8') if b_target == 'top8'
                else ('Podium' if 1 <= r <= 3 else 'Geen podium')),
            'Conversion_Time': np.nan,
        })
        pairs = pd.concat([valid, missing], ignore_index=True)
    pairs.attrs['windows'] = windows
    if direction == 'origination':
        pairs.attrs['birth_year_thresholds'] = origin_thresholds(data, events_a, 99, a_start)
    return pairs


def generate_conversion_sankey(df, selected_A, selected_B, gender='All', weight_class='All',
                               smart_weight_filter=True, grouping='default', b_target='default',
                               european_only=False, dutch_only=False, a_start_year=None,
                               a_end_year=None, b_start_year=None, b_end_year=None,
                               min_birth_year=None, print_conversion_table=True,
                               plot_type='both', export_html_path=None):
    data = prepare_results(df, gender, european_only, dutch_only)
    if weight_class != 'All':
        data = data[data['Discipline'].eq(weight_class)]
    figures, tables = {}, {}
    directions = ['origination', 'conversion'] if plot_type == 'both' else [plot_type]
    if not set(directions) <= {'origination', 'conversion'}:
        raise ValueError('plot_type moet origination, conversion of both zijn')
    for direction in directions:
        pairs = build_flow(data, selected_A, selected_B, grouping, b_target, direction,
                           a_start_year, a_end_year, b_start_year, b_end_year, min_birth_year)
        tables[direction] = pairs
        flows = pairs.groupby(['A_Group', 'B_Group'], observed=True).agg(
            Count=('Athlete', 'size'), Avg_Time=('Conversion_Time', 'mean')).reset_index()
        order = {group: i for i, group in enumerate(FLOW_GROUP_ORDER)}
        a_groups = sorted(flows['A_Group'].unique(), key=lambda g: (order.get(g, 50), g))
        b_groups = sorted(flows['B_Group'].unique(), key=lambda g: (order.get(g, 50), g))
        nodes = [('A', g) for g in a_groups] + [('B', g) for g in b_groups]
        volumes_a = flows.groupby('A_Group')['Count'].sum()
        volumes_b = flows.groupby('B_Group')['Count'].sum()
        # Zet de knopen op vaste hoogtes: Plotly mag de prestatievolgorde niet
        # automatisch wijzigen om kruisende verbindingen te verminderen.
        node_x, node_y = [], []
        for side, groups, volumes in [('A', a_groups, volumes_a), ('B', b_groups, volumes_b)]:
            gap = 22 / 500  # node.pad / plothoogte (850 - 180 - 170)
            available = 1 - gap * max(0, len(groups) - 1)
            top = 0
            for group in groups:
                height = available * volumes[group] / volumes.sum()
                node_x.append(0.01 if side == 'A' else 0.99)
                node_y.append(top + height / 2)
                top += height + gap
        denominator = volumes_a if direction == 'conversion' else volumes_b
        custom = []
        for row in flows.itertuples():
            base = row.A_Group if direction == 'conversion' else row.B_Group
            time = f'{row.Avg_Time:.2f} jaar' if pd.notna(row.Avg_Time) else 'n.v.t.'
            custom.append(f'{row.Count / denominator[base] * 100:.1f}%<br>Gem. tijd: {time}')
        def color(group, alpha=0.8):
            if group.lower().startswith('geen'):
                return f'rgba(170,170,170,{alpha})'
            return f'rgba(255,102,0,{alpha})'
        fig = go.Figure(go.Sankey(
            arrangement='fixed',
            node=dict(label=[f'{g} (n={int((volumes_a if side == "A" else volumes_b)[g])})'
                             for side, g in nodes], pad=22, thickness=25,
                      x=node_x, y=node_y,
                      color=[color(g) for _, g in nodes]),
            link=dict(source=[nodes.index(('A', g)) for g in flows['A_Group']],
                      target=[nodes.index(('B', g)) for g in flows['B_Group']],
                      value=flows['Count'], customdata=custom,
                      color=[color(g, 0.35) for g in flows['A_Group']],
                      hovertemplate='Aantal judoka’s: %{value}<br>%{customdata}<extra></extra>'),
        ))
        if direction == 'conversion':
            subtitle = '<br>'.join(f'{g}: {window_text(Window(**w))}'
                                   for g, w in pairs.attrs['windows'].items())
        else:
            limits = pairs.attrs['birth_year_thresholds']
            subtitle = '; '.join(f'{g}: geboren vanaf {y}' for g, y in limits.items())
            subtitle += '; onbekende leeftijd uitgesloten'
        decorate(fig, f'{"Conversie" if direction == "conversion" else "Herkomst"} flowdiagram: '
                 f'{event_name(selected_A)} → {event_name(selected_B)}',
                 f'{selection_text(gender, european_only, dutch_only)}; eerste kwalificerende A → eerste strikt latere B; eenmaal per judoka<br>'
                 f'Doel: {"top 8" if b_target == "top8" else "podium"}; '
                 f'andere deelnemers apart<br>{subtitle}', pairs.attrs)
        if pairs.empty:
            fig.add_annotation(text='Onvoldoende data voor deze selectie', showarrow=False)
        if export_html_path:
            from pathlib import Path
            path = Path(export_html_path)
            if len(directions) > 1:
                path = path.with_name(f'{path.stem}_{direction}{path.suffix}')
            fig.write_html(path, include_plotlyjs='cdn')
        if print_conversion_table:
            print(flows.to_string(index=False))
        fig.show()
        figures[direction] = fig
    return figures, tables

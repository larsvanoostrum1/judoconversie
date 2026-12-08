"""Eenmaal per judoka: eerste kwalificerende A en eerste strikt latere B.

De populatie en tijdsvensters blijven apart van de Plotly-presentatie.
Zie METHODOLOGIE.md voor de historische regels en databronbeperkingen.
"""

from dataclasses import dataclass, asdict
import math

import numpy as np
import pandas as pd

YEAR_DAYS = 365.2425
SENIOR_EVENTS = ['World Senior Championships', 'Olympic Games']
EJU_CODES = set('ALB AND ARM AUT AZE BLR BEL BIH BUL CRO CYP CZE DEN EST FIN FRA '
                'GEO GER GBR GRE HUN ISL IRL ISR ITA KOS LAT LIE LTU LUX MLT MDA '
                'MON MNE NED MKD NOR POL POR ROU RUS SMR SRB SVK SLO ESP SWE SUI '
                'TUR UKR AIN'.split())

# Eerste bruikbare waarnemingen in deze Podium-export, GEEN oprichtingsjaren.
# Per niveau: vanaf welk jaar ook niet-medaillewinnaars worden waargenomen?
COVERAGE = {
    'World Cadet Championships': {3: 2009, 99: 2009},
    'European Judo Championships Cadets': {3: 2000, 99: 2005},
    'World Junior Championships': {3: 2000, 99: 2000},
    'European Judo Championships Juniors': {3: 2000, 99: 2004},
    'European Judo Championships U23': {3: 2003, 99: 2004},
    'EYOF': {3: 2013, 99: 2013},
}


def max_age(event, year):
    """Leeftijd in het kalenderjaar, inclusief de bovengrens."""
    if event in ('World Cadet Championships', 'European Judo Championships Cadets'):
        return 16 if year < 2013 else 17
    if event in ('World Junior Championships', 'European Judo Championships Juniors'):
        return 19 if year < 2013 else 20
    if event == 'EYOF':
        return 16 if year < 2013 else 17
    if event == 'European Judo Championships U23':
        return 22
    raise ValueError(f'Geen historische leeftijdsregel voor {event!r}')


def coverage_start(event, rank=99, gender='All'):
    rule = COVERAGE[event]
    start = rule[3 if rank <= 3 else 99]
    # In 2000 zijn voor vrouwen op WK junioren alleen top-7-resultaten aanwezig.
    if event == 'World Junior Championships' and rank > 7 and gender != 'Men':
        start = 2002
    return start


def rank_number(values):
    text = values.astype('string').str.strip().str.lower()
    return pd.to_numeric(text.str.replace(r'(st|nd|rd|th)$', '', regex=True), errors='coerce')


def prepare_results(df, gender='All', european_only=False, dutch_only=False):
    """Normaliseer zonder de bron te wijzigen; behoud bronrij en bronwaarden."""
    out = df.copy()
    out['Source_Row'] = np.arange(len(out))
    out = out.dropna(subset=['Person'])
    out = out[out['Person'].astype(str).str.strip().ne('')].copy()
    # Teams hebben soms ook een naam; het dashboard betreft individuele judoka's.
    if 'Team Members' in out:
        out = out[out['Team Members'].fillna('No').astype(str).str.lower().ne('yes')]
    out = out[out['Gender'].isin(['Men', 'Women'])].copy()
    if gender and gender.lower() != 'all':
        out = out[out['Gender'].str.lower().eq(gender.lower())].copy()
    out['Year_num'] = pd.to_numeric(out['Year'], errors='coerce')
    # Geen datum uit alleen een jaartal verzinnen: daarmee is strikt later onbekend.
    out['Event_Date'] = pd.to_datetime(out['Date'], format='mixed', errors='coerce')
    out.loc[out['Event_Date'].dt.year.ne(out['Year_num']), 'Event_Date'] = pd.NaT
    out['Rank_num'] = rank_number(out['Rank'])
    # Ontbrekende plaatsing is nog steeds een waargenomen deelname.
    out['Rank_Level'] = out['Rank_num'].fillna(99)
    out['Rank_Level'] = out['Rank_Level'].where(out['Rank_Level'].gt(0), 99)

    empty = pd.Series(np.nan, index=out.index)
    dob = pd.to_datetime(out.get('DoB', empty), format='mixed', errors='coerce')
    yob = pd.to_numeric(out.get('YoB', empty), errors='coerce')
    yob = yob.where(yob.mod(1).eq(0))
    birth = dob.dt.year.fillna(yob)
    birth = birth.where(birth.between(1800, out['Year_num']))
    # Naam + geslacht + expliciet geboortejaar voorkomt samenvoegen van naamgenoten.
    name = out['Person'].astype(str) + '|' + out['Gender'].astype(str)
    years = birth.groupby(name).agg(['min', 'max'])
    unique = years['min'].where(years['min'].eq(years['max']))
    birth = birth.fillna(name.map(unique))
    out['Athlete'] = name + '|' + birth.astype('Int64').astype('string').fillna('onbekend')
    out['Birth_Lower'] = birth
    out['Birth_Upper'] = birth

    # Voltooide leeftijd geeft zonder verjaardag twee mogelijke geboortejaren.
    # Neem alleen op als zelfs het oudste mogelijke geboortejaar voldoet.
    age = pd.to_numeric(out.get('Age', empty), errors='coerce')
    age = age.where(age.between(0, 120) & age.mod(1).eq(0))
    out['Birth_Lower'] = out['Birth_Lower'].fillna(out['Year_num'] - age - 1)
    out['Birth_Upper'] = out['Birth_Upper'].fillna(out['Year_num'] - age)
    lower = out.groupby('Athlete')['Birth_Lower'].transform('max')
    upper = out.groupby('Athlete')['Birth_Upper'].transform('min')
    out['Birth_Lower'] = lower.where(lower.le(upper))
    out['Birth_Upper'] = upper.where(lower.le(upper))

    if dutch_only or european_only:
        code = out.get('Country Code', pd.Series('', index=out.index)).astype(str).str.upper()
        nation = out.get('Nationality', pd.Series('', index=out.index)).astype(str).str.upper()
        if dutch_only:
            mask = code.eq('NED') | nation.eq('NED')
        else:
            continent = out.get('Continent', pd.Series('', index=out.index)).astype(str).str.lower()
            mask = continent.eq('europe') | code.isin(EJU_CODES) | nation.isin(EJU_CODES)
        out = out[out['Athlete'].isin(out.loc[mask, 'Athlete'])].copy()
    return out


def event_rows(data, events, rank=99, start=None, end=None, coverage=True):
    rows = data[data['Comp.SetDetail'].isin(events)].copy()
    if rank != 99:
        rows = rows[rows['Rank_num'].between(1, rank)].copy()
    if coverage and not rows.empty:
        starts = rows.apply(lambda r: coverage_start(r['Comp.SetDetail'], rank, r['Gender']), axis=1)
        rows = rows[rows['Year_num'].ge(starts)].copy()
    if start is not None:
        rows = rows[rows['Year_num'].ge(start)]
    if end is not None:
        rows = rows[rows['Year_num'].le(end)]
    return rows


def first_results(rows):
    return (rows.dropna(subset=['Event_Date'])
            .sort_values(['Event_Date', 'Comp.SetDetail', 'Source_Row'], kind='stable')
            .drop_duplicates('Athlete').copy())


def first_pairs(a_rows, b_rows):
    """Bevries eerst A. Kies daarna per judoka de eerste B met B.datum > A.datum."""
    a = first_results(a_rows)
    b = b_rows.merge(a[['Athlete', 'Event_Date']].rename(columns={'Event_Date': 'A_Date'}),
                     on='Athlete', how='inner')
    b = first_results(b[b['Event_Date'].gt(b['A_Date'])])
    columns = ['Athlete', 'Person', 'Event_Date', 'Year_num', 'Rank_num', 'Comp.SetDetail', 'Source_Row']
    result = a[columns].rename(columns={c: 'A_' + c for c in columns if c != 'Athlete'})
    result = result.merge(b[columns].rename(columns={c: 'B_' + c for c in columns if c != 'Athlete'}),
                          on='Athlete', how='left', validate='one_to_one')
    result['Conversion_Time'] = (result['B_Event_Date'] - result['A_Event_Date']).dt.days / YEAR_DAYS
    return result


@dataclass(frozen=True)
class Window:
    b_end_year: int
    a_end_year: int | None
    mean_years: float | None
    followup_years: int | None
    converted_athletes: int


def conversion_window(a_rows, b_rows, a_end_year=None, b_end_year=None):
    if b_end_year is None:
        years = b_rows['Year_num'].dropna()
        if years.empty:
            raise ValueError('Geen B-resultaten om het observatievenster te bepalen.')
        b_end_year = int(years.max())
    b = b_rows[b_rows['Year_num'].le(b_end_year)]
    pairs = first_pairs(a_rows, b)
    times = pairs['Conversion_Time'].dropna()
    if times.empty:
        return Window(int(b_end_year), None, None, None, 0)
    mean = float(times.mean())
    wait = max(1, math.ceil(mean))
    cutoff = int(b_end_year) - wait
    if a_end_year is not None:
        cutoff = min(cutoff, int(a_end_year))
    return Window(int(b_end_year), cutoff, mean, wait, len(times))


def conversion_series(data, events_a, events_b, a_rank=99, b_rank=3,
                      start=None, a_end=None, b_start=None, b_end=None, raw=False):
    """Bij raw blijven alle waargenomen cohorten over; het tijdsvenster is dan None."""
    # Kies eerste A ook VOOR de gevraagde start, zodat terugkerende judoka's
    # niet alsnog als nieuwe instroom in een later jaar worden geteld.
    a = first_results(event_rows(data, events_a, a_rank, coverage=not raw))
    a = a if start is None else a[a['Year_num'].ge(start)]
    b = event_rows(data, events_b, b_rank, start=b_start, end=b_end, coverage=False)
    if raw:
        # Ruwe waarnemingen: ook recente cohorten en reeksen zonder conversies.
        # Alleen expliciete periodegrenzen gelden; geen berekende wachttijd.
        cutoff = a_end if a_end is not None else b_end
        if cutoff is not None:
            a = a[a['Year_num'].le(cutoff)]
        pairs = first_pairs(a, b)
        pairs.attrs['population'] = 'raw'
        return pairs, None
    window = conversion_window(a, b, a_end, b_end)
    pairs = first_pairs(a, b)
    if window.a_end_year is None:
        pairs = pairs.iloc[:0].copy()
    else:
        pairs = pairs[pairs['A_Year_num'].le(window.a_end_year)].copy()
    pairs.attrs['window'] = asdict(window)
    return pairs, window


def origin_thresholds(data, events, rank=99, start=None):
    """Voor een combinatie moeten alle gekozen A-bronnen observeerbaar zijn."""
    thresholds = {}
    for gender in data['Gender'].unique():
        bounds = []
        for event in events:
            first = coverage_start(event, rank, gender)
            if start is not None:
                first = max(first, start)
            bounds.append(first - max_age(event, first))
        thresholds[gender] = max(bounds)
    return thresholds


def origin_eligible(data, events, rank=99, start=None, min_birth_year=None):
    thresholds = origin_thresholds(data, events, rank, start)
    limit = data['Gender'].map(thresholds)
    if min_birth_year is not None:
        limit = limit.clip(lower=min_birth_year)
    return data[data['Birth_Lower'].notna() & data['Birth_Lower'].ge(limit)].copy()


def origin_series(data, events_a, events_b, a_rank=99, b_rank=3,
                  a_start=None, a_end=None, b_start=None, b_end=None, min_birth_year=None,
                  raw=False):
    """Bij raw telt iedere judoka per B-editie, met alleen strikt eerdere A."""
    eligible = data if raw else origin_eligible(data, events_a, a_rank, a_start, min_birth_year)
    a = first_results(event_rows(eligible, events_a, a_rank, start=a_start, end=a_end,
                                 coverage=not raw))
    b = event_rows(eligible, events_b, b_rank, start=b_start, end=b_end, coverage=False)
    if raw:
        # Een terugkerende medaillewinnaar telt bij iedere B-editie opnieuw.
        # Dubbele bronrijen tellen binnen hetzelfde toernooi en jaar eenmaal.
        base = (b.dropna(subset=['Event_Date'])
                .sort_values(['Event_Date', 'Source_Row'], kind='stable')
                .drop_duplicates(['Athlete', 'Year_num', 'Comp.SetDetail']).copy())
        a_columns = ['Event_Date', 'Year_num', 'Rank_num']
        base = base.merge(a[['Athlete', *a_columns]].rename(
            columns={column: f'A_{column}' for column in a_columns}),
            on='Athlete', how='left', validate='many_to_one')
        prior = base['A_Event_Date'].lt(base['Event_Date'])
        for column in a_columns:
            base[f'A_{column}'] = base[f'A_{column}'].where(prior)
        base['Conversion_Time'] = (base['Event_Date'] - base['A_Event_Date']).dt.days / YEAR_DAYS
        return base
    # Met A: eerste latere B; zonder zo'n paar blijft eerste B in de noemer.
    pairs = first_pairs(a, b)
    paired = pairs.dropna(subset=['B_Event_Date'])
    base = first_results(b).set_index('Athlete')
    if not paired.empty:
        later = b.merge(paired[['Athlete', 'B_Source_Row']], on='Athlete')
        later = later[later['Source_Row'].eq(later['B_Source_Row'])].set_index('Athlete')
        base.loc[later.index, base.columns] = later[base.columns]
    base = base.reset_index()
    base = base.merge(paired[['Athlete', 'A_Event_Date', 'A_Year_num', 'A_Rank_num', 'Conversion_Time']],
                      on='Athlete', how='left', validate='one_to_one')
    return base


def window_text(window):
    if window.mean_years is None:
        return 'Onvoldoende conversies om een observatietermijn te bepalen'
    return (f'A t/m {window.a_end_year}; B t/m {window.b_end_year}; '
            f'gemiddeld {window.mean_years:.2f} jaar (n={window.converted_athletes}); '
            f'{window.followup_years} jaar observatietijd')

"""Regressiecontroles voor ruwe staafgrafieken, volgorde en gefilterde flows."""
import unittest
from unittest.mock import patch

import pandas as pd

from conversion import (
    conversion_series, conversion_window, event_rows, first_pairs, first_results,
    max_age, origin_eligible, origin_series, origin_thresholds, prepare_results,
)
from dashboard import (
    build_flow, conversion_bars, plot_cohort_to_medal_conversion,
    plot_european_youth_conversion_bar_chart, plot_forward_conversion_bar_chart,
)

A = 'World Cadet Championships'
B = 'World Senior Championships'


def result(person, date, event=A, rank=3, dob='01-Jan-1993', **extra):
    return {'Person': person, 'Date': date, 'Year': pd.Timestamp(date).year,
            'Comp.SetDetail': event, 'Rank': rank, 'Gender': 'Women', 'DoB': dob,
            **extra}


class ConversionTests(unittest.TestCase):
    def setUp(self):
        self.data = prepare_results(pd.DataFrame([
            result('X', '2010-05-01', rank=7),
            result('X', '2011-05-01', rank=3),
            result('X', '2014-05-01', rank=1),
            result('X', '2009-05-01', B, 1),
            result('X', '2011-04-30', B, 2),
            result('X', '2011-05-01', B, 1),
            result('X', '2011-05-02', B, 9),
            result('X', '2013-05-02', B, 3),
            result('X', '2014-05-02', B, 1),
            result('X', '2013-05-02', B, 3),  # dubbele bronrij
        ]))

    def test_first_qualifying_a_first_strictly_later_b(self):
        a = event_rows(self.data, [A], 3)
        b = event_rows(self.data, [B], 3, coverage=False)
        pairs = first_pairs(a, b)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs.iloc[0]['A_Event_Date'], pd.Timestamp('2011-05-01'))
        self.assertEqual(pairs.iloc[0]['B_Event_Date'], pd.Timestamp('2013-05-02'))
        self.assertGreater(pairs.iloc[0]['Conversion_Time'], 2)

    def test_same_year_later_date_is_allowed(self):
        a = event_rows(self.data, [A], 3)
        b = event_rows(self.data, [B], 99, coverage=False)
        pairs = first_pairs(a, b)
        self.assertEqual(pairs.iloc[0]['B_Event_Date'], pd.Timestamp('2011-05-02'))

    def test_mean_is_per_athlete_and_rounded_up(self):
        a = event_rows(self.data, [A], 3)
        b = event_rows(self.data, [B], 3, coverage=False)
        w = conversion_window(a, b, b_end_year=2026)
        self.assertEqual(w.converted_athletes, 1)
        self.assertEqual(w.followup_years, 3)
        self.assertEqual(w.a_end_year, 2023)

    def test_explicit_cutoff_cannot_shorten_required_wait(self):
        a = event_rows(self.data, [A], 3)
        b = event_rows(self.data, [B], 3, coverage=False)
        self.assertEqual(conversion_window(a, b, 2025, 2026).a_end_year, 2023)
        self.assertEqual(conversion_window(a, b, 2020, 2026).a_end_year, 2020)

    def test_no_conversions_has_no_invented_mean_or_zero_wait(self):
        a = event_rows(self.data, [A], 3)
        b = event_rows(self.data, [B], 3, end=2010, coverage=False)
        w = conversion_window(a, b, b_end_year=2026)
        self.assertIsNone(w.mean_years)
        self.assertIsNone(w.a_end_year)

    def test_cannot_reenter_after_start(self):
        pairs, _ = conversion_series(self.data, [A], [B], 3, 3, start=2012, b_end=2026)
        self.assertTrue(pairs.empty)

    def test_future_b_results_are_excluded(self):
        pairs, w = conversion_series(self.data, [A], [B], 3, 3, b_end=2012)
        self.assertTrue(pairs.empty)
        self.assertIsNone(w.mean_years)

    def test_a_cutoff_below_on_above_boundary(self):
        rows = []
        for person, year in [('Ouder', 2022), ('Grens', 2023), ('Recenter', 2024)]:
            rows.extend([result(person, f'{year}-01-01'), result(person, '2025-07-01', B)])
        data = prepare_results(pd.DataFrame(rows))
        pairs, w = conversion_series(data, [A], [B], 3, 3, b_end=2026)
        self.assertEqual(w.a_end_year, 2023)
        self.assertEqual(set(pairs.A_Person), {'Ouder', 'Grens'})

    def test_one_a_cohort_per_level(self):
        table, _ = conversion_bars(self.data, [A], [B], [('T3', 3, 3), ('T7', 7, 3)], 2009, 2026)
        self.assertEqual(table['T3_Total'].sum(), 1)
        self.assertEqual(table['T7_Total'].sum(), 1)
        self.assertEqual(table.loc[table.T3_Total.eq(1), 'Year'].item(), 2011)
        self.assertEqual(table.loc[table.T7_Total.eq(1), 'Year'].item(), 2010)

    def test_unknown_dates_cannot_establish_order(self):
        data = self.data.copy()
        data['Event_Date'] = pd.NaT
        self.assertTrue(first_results(data).empty)

    def test_name_and_birthyear_disambiguate(self):
        data = prepare_results(pd.DataFrame([
            result('Naamgenoot', '2010-05-01', dob='01-Jan-1993'),
            result('Naamgenoot', '2011-05-01', dob='01-Jan-1994'),
        ]))
        self.assertEqual(len(first_results(data)), 2)

    def test_flow_uses_first_podium_and_first_later_target(self):
        pairs = build_flow(self.data, [A], [B], 'podium', 'top8', 'conversion',
                           a_start=2009, b_end=2026)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs.iloc[0]['A_Event_Date'], pd.Timestamp('2011-05-01'))
        self.assertEqual(pairs.iloc[0]['B_Event_Date'], pd.Timestamp('2013-05-02'))


class RawBarChartTests(unittest.TestCase):
    def test_recent_cohorts_and_zero_conversions_remain_visible(self):
        data = prepare_results(pd.DataFrame([
            result('Lang traject', '2010-05-01'),
            result('Lang traject', '2020-05-01', B),
            result('Recent', '2026-05-01'),
            result('Recent', '2026-05-02', B),
            result('Zelfde dag', '2026-05-01'),
            result('Zelfde dag', '2026-05-01', B),
            result('Zonder B', '2026-05-01'),
        ]))
        table, _ = conversion_bars(data, [A], [B], [('T3', 3, 3)], 2009, 2026)
        recent = table.set_index('Year').loc[2026]
        self.assertEqual(recent.T3_Total, 3)
        self.assertEqual(recent.T3_Conv, 1)
        self.assertAlmostEqual(recent.T3_Pct, 100 / 3)
        zero, _ = conversion_bars(data, [A], [B], [('T3', 3, 1)], 2009, 2026)
        self.assertEqual(zero.T3_Total.sum(), 4)
        self.assertTrue(zero.T3_Pct.eq(0).all())
        self.assertEqual(table.attrs['population'], 'raw')
        self.assertNotIn('windows', table.attrs)

    def test_raw_conversion_keeps_early_results_and_respects_explicit_period(self):
        event = 'European Judo Championships Cadets'
        data = prepare_results(pd.DataFrame([
            result('Eerste editie', '2000-05-01', event, rank=7),
            result('Eerste editie', '2006-05-01', event, rank=7),
            result('Eerste editie', '2010-05-01', B),
            result('Toekomstige B', '2026-05-01', event),
            result('Toekomstige B', '2027-05-01', B),
            result('Toekomstige A', '2027-05-01', event),
        ]))
        pairs, window = conversion_series(data, [event], [B], start=2000, b_end=2026, raw=True)
        self.assertIsNone(window)
        self.assertEqual(len(pairs), 2)
        base = pairs.set_index('A_Person')
        self.assertEqual(base.loc['Eerste editie', 'A_Event_Date'], pd.Timestamp('2000-05-01'))
        self.assertTrue(pd.isna(base.loc['Toekomstige B', 'B_Event_Date']))
        later, _ = conversion_series(data, [event], [B], start=2005, b_end=2026, raw=True)
        self.assertNotIn('Eerste editie', set(later.A_Person))

    def test_raw_origin_includes_all_ages_and_requires_strict_order(self):
        event = 'European Judo Championships Cadets'
        data = prepare_results(pd.DataFrame([
            result('Ouder', '2000-05-01', event, dob='01-Jan-1970'),
            result('Ouder', '2016-05-01', B, dob='01-Jan-1970'),
            result('Onbekend', '2000-05-01', event, dob=None),
            result('Onbekend', '2016-05-01', B, dob=None),
            result('Zelfde dag', '2016-05-01', event),
            result('Zelfde dag', '2016-05-01', B),
            result('A later', '2016-05-02', event),
            result('A later', '2016-05-01', B),
            result('Geen A', '2016-05-01', B),
        ]))
        base = origin_series(data, [event], [B], b_start=2016, raw=True).set_index('Person')
        self.assertEqual(len(base), 5)
        self.assertEqual(set(base.dropna(subset=['A_Event_Date']).index), {'Ouder', 'Onbekend'})
        self.assertTrue(base.loc[['Ouder', 'Onbekend'], 'Event_Date'].gt(
            base.loc[['Ouder', 'Onbekend'], 'A_Event_Date']).all())

    def test_raw_origin_counts_every_b_edition_and_checks_a_for_each(self):
        data = prepare_results(pd.DataFrame([
            result('X', '2016-05-01', B),
            result('X', '2016-05-01', B),  # dubbele bronrij
            result('X', '2017-05-01', B),
            result('X', '2018-05-01', A),
            result('X', '2018-05-01', B),  # dezelfde dag is geen herkomst
            result('X', '2019-05-01', B),
            result('X', '2019-08-01', 'Olympic Games'),
            result('X', '2020-05-01', B),
            result('Geen A', '2016-05-01', B, dob=None),
            result('Geen A', '2020-05-01', B, dob=None),
        ]))
        events_b = [B, 'Olympic Games']
        base = origin_series(data, [A], events_b, b_start=2016, raw=True)
        self.assertEqual(len(base), 8)
        self.assertFalse(base.duplicated(['Athlete', 'Year_num', 'Comp.SetDetail']).any())
        self.assertEqual(base.groupby('Year_num').size().to_dict(),
                         {2016: 2, 2017: 1, 2018: 1, 2019: 2, 2020: 2})
        self.assertEqual(base.A_Event_Date.notna().sum(), 3)
        self.assertTrue(base.loc[base.Year_num.le(2018), 'A_Event_Date'].isna().all())
        self.assertTrue(base.loc[base.Person.eq('Geen A'), 'A_Event_Date'].isna().all())
        gold = origin_series(data, [A], events_b, a_rank=1, b_start=2016, raw=True)
        self.assertEqual(set(gold.Source_Row), set(base.Source_Row))
        self.assertTrue(gold.A_Event_Date.isna().all())

    @patch('plotly.graph_objects.Figure.show')
    def test_all_three_chart_functions_use_raw_populations(self, _show):
        event = 'European Judo Championships Cadets'
        df = pd.DataFrame([
            result('Onbekend', '2025-05-02', B, dob=None),
            result('Onbekend', '2026-05-01', event, dob=None),
            result('Onbekend', '2026-05-02', B, dob=None),
            result('Geen conversie', '2026-05-01', event, dob=None),
            result('Ouder zonder A', '2026-05-02', B, dob='01-Jan-1970'),
            result('Ouder zonder A', '2025-05-02', B, dob='01-Jan-1970'),
        ])
        forward, forward_table = plot_forward_conversion_bar_chart(
            df, cadet_events=[event], start_year=2000)
        medal, medal_table = plot_cohort_to_medal_conversion(
            df, event_a_list=[event], start_year=2000)
        origin, origin_table = plot_european_youth_conversion_bar_chart(
            df, european_only=False, u18_events=[event], u21_events=[event])
        for fig, table in [(forward, forward_table), (medal, medal_table)]:
            self.assertEqual(table.T3_Total.sum(), 2)
            self.assertEqual(table.T3_Conv.sum(), 1)
            self.assertEqual(fig.layout.meta['population'], 'raw')
            self.assertNotIn('windows', fig.layout.meta)
        self.assertEqual(origin_table.U18_Comb_Part_Total.sum(), 4)
        self.assertEqual(origin_table.U18_Comb_Part_Count.sum(), 1)
        per_year = origin_table.set_index('Year')
        self.assertEqual(per_year.loc[2025, 'U18_Comb_Part_Total'], 2)
        self.assertEqual(per_year.loc[2025, 'U18_Comb_Part_Count'], 0)
        self.assertEqual(per_year.loc[2026, 'U18_Comb_Part_Total'], 2)
        self.assertEqual(per_year.loc[2026, 'U18_Comb_Part_Count'], 1)
        self.assertEqual(origin.layout.meta['counting_unit'], 'athlete_per_b_edition')
        self.assertNotIn('birth_year_thresholds', origin.layout.meta)


class OriginTests(unittest.TestCase):
    def test_cadet_history_and_2009_birth_boundary(self):
        self.assertEqual(max_age(A, 2009), 16)
        self.assertEqual(max_age(A, 2012), 16)
        self.assertEqual(max_age(A, 2013), 17)
        data = prepare_results(pd.DataFrame([
            result('Te oud', '2016-05-01', B, dob='31-Dec-1992'),
            result('Grens', '2016-05-01', B, dob='01-Jan-1993'),
            result('Jonger', '2016-05-01', B, dob='01-Jan-1994'),
            result('Onbekend', '2016-05-01', B, dob=None),
        ]))
        included = origin_eligible(data, [A])
        self.assertEqual(set(included.Person), {'Grens', 'Jonger'})
        self.assertEqual(origin_thresholds(data, [A]), {'Women': 1993})

    def test_age_only_uses_oldest_possible_birthyear(self):
        data = prepare_results(pd.DataFrame([
            result('Grens onzeker', '2009-05-01', B, dob=None, Age=16),
            result('Zeker jong', '2009-05-01', B, dob=None, Age=15),
            result('Ongeldig', '2009-05-01', B, dob=None, Age=-1),
            result('Tekst', '2009-05-01', B, dob=None, Age='onbekend'),
        ]))
        self.assertEqual(set(origin_eligible(data, [A]).Person), {'Zeker jong'})

    def test_yob_and_known_dob_on_other_result(self):
        data = prepare_results(pd.DataFrame([
            result('X', '2010-05-01', dob='01-Jan-1993'),
            result('X', '2016-05-01', B, dob=None),
            result('Y', '2016-05-01', B, dob=None, YoB=1993),
            result('Fractioneel', '2016-05-01', B, dob=None, YoB=1993.5),
        ]))
        self.assertEqual(set(origin_eligible(data, [A]).Person), {'X', 'Y'})

    def test_unknown_age_excluded_from_origin_denominator(self):
        data = prepare_results(pd.DataFrame([
            result('X', '2010-05-01'), result('X', '2016-05-01', B),
            result('Onbekend', '2016-05-01', B, dob=None),
            result('Geen A', '2016-05-01', B),
            result('Te oud', '2016-05-01', B, dob='01-Jan-1992'),
        ]))
        base = origin_series(data, [A], [B])
        self.assertEqual(set(base.Person), {'X', 'Geen A'})
        self.assertEqual(base.A_Event_Date.notna().sum(), 1)

    def test_later_a_is_not_prior_origin_but_later_b_can_qualify(self):
        data = prepare_results(pd.DataFrame([
            result('X', '2010-05-01', B), result('X', '2011-05-01'),
            result('X', '2014-05-01', B), result('X', '2016-05-01', B),
            result('Y', '2010-05-01', B), result('Y', '2011-05-01'),
        ]))
        base = origin_series(data, [A], [B]).set_index('Person')
        self.assertEqual(len(base), 2)
        self.assertEqual(base.loc['X', 'Event_Date'], pd.Timestamp('2014-05-01'))
        self.assertTrue(pd.isna(base.loc['Y', 'A_Event_Date']))

    def test_combinations_require_all_sources_observable(self):
        data = prepare_results(pd.DataFrame([result('X', '2016-05-01', B)]))
        self.assertEqual(origin_thresholds(data, [A, 'EYOF']), {'Women': 1996})

    def test_partial_women_junior_coverage(self):
        data = prepare_results(pd.DataFrame([result('X', '2016-05-01', B)]))
        self.assertEqual(origin_thresholds(data, ['World Junior Championships'], 99), {'Women': 1983})
        self.assertEqual(origin_thresholds(data, ['World Junior Championships'], 3), {'Women': 1981})


if __name__ == '__main__':
    unittest.main()

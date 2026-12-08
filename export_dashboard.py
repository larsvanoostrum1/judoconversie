"""Herbouw alle 54 lokale dashboardgrafieken uit de Podium-export."""
from pathlib import Path
import argparse
import pandas as pd
import plotly.graph_objects as go
from dashboard import (
    generate_conversion_sankey,
    plot_european_youth_conversion_bar_chart,
    plot_forward_conversion_bar_chart,
    plot_cohort_to_medal_conversion,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', default='f305075de2044181a8c7897b9b1641ea.csv')
    parser.add_argument('--output', default='plots')
    args = parser.parse_args()
    df = pd.read_csv(args.data, low_memory=False)
    PLOTS_DIR = Path(args.output)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    # Exports openen geen tientallen browsertabbladen.
    go.Figure.show = lambda self, *args, **kwargs: None
    # 1. Mannen - WK Cadetten
    generate_conversion_sankey(
        df,
        selected_A=['World Cadet Championships'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2009, a_end_year=None, b_start_year=2009, b_end_year=2026, min_birth_year=None,
        european_only=False, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Men', b_target='top8', plot_type='conversion',
        export_html_path=PLOTS_DIR / 'men_cadet_WC_flowdiagram_conversion.html'
    )

    # 2. Mannen - EK Cadetten
    generate_conversion_sankey(
        df,
        selected_A=['European Judo Championships Cadets'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2005, a_end_year=None, b_start_year=2005, b_end_year=2026, min_birth_year=None,
        european_only=True, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Men', b_target='top8', plot_type='conversion',
        export_html_path=PLOTS_DIR / 'men_cadet_EC_flowdiagram_conversion.html'
    )

    # 3. Mannen - EYOF
    generate_conversion_sankey(
        df,
        selected_A=['EYOF'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2013, a_end_year=None, b_start_year=2013, b_end_year=2026, min_birth_year=None,
        european_only=True, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Men', b_target='top8', plot_type='conversion',
        export_html_path=PLOTS_DIR / 'men_EYOF_flowdiagram_conversion.html'
    )

    # 4. Mannen - WK Junioren
    generate_conversion_sankey(
        df,
        selected_A=['World Junior Championships'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2000, a_end_year=None, b_start_year=2000, b_end_year=2026, min_birth_year=None,
        european_only=False, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Men', b_target='top8', plot_type='conversion',
        export_html_path=PLOTS_DIR / 'men_junior_WC_flowdiagram_conversion.html'
    )

    # 5. Mannen - EK Junioren
    generate_conversion_sankey(
        df,
        selected_A=['European Judo Championships Juniors'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2004, a_end_year=None, b_start_year=2004, b_end_year=2026, min_birth_year=None,
        european_only=True, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Men', b_target='top8', plot_type='conversion',
        export_html_path=PLOTS_DIR / 'men_junior_EC_flowdiagram_conversion.html'
    )

    # 1. Vrouwen - WK Cadetten
    generate_conversion_sankey(
        df,
        selected_A=['World Cadet Championships'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2009, a_end_year=None, b_start_year=2009, b_end_year=2026, min_birth_year=None,
        european_only=False, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Women', b_target='top8', plot_type='conversion',
        export_html_path=PLOTS_DIR / 'women_cadet_WC_flowdiagram_conversion.html'
    )

    # 2. Vrouwen - EK Cadetten
    generate_conversion_sankey(
        df,
        selected_A=['European Judo Championships Cadets'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2005, a_end_year=None, b_start_year=2005, b_end_year=2026, min_birth_year=None,
        european_only=True, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Women', b_target='top8', plot_type='conversion',
        export_html_path=PLOTS_DIR / 'women_cadet_EC_flowdiagram_conversion.html'
    )

    # 3. Vrouwen - EYOF
    generate_conversion_sankey(
        df,
        selected_A=['EYOF'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2013, a_end_year=None, b_start_year=2013, b_end_year=2026, min_birth_year=None,
        european_only=True, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Women', b_target='top8', plot_type='conversion',
        export_html_path=PLOTS_DIR / 'women_EYOF_flowdiagram_conversion.html'
    )

    # 4. Vrouwen - WK Junioren
    generate_conversion_sankey(
        df,
        selected_A=['World Junior Championships'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2000, a_end_year=None, b_start_year=2000, b_end_year=2026, min_birth_year=None,
        european_only=False, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Women', b_target='top8', plot_type='conversion',
        export_html_path=PLOTS_DIR / 'women_junior_WC_flowdiagram_conversion.html'
    )

    # 5. Vrouwen - EK Junioren
    generate_conversion_sankey(
        df,
        selected_A=['European Judo Championships Juniors'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2004, a_end_year=None, b_start_year=2004, b_end_year=2026, min_birth_year=None,
        european_only=True, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Women', b_target='top8', plot_type='conversion',
        export_html_path=PLOTS_DIR / 'women_junior_EC_flowdiagram_conversion.html'
    )

    # 1. Mannen - Herkomst vanuit WK Cadetten (Start 2009, max 16 jaar -> Vanaf 1993)
    generate_conversion_sankey(
        df,
        selected_A=['World Cadet Championships'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2009, a_end_year=2026, b_start_year=2009, b_end_year=2026, min_birth_year=None,
        european_only=False, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Men', b_target='top8', plot_type='origination',
        export_html_path=PLOTS_DIR / 'men_cadet_WC_flowdiagram_origination.html'
    )

    # 2. Mannen - Herkomst vanuit EK Cadetten (Start 2005, max 16 jaar -> Vanaf 1989)
    generate_conversion_sankey(
        df,
        selected_A=['European Judo Championships Cadets'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2005, a_end_year=2026, b_start_year=2009, b_end_year=2026, min_birth_year=None,
        european_only=True, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Men', b_target='top8', plot_type='origination',
        export_html_path=PLOTS_DIR / 'men_cadet_EC_flowdiagram_origination.html'
    )

    # 3. Mannen - Herkomst vanuit EYOF (Start 2013, U18 grens max 17 jaar -> Vanaf 1996)
    generate_conversion_sankey(
        df,
        selected_A=['EYOF'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2013, a_end_year=2026, b_start_year=2009, b_end_year=2026, min_birth_year=None,
        european_only=True, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Men', b_target='top8', plot_type='origination',
        export_html_path=PLOTS_DIR / 'men_EYOF_flowdiagram_origination.html'
    )

    # 4. Mannen - Herkomst vanuit WK Junioren (Start 2000, max 19 jaar -> Vanaf 1981)
    generate_conversion_sankey(
        df,
        selected_A=['World Junior Championships'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2000, a_end_year=2026, b_start_year=2009, b_end_year=2026, min_birth_year=None,
        european_only=False, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Men', b_target='top8', plot_type='origination',
        export_html_path=PLOTS_DIR / 'men_junior_WC_flowdiagram_origination.html'
    )

    # 5. Mannen - Herkomst vanuit EK Junioren (Start 2004, max 19 jaar -> Vanaf 1985)
    generate_conversion_sankey(
        df,
        selected_A=['European Judo Championships Juniors'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2004, a_end_year=2026, b_start_year=2009, b_end_year=2026, min_birth_year=None,
        european_only=True, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Men', b_target='top8', plot_type='origination',
        export_html_path=PLOTS_DIR / 'men_junior_EC_flowdiagram_origination.html'
    )

    # 1. Vrouwen - Herkomst vanuit WK Cadetten (Start 2009, max 16 jaar -> Vanaf 1993)
    generate_conversion_sankey(
        df,
        selected_A=['World Cadet Championships'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2009, a_end_year=2026, b_start_year=2009, b_end_year=2026, min_birth_year=None,
        european_only=False, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Women', b_target='top8', plot_type='origination',
        export_html_path=PLOTS_DIR / 'women_cadet_WC_flowdiagram_origination.html'
    )

    # 2. Vrouwen - Herkomst vanuit EK Cadetten (Start 2005, max 16 jaar -> Vanaf 1989)
    generate_conversion_sankey(
        df,
        selected_A=['European Judo Championships Cadets'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2005, a_end_year=2026, b_start_year=2009, b_end_year=2026, min_birth_year=None,
        european_only=True, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Women', b_target='top8', plot_type='origination',
        export_html_path=PLOTS_DIR / 'women_cadet_EC_flowdiagram_origination.html'
    )

    # 3. Vrouwen - Herkomst vanuit EYOF (Start 2013, U18 grens max 17 jaar -> Vanaf 1996)
    generate_conversion_sankey(
        df,
        selected_A=['EYOF'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2013, a_end_year=2026, b_start_year=2009, b_end_year=2026, min_birth_year=None,
        european_only=True, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Women', b_target='top8', plot_type='origination',
        export_html_path=PLOTS_DIR / 'women_EYOF_flowdiagram_origination.html'
    )

    # 4. Vrouwen - Herkomst vanuit WK Junioren (Start 2000, max 19 jaar -> Vanaf 1981)
    generate_conversion_sankey(
        df,
        selected_A=['World Junior Championships'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2000, a_end_year=2026, b_start_year=2009, b_end_year=2026, min_birth_year=None,
        european_only=False, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Women', b_target='top8', plot_type='origination',
        export_html_path=PLOTS_DIR / 'women_junior_WC_flowdiagram_origination.html'
    )

    # 5. Vrouwen - Herkomst vanuit EK Junioren (Start 2004, max 19 jaar -> Vanaf 1985)
    generate_conversion_sankey(
        df,
        selected_A=['European Judo Championships Juniors'],
        selected_B=['World Senior Championships', 'Olympic Games'],
        a_start_year=2004, a_end_year=2026, b_start_year=2009, b_end_year=2026, min_birth_year=None,
        european_only=True, grouping='podium', dutch_only=False, print_conversion_table=False,
        gender='Women', b_target='top8', plot_type='origination',
        export_html_path=PLOTS_DIR / 'women_junior_EC_flowdiagram_origination.html'
    )

    chart, dataframe = plot_european_youth_conversion_bar_chart(df, start_year=2016, gender='Men', european_only=True)
    chart.write_html(PLOTS_DIR / 'men_broad_origination.html', include_plotlyjs = 'cdn')

    chart, dataframe = plot_european_youth_conversion_bar_chart(df, start_year=2016, gender='Women', european_only=True)
    chart.write_html(PLOTS_DIR / 'women_broad_origination.html', include_plotlyjs = 'cdn')

    chart, dataframe = plot_european_youth_conversion_bar_chart(df, start_year=2016, gender='Women', european_only=True, u18_events = ['European Judo Championships Cadets'], u21_events = ['European Judo Championships Juniors'])
    chart.write_html(PLOTS_DIR / 'women_EK_origination.html', include_plotlyjs = 'cdn')

    chart, dataframe = plot_european_youth_conversion_bar_chart(df, start_year=2016, gender='Men', european_only=True, u18_events = ['European Judo Championships Cadets'], u21_events = ['European Judo Championships Juniors'])
    chart.write_html(PLOTS_DIR / 'men_EK_origination.html', include_plotlyjs = 'cdn')

    chart, dataframe = plot_european_youth_conversion_bar_chart(df, start_year=2016, gender='Women', european_only=False, u18_events = ['World Cadet Championships'], u21_events = ['World Junior Championships'])
    chart.write_html(PLOTS_DIR / 'women_WK_origination.html', include_plotlyjs = 'cdn')

    chart, dataframe = plot_european_youth_conversion_bar_chart(df, start_year=2016, gender='Men', european_only=False, u18_events = ['World Cadet Championships'], u21_events = ['World Junior Championships'])
    chart.write_html(PLOTS_DIR / 'men_WK_origination.html', include_plotlyjs = 'cdn')

    chart, dataframe = plot_forward_conversion_bar_chart(
        df,
        cadet_events=['World Cadet Championships'],
        senior_events=['Olympic Games', 'World Senior Championships'],
        start_year=2009,
        end_year=2026,
        gender='Men',
        european_only=False
    )
    chart.write_html(PLOTS_DIR / "men_cadet_worlds_conversion.html", include_plotlyjs='cdn')

    chart, dataframe = plot_forward_conversion_bar_chart(
        df,
        cadet_events=['World Cadet Championships'],
        senior_events=['Olympic Games', 'World Senior Championships'],
        start_year=2009,
        end_year=2026,
        gender='Women',
        european_only=False
    )
    chart.write_html(PLOTS_DIR / "women_cadet_worlds_conversion.html", include_plotlyjs='cdn')

    chart, dataframe = plot_forward_conversion_bar_chart(
        df,
        cadet_events=['World Junior Championships'],
        senior_events=['Olympic Games', 'World Senior Championships'],
        start_year=2000,
        end_year=2026,
        gender='Men',
        european_only=False
    )
    chart.write_html(PLOTS_DIR / "men_junior_worlds_conversion.html", include_plotlyjs='cdn')

    chart, dataframe = plot_forward_conversion_bar_chart(
        df,
        cadet_events=['World Junior Championships'],
        senior_events=['Olympic Games', 'World Senior Championships'],
        start_year=2000,
        end_year=2026,
        gender='Women',
        european_only=True
    )
    chart.write_html(PLOTS_DIR / "women_junior_worlds_conversion.html", include_plotlyjs='cdn')

    chart, dataframe = plot_forward_conversion_bar_chart(
        df,
        cadet_events=['European Judo Championships Cadets'],
        senior_events=['Olympic Games', 'World Senior Championships'],
        start_year=2000,
        end_year=2026,
        gender='Women',
        european_only=True
    )
    chart.write_html(PLOTS_DIR / "women_cadet_EC_conversion.html", include_plotlyjs='cdn')

    chart, dataframe = plot_forward_conversion_bar_chart(
        df,
        cadet_events=['European Judo Championships Cadets'],
        senior_events=['Olympic Games', 'World Senior Championships'],
        start_year=2000,
        end_year=2026,
        gender='Men',
        european_only=True
    )
    chart.write_html(PLOTS_DIR / "men_cadet_EC_conversion.html", include_plotlyjs='cdn')

    chart, dataframe = plot_forward_conversion_bar_chart(
        df,
        cadet_events=['EYOF'],
        senior_events=['Olympic Games', 'World Senior Championships'],
        start_year=2000,
        end_year=2026,
        gender='Women',
        european_only=True
    )
    chart.write_html(PLOTS_DIR / "women_cadet_EYOF_conversion.html", include_plotlyjs='cdn')

    chart, dataframe = plot_forward_conversion_bar_chart(
        df,
        cadet_events=['EYOF'],
        senior_events=['Olympic Games', 'World Senior Championships'],
        start_year=2000,
        end_year=2026,
        gender='Men',
        european_only=True
    )
    chart.write_html(PLOTS_DIR / "men_cadet_EYOF_conversion.html", include_plotlyjs='cdn')

    chart, dataframe = plot_forward_conversion_bar_chart(
        df,
        cadet_events=['European Judo Championships Juniors'],
        senior_events=['Olympic Games', 'World Senior Championships'],
        start_year=2000,
        end_year=2026,
        gender='Women',
        european_only=True
    )
    chart.write_html(PLOTS_DIR / "women_junior_EC_conversion.html", include_plotlyjs='cdn')

    chart, dataframe = plot_forward_conversion_bar_chart(
        df,
        cadet_events=['European Judo Championships Juniors'],
        senior_events=['Olympic Games', 'World Senior Championships'],
        start_year=2000,
        end_year=2026,
        gender='Men',
        european_only=True
    )
    chart.write_html(PLOTS_DIR / "men_junior_EC_conversion.html", include_plotlyjs='cdn')

    # Generate the chart and export to the folder where your dashboard is
    fig, df_result = plot_cohort_to_medal_conversion(
        df= df,
        event_a_list=['European Judo Championships Cadets'],
        event_b_list=['World Senior Championships', 'Olympic Games'],
        gender='Women',
        start_year = 2000,
        end_year = 2026,
        export_html_path=PLOTS_DIR / 'women_cadet_EC_cohort_conversion.html'
    )

    fig, df_result = plot_cohort_to_medal_conversion(
        df= df,
        event_a_list=['European Judo Championships Juniors'],
        event_b_list=['World Senior Championships', 'Olympic Games'],
        gender='Women',
        start_year = 2000,
        end_year = 2026,
        export_html_path=PLOTS_DIR / 'women_junior_EC_cohort_conversion.html'
    )

    fig, df_result = plot_cohort_to_medal_conversion(
        df= df,
        event_a_list=['EYOF'],
        event_b_list=['World Senior Championships', 'Olympic Games'],
        gender='Women',
        start_year = 2000,
        end_year = 2026,
        export_html_path=PLOTS_DIR / 'women_EYOF_cohort_conversion.html'
    )

    fig, df_result = plot_cohort_to_medal_conversion(
        df= df,
        event_a_list=['World Cadet Championships'],
        event_b_list=['World Senior Championships', 'Olympic Games'],
        gender='Women',
        start_year = 2000,
        end_year = 2026,
        export_html_path=PLOTS_DIR / 'women_cadet_WC_cohort_conversion.html'
    )

    fig, df_result = plot_cohort_to_medal_conversion(
        df= df,
        event_a_list=['World Junior Championships'],
        event_b_list=['World Senior Championships', 'Olympic Games'],
        gender='Women',
        start_year = 2000,
        end_year = 2026,
        export_html_path=PLOTS_DIR / 'women_junior_WC_cohort_conversion.html'
    )

    # Generate the chart and export to the folder where your dashboard is
    fig, df_result = plot_cohort_to_medal_conversion(
        df= df,
        event_a_list=['European Judo Championships Cadets'],
        event_b_list=['World Senior Championships', 'Olympic Games'],
        gender='Men',
        start_year = 2000,
        end_year = 2026,
        export_html_path=PLOTS_DIR / 'men_cadet_EC_cohort_conversion.html'
    )

    fig, df_result = plot_cohort_to_medal_conversion(
        df= df,
        event_a_list=['European Judo Championships Juniors'],
        event_b_list=['World Senior Championships', 'Olympic Games'],
        gender='Men',
        start_year = 2000,
        end_year = 2026,
        export_html_path=PLOTS_DIR / 'men_junior_EC_cohort_conversion.html'
    )

    fig, df_result = plot_cohort_to_medal_conversion(
        df= df,
        event_a_list=['EYOF'],
        event_b_list=['World Senior Championships', 'Olympic Games'],
        gender='Men',
        start_year = 2000,
        end_year = 2026,
        export_html_path=PLOTS_DIR / 'men_EYOF_cohort_conversion.html'
    )

    fig, df_result = plot_cohort_to_medal_conversion(
        df= df,
        event_a_list=['World Cadet Championships'],
        event_b_list=['World Senior Championships', 'Olympic Games'],
        gender='Men',
        start_year = 2000,
        end_year = 2026,
        export_html_path=PLOTS_DIR / 'men_cadet_WC_cohort_conversion.html'
    )

    fig, df_result = plot_cohort_to_medal_conversion(
        df= df,
        event_a_list=['World Junior Championships'],
        event_b_list=['World Senior Championships', 'Olympic Games'],
        gender='Men',
        start_year = 2000,
        end_year = 2026,
        export_html_path=PLOTS_DIR / 'men_junior_WC_cohort_conversion.html'
    )

    # Conversie vanaf een EK U23-medaille naar prestaties op WK/OS.
    for gender, prefix in [('Men', 'men'), ('Women', 'women')]:
        chart, dataframe = plot_forward_conversion_bar_chart(
            df,
            cadet_events=['European Judo Championships U23'],
            senior_events=['Olympic Games', 'World Senior Championships'],
            start_year=2003, end_year=2026,
            gender=gender, european_only=True
        )
        chart.write_html(PLOTS_DIR / f'{prefix}_U23_EC_conversion.html', include_plotlyjs='cdn')


    # Conversie van EK U23-deelnemers en topklasseringen naar een WK/OS-medaille.
    for gender, prefix in [('Men', 'men'), ('Women', 'women')]:
        fig, df_result = plot_cohort_to_medal_conversion(
            df,
            event_a_list=['European Judo Championships U23'],
            event_b_list=['World Senior Championships', 'Olympic Games'],
            start_year=2003, end_year=2026,
            gender=gender, european_only=True,
            export_html_path=PLOTS_DIR / f'{prefix}_U23_EC_cohort_conversion.html'
        )


    # Herkomst van Europese WK/OS-deelnemers vanuit het EK U23.
    for gender, prefix in [('Men', 'men'), ('Women', 'women')]:
        generate_conversion_sankey(
            df,
            selected_A=['European Judo Championships U23'],
            selected_B=['World Senior Championships', 'Olympic Games'],
            a_start_year=2004, a_end_year=2026,
            b_start_year=2009, b_end_year=2026, min_birth_year=None,
            european_only=True, grouping='podium', dutch_only=False,
            print_conversion_table=False, gender=gender, b_target='top8',
            plot_type='origination',
            export_html_path=PLOTS_DIR / f'{prefix}_U23_EC_flowdiagram_origination.html'
        )


    # Conversie van Europese EK U23-deelnemers naar WK/OS.
    for gender, prefix in [('Men', 'men'), ('Women', 'women')]:
        generate_conversion_sankey(
            df,
            selected_A=['European Judo Championships U23'],
            selected_B=['World Senior Championships', 'Olympic Games'],
            a_start_year=2004, a_end_year=None,
            b_start_year=2004, b_end_year=2026, min_birth_year=None,
            european_only=True, grouping='podium', dutch_only=False,
            print_conversion_table=False, gender=gender, b_target='top8',
            plot_type='conversion',
            export_html_path=PLOTS_DIR / f'{prefix}_U23_EC_flowdiagram_conversion.html'
        )

if __name__ == '__main__':
    main()

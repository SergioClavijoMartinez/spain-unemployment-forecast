import pandas as pd
import pytest

from long_test import diebold_mariano
from models import fit, forecast, load, naive, variables


def test_same_november_forecast_as_the_notebook():
    value, low, high = forecast(load('2026-10-01'), ramp=True)
    assert value * 1000 == pytest.approx(2432616, abs=5)
    assert low < value < high


def test_the_forecast_does_not_use_the_future():
    # the same forecast, with and without the later months in the file
    df = load()
    assert forecast(df[:'2025-06-01'])[0] == forecast(load('2025-06-01'))[0]


def test_the_model_has_finished():
    df = load('2026-10-01')
    x = variables(df)
    assert fit(x['log_affil'], (1, 1, 0)).mle_retvals['converged']


def test_naive_repeats_the_change_of_last_year():
    df = load('2026-10-01')
    y = df['unemployed']
    assert naive(df) == pytest.approx(2422.633 * y['2025-11-01'] / y['2025-10-01'])


def test_diebold_mariano():
    small, big = pd.Series([1, -2, 1, 2, -1, 1.5] * 5), pd.Series([5, -6, 4, 7, -5, 6.5] * 5)
    assert diebold_mariano(small, big) < 0.001
    assert diebold_mariano(small, small.sample(frac=1, random_state=1).reset_index(drop=True)) > 0.05


def test_live_forecasts_have_the_date_before_the_figure():
    table = pd.read_csv('live/forecasts.csv')
    published = pd.read_csv('data/new_months.csv').set_index(pd.read_csv('data/new_months.csv')['date'].str[:7])['published']
    for _, r in table.iterrows():
        if r['month'] in published.index:
            assert r['made_on'] < published[r['month']]
    assert not table.duplicated(['month', 'model']).any()

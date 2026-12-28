import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm

from long_test import diebold_mariano
from models import fit, forecast, load, naive, variables


def test_same_november_forecast_as_the_notebook():
    value, low, high = forecast(load('2026-10-01'), ramp=True)
    # the optimiser stops in a slightly different place depending on the processor,
    # in the ones I tried it moves less than 3,000 people
    assert value * 1000 == pytest.approx(2432616, abs=4000)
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
    rng = np.random.default_rng(1)
    small, big = pd.Series(rng.normal(0, 1, 100)), pd.Series(rng.normal(0, 5, 100))
    assert diebold_mariano(small, big) < 0.001
    assert diebold_mariano(small, pd.Series(rng.normal(0, 1, 100))) > 0.05


def test_diebold_mariano_is_the_same_as_statsmodels():
    p = pd.read_csv('results/long_test_months.csv')
    a, b = p['actual'] - p['SARIMAX'], p['actual'] - p['Naive']
    other = sm.OLS((a.abs() - b.abs()).to_numpy(), np.ones(len(a))).fit(
        cov_type='HAC', cov_kwds={'maxlags': 4, 'use_correction': True}, use_t=True)
    assert diebold_mariano(a, b) == pytest.approx(other.pvalues[0])


def test_live_forecasts_have_the_date_before_the_figure():
    table = pd.read_csv('live/forecasts.csv')
    published = pd.read_csv('data/new_months.csv').set_index(pd.read_csv('data/new_months.csv')['date'].str[:7])['published']
    for _, r in table.iterrows():
        if r['month'] in published.index:
            assert r['made_on'] < published[r['month']]
    assert not table.duplicated(['month', 'model']).any()

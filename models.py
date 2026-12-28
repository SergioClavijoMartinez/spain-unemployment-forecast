# the models of the notebook as functions, to use them outside of it
import warnings

import numpy as np
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX

SEASONAL = (0, 1, 1, 12)
RAMP_START = pd.Timestamp('2026-05-01')


def load(until=None):
    # the series of the notebook plus the months published later
    old = pd.read_csv('data/spain_unemployment.csv', parse_dates=['date'])
    new = pd.read_csv('data/new_months.csv', parse_dates=['date']).drop(columns='published').assign(covid=0)
    df = pd.concat([old, new]).set_index('date')[:until].asfreq('MS')
    if df.isna().any().any():
        raise ValueError('there is a month without data')
    df['unemployed'] = df['unemployed'] / 1000
    df['affiliates'] = df['affiliates'] / 1000
    return df


def fit(series, order, exog=None):
    # if the first optimiser does not finish, another one continues from there
    model = SARIMAX(series, exog=exog, order=order, seasonal_order=SEASONAL)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        result = model.fit(disp=False, maxiter=300)
        if not result.mle_retvals['converged']:
            result = model.fit(result.params, disp=False, maxiter=2000, method='nm')
    if not result.mle_retvals['converged']:
        warnings.warn('the model has not finished, do not trust it', stacklevel=2)
    return result


def variables(df, ramp=False):
    x = pd.DataFrame({'log_affil': np.log(df['affiliates']), 'covid': df['covid'].astype(float)})
    # a column with only zeros can not be estimated
    if x['covid'].sum() == 0:
        x = x.drop(columns='covid')
    if ramp:
        x['ramp'] = ramp_value(df.index)
    return x


def ramp_value(index):
    months = (index.year - RAMP_START.year) * 12 + index.month - RAMP_START.month + 1
    return np.clip(months, 0, None).astype(float)


def next_month(df):
    return df.index[-1] + pd.DateOffset(months=1)


def naive(df):
    # the change of the same month one year before
    y, month = df['unemployed'], next_month(df)
    return y.iloc[-1] * y[month - pd.DateOffset(months=12)] / y[month - pd.DateOffset(months=13)]


def forecast(df, ramp=False):
    """Forecast of the month after the last one, and its 95% interval"""
    month = next_month(df)
    x = variables(df, ramp)
    affiliates = fit(x['log_affil'], (1, 1, 0)).forecast(1).iloc[0]
    future = [affiliates] + [0] * ('covid' in x) + ([ramp_value(pd.DatetimeIndex([month]))[0]] if ramp else [])
    f = fit(np.log(df['unemployed']), (3, 1, 0), x).get_forecast(1, exog=[future])
    low, high = np.exp(f.conf_int().iloc[0])
    return np.exp(f.predicted_mean.iloc[0]), low, high

# Is the SARIMAX really better than a simple rule, or was it luck?
# 24 months are not many, so here the test starts in 2013
#
# The models are estimated again every January, only with the years before
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from models import fit, load, variables

df = load()
y, z = df['unemployed'], np.log(df['unemployed'])


def one_year(year):
    end = f'{year - 1}-12-01'
    x = variables(df[:end])
    everything = variables(df)[x.columns]
    m_affil = fit(x['log_affil'], (1, 1, 0))
    m_sarimax = fit(z[:end], (3, 1, 0), x)
    m_sarima = fit(z[:end], (1, 1, 0))
    rows = []
    for month in y[str(year)].index:
        before = month - pd.DateOffset(months=1)
        future = everything.loc[[month]].copy()
        # the affiliates of the month are not known yet
        future['log_affil'] = m_affil.apply(everything['log_affil'][:before]).forecast(1).iloc[0]
        rows.append({'month': month, 'actual': y[month],
                     'SARIMAX': np.exp(m_sarimax.apply(z[:before], exog=everything[:before]).forecast(1, exog=future).iloc[0]),
                     'SARIMA': np.exp(m_sarima.apply(z[:before]).forecast(1).iloc[0]),
                     'Naive': y[before] * y[month - pd.DateOffset(months=12)] / y[month - pd.DateOffset(months=13)]})
    return rows


def diebold_mariano(error_a, error_b, lags=4):
    """If the p-value is small, it is hard to explain the difference only with luck"""
    d = (error_a.abs() - error_b.abs()).to_numpy()
    n = len(d)
    c = d - d.mean()
    # the good months of a model come together, so they are not separate tests
    # the variance also counts how each month looks like the 4 before (Newey-West)
    var = (c @ c) / n
    for k in range(1, lags + 1):
        var += 2 * (1 - k / (lags + 1)) * (c[k:] @ c[:-k]) / n
    t = d.mean() / np.sqrt(var / n) * np.sqrt((n - 1) / n)
    return 2 * stats.t.sf(abs(t), n - 1)


if __name__ == '__main__':
    preds = pd.DataFrame([r for year in range(2013, y.index[-1].year + 1) for r in one_year(year)]).set_index('month')
    error = preds[['SARIMAX', 'SARIMA', 'Naive']].rsub(preds['actual'], axis=0)

    # nobody could forecast the pandemic, and the naive rule copies its jumps until the end of 2022
    normal = (error.index < '2020-03-01') | (error.index >= '2023-01-01')
    # in 2013 unemployment stopped going up and started going down
    quiet = normal & (error.index >= '2014-01-01')
    periods = {'Last 25 months': error['2024-11-01':], 'Since 2013, without the pandemic': error[normal],
               'The same, also without 2013': error[quiet],
               'Since 2013, everything': error}
    rows = []
    for name, e in periods.items():
        rows.append({'period': name, 'months': len(e), **e.abs().mean().round(1),
                     'p_value_sarimax_vs_naive': round(diebold_mariano(e['SARIMAX'], e['Naive']), 3),
                     'p_value_sarimax_vs_sarima': round(diebold_mariano(e['SARIMAX'], e['SARIMA']), 3),
                     'months_won_pct': round(100 * (e['SARIMAX'].abs() < e['Naive'].abs()).mean())})
    table = pd.DataFrame(rows)
    os.makedirs('results', exist_ok=True)
    table.to_csv('results/long_test.csv', index=False)
    preds.round(3).to_csv('results/long_test_months.csv')
    print(table.to_string(index=False))

    by_year = error[normal].abs().groupby(error[normal].index.year).mean()
    fig, ax = plt.subplots(figsize=(10, 4))
    place = np.arange(len(by_year))
    ax.bar(place - 0.2, by_year['SARIMAX'], 0.38, color='tab:red', label='SARIMAX')
    ax.bar(place + 0.2, by_year['Naive'], 0.38, color='lightgrey', label='Naive (repeat the change of last year)')
    ax.set_xticks(place, by_year.index)
    ax.set_ylabel('Average error (thousands of people)')
    ax.set_title('Error by year, without the pandemic (March 2020 to December 2022)', loc='left')
    ax.spines[['top', 'right']].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig('figures/long_test.png', dpi=130)

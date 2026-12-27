# small functions used in the notebook
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.stats.diagnostic import acorr_ljungbox


def show_series(series, lags=36, title=''):
    # the series on top, ACF and PACF below
    fig = plt.figure(figsize=(11, 6))
    ax1 = plt.subplot2grid((2, 2), (0, 0), colspan=2)
    ax1.plot(series)
    ax1.set_title(title)
    ax2 = plt.subplot2grid((2, 2), (1, 0))
    plot_acf(series, lags=lags, ax=ax2, zero=False, auto_ylims=True)
    ax3 = plt.subplot2grid((2, 2), (1, 1))
    plot_pacf(series, lags=lags, ax=ax3, zero=False, auto_ylims=True)
    plt.tight_layout()
    plt.show()


def show_residuals(resid, lags=24, title='Residuals'):
    p = acorr_ljungbox(resid, lags=[lags])['lb_pvalue'].iloc[0]
    print('Ljung-Box (' + str(lags) + ' lags) p-value:', round(p, 3))
    show_series(resid, lags=lags, title=title)


def errors(actual, pred):
    # in thousands of people, except MAPE which is in %
    actual, pred = np.array(actual).ravel(), np.array(pred).ravel()
    e = actual - pred
    return pd.Series({'RMSE': np.sqrt(np.mean(e**2)),
                      'MAE': np.mean(np.abs(e)),
                      'MAPE (%)': np.mean(np.abs(e / actual)) * 100}).round(2)

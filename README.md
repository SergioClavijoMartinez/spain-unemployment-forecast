# Forecasting unemployment in Spain

How many people will be unemployed next month? This project compares four models on 25 years of monthly data and forecasts the figure for **November 2026**, before it was published.

| | Unemployed people |
|---|---|
| October 2026 (last known figure) | 2,422,633 |
| **Forecast for November** | **2,432,616** (95% CI: 2,390,113 – 2,475,874) |
| **Figure published on 2 December** | **2,418,399** |
| Error | 14,217 people (0.59%) |

Repeating the October figure would have been closer: 4,234 people. One month proves nothing, for good or for bad, so below there is a longer test and [a forecast for December written before the figure is known](live/).

![November forecast](figures/november_forecast.png)

## Which model works best

Error when predicting one month ahead, over the last 24 months:

| Model | Average error (people) | MAPE |
|---|---|---|
| **SARIMAX** (unemployment + affiliates + COVID) | **9,430** | **0.39%** |
| Naive (repeat last year's change) | 10,440 | 0.43% |
| Neural network (NARX) | 11,140 | 0.46% |
| SARIMA | 13,330 | 0.55% |
| Holt-Winters | 18,750 | 0.78% |

## Is it really better, or was it luck?

In the last 25 months the SARIMAX beats the simple rule by very little, and it could be luck. So I repeated the test since 2013, estimating the models again every year, and used the Diebold-Mariano test to compare them (a small p-value means that it is not luck):

| Average error (people) | Months | SARIMAX | Naive | p-value |
|---|---|---|---|---|
| Last 25 months | 25 | 9,300 | 10,600 | 0.31 |
| Since 2013, without the pandemic | 133 | 16,100 | 19,000 | 0.03 |
| The same, also without 2013 | 121 | 15,300 | 15,900 | 0.60 |

![Error by year](figures/long_test.png)

**In quiet years a simple rule is just as good.** Almost all the advantage comes from 2013, when unemployment stopped going up and started going down. The rule copies the year before, so it takes a whole year to notice a change, and the model notices it sooner. That is what the model is for.

## The interesting part

- **The trap of the affiliates.** 1% more workers registered with Social Security goes with 2.4% less unemployment. But that figure is published on the same day as unemployment, so it has to be predicted first: using it directly would be cheating.
- **More complex is not better.** The neural network does not beat the linear model.
- **The last correction went wrong, and it is shown here.** From May 2026 the model fell short because of the extraordinary regularisation of immigrants. A variable was added to fix it and it worked for the previous five months, but in November it made things worse: without it the error would have been 2,583 people instead of 14,217. Five months of testing were too few.

## Structure

```
├── unemployment_forecast.ipynb     full notebook, already executed
├── long_test.py                    the same comparison since 2013
├── live_forecast.py                forecast of the next month, before it is published
├── live/                           the live forecasts and their errors
├── models.py, helpers.py           models, plots and metrics
├── data/                           monthly series since January 2001
├── tests/
└── figures/, results/
```

## How to run it

```bash
pip install -r requirements.txt
jupyter notebook unemployment_forecast.ipynb
```

It takes less than a minute. `long_test.py` needs a bit more.

## Data and author

Registered unemployment (SEPE) and average number of affiliates (Spanish Social Security). The [real November figure](https://www.lamoncloa.gob.es/serviciosdeprensa/notasprensa/trabajo14/paginas/2026/021226-datos-paro-registrado-noviembre.aspx) is the one published by the Spanish government.

**Author:** Sergio Clavijo Martínez. It comes from an assignment for the Master's in Big Data at ICAI, tidied up for this repository. The figure presented in class was 2,432,632.

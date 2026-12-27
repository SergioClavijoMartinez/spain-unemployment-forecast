# Forecasting unemployment in Spain

How many people will be unemployed next month? This project compares four models on 25 years of monthly data and forecasts the figure for **November 2026**, before it was published.

| | Unemployed people |
|---|---|
| October 2026 (last known figure) | 2,422,633 |
| **Forecast for November** | **2,432,616** (95% CI: 2,390,113 – 2,475,874) |
| **Figure published on 2 December** | **2,418,399** |
| Error | 0.59% |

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

## The interesting part

- **Affiliates are the key.** 1% more workers registered with Social Security goes with 2.4% less unemployment. But that figure is published on the same day as unemployment, so it has to be predicted first: using it directly would be cheating.
- **More complex is not better.** The neural network does not beat the linear model.
- **The last correction went wrong, and it is shown here.** From May 2026 the model fell short because of the extraordinary regularisation of immigrants. A variable was added to fix it and it worked for the previous five months, but in November it made things worse: without it the error would have been 1,259 people instead of 14,217. Five months of testing were too few.

## Structure

```
├── unemployment_forecast.ipynb     full notebook, already executed
├── helpers.py                      plots and metrics
├── data/spain_unemployment.csv     monthly series, January 2001 – October 2026
└── figures/
```

## How to run it

```bash
pip install -r requirements.txt
jupyter notebook unemployment_forecast.ipynb
```

It takes less than a minute.

## Data and author

Registered unemployment (SEPE) and average number of affiliates (Spanish Social Security). The [real November figure](https://www.lamoncloa.gob.es/serviciosdeprensa/notasprensa/trabajo14/paginas/2026/021226-datos-paro-registrado-noviembre.aspx) is the one published by the Spanish government.

**Author:** Sergio Clavijo Martínez. It comes from an assignment for the Master's in Big Data at ICAI, tidied up for this repository. The figure presented in class was 2,432,632.

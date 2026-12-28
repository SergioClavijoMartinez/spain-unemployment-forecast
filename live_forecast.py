# Forecast of the next month, written down BEFORE the official figure is published
# The date is the one of the commit, so anybody can check it
#
# Every month:
#   1. add the new official figures to data/new_months.csv
#   2. run this file, it checks the old forecast and makes the next one
import os
from datetime import date

import pandas as pd

from models import forecast, load, naive, next_month

FILE = 'live/forecasts.csv'
# the main model is chosen from the start: the one that won the test, without corrections
# the others are only there to compare
MAIN = 'SARIMAX'

df = load()
month = next_month(df)
table = pd.read_csv(FILE, dtype={'month': str}) if os.path.exists(FILE) else pd.DataFrame()

# ---------- the new forecast ----------
if len(table) and (table['month'] == f'{month:%Y-%m}').any():
    print(f'{month:%B %Y} is already written, a forecast is never changed')
else:
    rows = {'SARIMAX': forecast(df), 'SARIMAX with ramp': forecast(df, ramp=True),
            'Naive': (naive(df), None, None), 'Repeat last month': (df['unemployed'].iloc[-1], None, None)}
    new = pd.DataFrame([{'month': f'{month:%Y-%m}', 'made_on': date.today().isoformat(), 'model': k,
                         'forecast': round(v[0] * 1000), 'low_95': v[1] and round(v[1] * 1000),
                         'high_95': v[2] and round(v[2] * 1000)} for k, v in rows.items()])
    table = pd.concat([table, new], ignore_index=True)

# ---------- the old ones, when the figure is known ----------
actual = (df['unemployed'] * 1000).round()
actual.index = actual.index.strftime('%Y-%m')
table['actual'] = table['month'].map(actual).astype('Int64')
table['error'] = (table['forecast'] - table['actual']).astype('Int64')
for c in ['low_95', 'high_95']:
    table[c] = table[c].astype('Int64')
os.makedirs('live', exist_ok=True)
table.to_csv(FILE, index=False)

# ---------- a page to read it easily ----------
def number(x):
    return '' if pd.isna(x) else f'{x:,.0f}'

lines = ['# Live forecasts', '', 'Written before the official figure is published. A forecast is never changed later, '
         'and the date can be checked in the history of [forecasts.csv](forecasts.csv).', '',
         '| Month | Made on | Model | Forecast | 95% interval | Actual | Error |', '|---|---|---|---|---|---|---|']
for _, r in table.sort_values('month', ascending=False, kind='stable').iterrows():
    name = f'**{r["model"]}**' if r['model'] == MAIN else r['model']
    interval = f'{number(r["low_95"])} – {number(r["high_95"])}' if pd.notna(r['low_95']) else ''
    actual_text = number(r['actual']) or 'not published yet'
    lines.append(f'| {r["month"]} | {r["made_on"]} | {name} | {number(r["forecast"])} | {interval} | {actual_text} | {number(r["error"])} |')
done = table.dropna(subset=['error'])
if len(done):
    lines += ['', '## Average error so far', '', done.assign(error=done['error'].abs()).groupby('model')['error'].mean().round().to_string()]
with open('live/README.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')
print(table[table['month'] == f'{month:%Y-%m}'].to_string(index=False))

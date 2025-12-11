import pandas as pd
from pathlib import Path
p = Path(__file__).resolve().parents[1] / 'data' / 'decennial' / 'DECENNIALPL2020.P1-Data.csv'
df = pd.read_csv(p, dtype=str)
print('Rows:', len(df))
print('Columns sample:', df.columns[:10].tolist())
print('\nFirst 10 GEO_ID reprs:')
for i, v in enumerate(df['GEO_ID'].head(10)):
    print(i, repr(v), type(v), 'US' in str(v))
print('\nUnique sample values (first 20):')
print(df['GEO_ID'].head(20).tolist())

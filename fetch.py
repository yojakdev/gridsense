"""Refresh the frozen extract only on explicit invocation."""
from pathlib import Path
import subprocess
import pandas as pd

base = 'https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/'
parts = []
for year in (2023, 2024, 2025):
    for half in ('Jan_Jun', 'Jul_Dec'):
        file = Path(f'{year}_{half}')
        if not file.exists():
            subprocess.run(['curl','-fLsS','--retry','3',base+f'EIA930_BALANCE_{file}.csv','-o',str(file)],check=True)
        df = pd.read_csv(file, usecols=range(7), encoding='latin1', thousands=',')
        parts.append(df[df['Balancing Authority']=='AZPS'])
df = pd.concat(parts,ignore_index=True)
day = pd.to_datetime(df['Data Date'],format='%m/%d/%Y')
hour = df['Hour Number']
for field,offset in [('Local',0),('UTC',7)]:
    stamp = pd.to_datetime(df[field+' Time at End of Hour'],format='%m/%d/%Y %I:%M:%S %p')
    assert stamp.equals(day + pd.to_timedelta(hour+offset,unit='h'))
out = pd.DataFrame(dict(day=day,he=hour,mw=df['Demand (MW)'],published=df['Demand Forecast (MW)']))
print(out.describe(),out.isna().sum())
out.sort_values(['day','he']).to_csv('azps.csv',index=False)

from pathlib import Path
import json
import numpy as np
import pandas as pd
field=pd.read_csv('field-measurements.csv')
voltage=pd.read_csv('voltage-measurements.csv')
result={'status':'diagnostic; no uncertainty coverage inferred', 'field_eligible':int((field.status=='eligible').sum()), 'voltage_eligible':int((voltage.status=='eligible').sum())}
matched=field.merge(voltage,on=['ra','dec'],suffixes=('_field','_voltage'))
pairs=[]
for _,r in matched.iterrows():
 if r.status_field=='eligible' and r.status_voltage=='eligible':
  pairs.append({'ra':r.ra,'dec':r.dec,'east_voltage_minus_field_arcsec':r.east_voltage-r.east_field,'north_voltage_minus_field_arcsec':r.north_voltage-r.north_field})
result['eligible_pairs']=pairs
for tag in ['field','voltage']:
 a=pd.read_csv(tag+'-measurements.csv'); b=pd.read_csv(tag+'-dirty-measurements.csv')
 m=a.merge(b,on=['ra','dec'],suffixes=('_restored','_dirty'))
 result[tag+'_restoration_sensitivity']=[{'ra':r.ra,'dec':r.dec,'east_dirty_minus_restored_arcsec':r.east_dirty-r.east_restored,'north_dirty_minus_restored_arcsec':r.north_dirty-r.north_restored,'restored_status':r.status_restored,'dirty_status':r.status_dirty} for _,r in m.iterrows() if pd.notna(r.get('east_dirty')) and pd.notna(r.get('east_restored'))]
Path('transfer-validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

from pathlib import Path
import json,pandas as pd,numpy as np
f=pd.read_csv('bridge-field-measurements.csv');v=pd.read_csv('bridge-voltage-measurements.csv');d1=pd.read_csv('bridge-field-dirty-measurements.csv');d2=pd.read_csv('bridge-voltage-dirty-measurements.csv')
p=f.merge(v,on=['ra','dec'],suffixes=('_field','_voltage'));out=[]
for _,r in p.iterrows():
 row={'ra':r.ra,'dec':r.dec,'both_pass_background_cut':r.status_field=='eligible' and r.status_voltage=='eligible','voltage_minus_field_arcsec':[r.east_voltage-r.east_field,r.north_voltage-r.north_field]}
 for label,dirty in [('field',d1),('voltage',d2)]:
  q=dirty[(dirty.ra==r.ra)&(dirty.dec==r.dec)].iloc[0]
  row[label+'_dirty_minus_restored_arcsec']=[q.east-r['east_'+label],q.north-r['north_'+label]]
 out.append(row)
a=np.array([r['voltage_minus_field_arcsec'] for r in out if r['both_pass_background_cut']])
result={'status':'Additional exploratory controls; not a local Freya uncertainty fit or calibrated transfer bound','rows':out,'paired_count':len(a),'unweighted_mean_difference_arcsec':a.mean(axis=0).tolist(),'range_difference_arcsec':[a.min(axis=0).tolist(),a.max(axis=0).tolist()]}
Path('bridge-comparison.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

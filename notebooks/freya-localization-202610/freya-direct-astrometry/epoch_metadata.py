from pathlib import Path
import json,numpy as np
from casatools import table
from astropy.time import Time
paths={'full':'../qualification-20261030/voltage-full-rebuilt.ms','burst':'burst-private.ms'};out={}
for tag,p in paths.items():
 tb=table();tb.open(p);t=tb.getcol('TIME');interval=tb.getcol('INTERVAL');exp=tb.getcol('EXPOSURE');tb.close();times=np.unique(t);out[tag]={'times_mjd_seconds':times.tolist(),'time_utc':Time(times/86400,format='mjd').isot.tolist(),'interval_unique_seconds':np.unique(interval).tolist(),'exposure_unique_seconds':np.unique(exp).tolist()}
 tb.open(p+'/FIELD');out[tag]['phase_dir']=tb.getcol('PHASE_DIR').tolist();tb.close()
f=np.array(out['full']['times_mjd_seconds']);b=np.mean(out['burst']['times_mjd_seconds']);early=f[:7].mean();late=f[7:].mean();out['early_mean_seconds']=float(early);out['late_mean_seconds']=float(late);out['burst_minus_early_seconds']=float(b-early);out['fraction_of_late_minus_early']=float((b-early)/(late-early));cut=(f[6]+f[7])/2;out['early_timerange']='<'+Time(cut/86400,format='mjd').strftime('%Y/%m/%d/%H:%M:%S.%f')
assert np.allclose(out['full']['phase_dir'],out['burst']['phase_dir'],rtol=0,atol=1e-12)
Path('epoch-metadata.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

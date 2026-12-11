from pathlib import Path
import json,numpy as np
from casatools import table
out={}
for name,path in [('full','../qualification-20261030/voltage-full-rebuilt.ms'),('burst','burst-private.ms')]:
 tb=table();tb.open(path);times=tb.getcol('TIME');weights=[];mode='WEIGHT_SPECTRUM' if 'WEIGHT_SPECTRUM' in tb.colnames() else 'WEIGHT'
 for start in range(0,tb.nrows(),1000):
  count=min(1000,tb.nrows()-start);flag=tb.getcol('FLAG',startrow=start,nrow=count);rowflag=tb.getcol('FLAG_ROW',startrow=start,nrow=count)
  if mode=='WEIGHT_SPECTRUM':weight=tb.getcol(mode,startrow=start,nrow=count)
  else:weight=tb.getcol(mode,startrow=start,nrow=count)[:,None,:]
  w=np.sum(weight*(~flag),axis=(0,1));w[rowflag]=0;weights.extend(w.tolist())
 tb.close();weights=np.array(weights);unique=np.unique(times);sums=np.array([weights[times==t].sum() for t in unique]);out[name]={'time_seconds':unique.tolist(),'unflagged_weight_sum':sums.tolist(),'weight_column':mode,'weighted_mean_seconds':float(np.average(times,weights=weights))}
 if name=='full':out[name]['early_weighted_mean_seconds']=float(np.average(unique[:7],weights=sums[:7]));out[name]['early_unweighted_mean_seconds']=float(unique[:7].mean());out[name]['early_weighted_minus_unweighted_seconds']=out[name]['early_weighted_mean_seconds']-out[name]['early_unweighted_mean_seconds']
out['note']='Uses stored visibility weights and flags, not Briggs image weights. Over 0.9 seconds the uv-density change is small; this checks gross time-weight imbalance.'
Path('epoch-weights.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

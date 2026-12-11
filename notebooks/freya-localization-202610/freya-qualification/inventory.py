import inspect,json
from pathlib import Path
from astropy.io import fits
from casatools import table
D=Path('/media/ubuntu/data/localization_processing/230325aaag')
for name in ['images/fimg-image.fits','images/frb-image.fits','icrs_image/J0606+7116-dirty.fits']:
 h=fits.getheader(D/name)
 print(name,{k:h.get(k) for k in ['NAXIS1','NAXIS2','CRVAL1','CRVAL2','CDELT1','BMAJ','BMIN','BPA','DATE-OBS']})
 print('HISTORY',str(h.get('HISTORY',''))[:4000])
for name in ['field.ms','230325aaag_full.ms','frb_bp.ms','2023-03-25_J0501+7128.ms']:
 print('MS',name)
 for sub in ['FIELD','HISTORY','OBSERVATION']:
  path=D/name/sub
  if not path.exists():continue
  t=table();t.open(str(path),nomodify=True)
  print(sub,t.nrows(),t.colnames())
  for col in ['NAME','PHASE_DIR','TIME_RANGE','APPLICATION','MESSAGE','APP_PARAMS']:
   if col in t.colnames():
    try:print(col,str(t.getcol(col))[:12000])
    except Exception as e: print(type(e).__name__)
  t.close()
try:
 from dsacalib.preprocess import read_nvss_catalog
 print('NVSS FUNCTION',inspect.getsource(read_nvss_catalog))
 df=read_nvss_catalog(); print(df.shape,df.columns);df.to_pickle('nvss.pkl')
except Exception as e:print('NVSS ERROR',repr(e))

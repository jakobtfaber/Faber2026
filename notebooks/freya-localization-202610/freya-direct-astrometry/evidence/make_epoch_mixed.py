from pathlib import Path
import json,shutil
from astropy.coordinates import SkyCoord
import astropy.units as u
prefix='epoch-';rows=json.loads(Path(prefix+'source-fits.json').read_text());matches=json.loads(Path('rfc-crossmatch.json').read_text());audit=[]
assert len(rows)==6
for i,r in enumerate(rows):
 m=next(m for m in matches if m['sample']=='bridge_sample.csv' and m['index']==i)
 r['catalog']='NVSS';r['catalog_original']={'ra':r['ra'],'dec':r['dec'],'error_arcsec':r['catalog_error_arcsec']}
 if m['separation_arcsec']<3:
  q=m['closest_rfc'];ref=SkyCoord(q['ra']*u.deg,q['dec']*u.deg);pos=SkyCoord(*r['position_deg'],unit=u.deg);e,n=ref.spherical_offsets_to(pos);r.update(ra=q['ra'],dec=q['dec'],offset_arcsec=[e.arcsec,n.arcsec],catalog_error_arcsec=[q['east_error_arcsec'],q['north_error_arcsec']],catalog='RFC',catalog_name=q['name'],catalog_correlation=q['correlation'])
 audit.append({'source_index':i,'catalog':r['catalog'],'matching_separation_arcsec':m['separation_arcsec'],'offset_arcsec':r['offset_arcsec']})
Path('epochmix-source-fits.json').write_text(json.dumps(rows,indent=2));Path('epochmix-catalog-audit.json').write_text(json.dumps(audit,indent=2))
for name in ['injection-recoveries.json','burst-source-fits.json','burst-injections.json']:shutil.copyfile(prefix+name,'epochmix-'+name)
print(json.dumps(audit,indent=2))

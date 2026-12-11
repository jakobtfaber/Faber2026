from pathlib import Path
import json,hashlib
n=json.loads(Path('freya_direct_localization.ipynb').read_text());cells=[c for c in n['cells'] if c['cell_type']=='code'];assert all(c['execution_count'] is not None for c in cells);assert not any(o['output_type']=='error' for c in cells for o in c.get('outputs',[]))
r=json.loads(Path('publication-result.json').read_text());assert r['recommended_95_credible_ellipse']['posterior_mass_after_rounding']>=.95
refs=json.loads(Path('epochmix-source-fits.json').read_text());burst=json.loads(Path('epochmix-burst-source-fits.json').read_text());assert len(refs)==6;assert all(v['success'] and not v['boundary'] for v in refs+burst)
f=json.loads(Path('fresh-validation.json').read_text());assert sum(v['n'] for v in f)==1400;assert sum(v['failure_count'] for v in f)==0
manifest=json.loads(Path('provenance.json').read_text());assert manifest['original_revised_notebook_preserved_sha256']=='5ab3bc81bbb4c3aa0f23b8fe73e00c93b99d7f5830c68fea7b7136ec475d99e9'
for name in ['manuscript-localization.tex','REPORT.md','final-review.txt','review-disposition.md','reproduce.md']:assert Path(name).stat().st_size>0
out={'status':'delivery checks passed; model-conditioned scientific result','executed_code_cells':len(cells),'notebook_errors':0,'reference_fits_successful_and_interior':len(refs),'burst_fit_successful_and_interior':True,'fresh_recovery_count':1400,'fresh_recovery_failures':0,'rounded_ellipse_mass':r['recommended_95_credible_ellipse']['posterior_mass_after_rounding'],'notebook_sha256':hashlib.sha256(Path('freya_direct_localization.ipynb').read_bytes()).hexdigest(),'not_in_manuscript':True}
Path('verification.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

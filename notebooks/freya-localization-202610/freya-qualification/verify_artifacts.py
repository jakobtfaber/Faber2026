from pathlib import Path
import hashlib,json
import pandas as pd,numpy as np
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
n=json.loads(Path('freya_localization_qualification.ipynb').read_text());cells=[c for c in n['cells'] if c['cell_type']=='code'];errors=[o for c in cells for o in c.get('outputs',[]) if o['output_type']=='error']
assert cells and all(c['execution_count'] is not None for c in cells) and not errors
s=json.loads(Path('qualification-summary.json').read_text())
for row in s['sample_counts']:
 x=pd.read_csv(row['image']+'-measurements.csv');assert int((x.status=='eligible').sum())==row['eligible'];assert row['input_fits']==x.image.iloc[0]
b=json.loads(Path('bridge-comparison.json').read_text());a=np.array([r['voltage_minus_field_arcsec'] for r in b['rows'] if r['both_pass_background_cut']]);assert len(a)==b['paired_count']==3;assert np.allclose(a.mean(axis=0),b['unweighted_mean_difference_arcsec'])
prior='../revision-20261030/freya_localization_revised.ipynb';assert sha(prior)=='5ab3bc81bbb4c3aa0f23b8fe73e00c93b99d7f5830c68fea7b7136ec475d99e9'
assert all(r['classification']=='window edge' for r in json.loads(Path('peak-rejection-classification.json').read_text()))
assert max(r['maximum_position_change_arcsec'] for r in json.loads(Path('peak-reference-check.json').read_text())['results'])<.001
out={'status':'artifact and arithmetic checks passed; scientific qualification not achieved','executed_code_cells':len(cells),'notebook_errors':len(errors),'prior_revision_unchanged':True,'three_paired_controls_arithmetic_checked':True,'files':{p:sha(p) for p in ['freya_localization_qualification.ipynb','REPORT.md','qualification-summary.json','provenance.json','final-review.txt']}}
Path('verification.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))

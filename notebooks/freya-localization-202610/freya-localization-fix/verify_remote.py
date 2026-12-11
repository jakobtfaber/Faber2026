import json,hashlib,pathlib
p=pathlib.Path('/media/ubuntu/ssd/jfaber/freya_localization/revision-20261030')
n=json.loads((p/'freya_localization_revised.ipynb').read_text())
c=[c for c in n['cells'] if c['cell_type']=='code']
assert all(c['execution_count'] is not None for c in c)
assert not any(o.get('output_type')=='error' for c in c for o in c.get('outputs',[]))
for m in json.loads((p/'inputs.json').read_text()):
 q=pathlib.Path(m['path'])
 if q.name in ['localization.py','test_localization.py','build_revised_nb.py']:
  assert hashlib.sha256(q.read_bytes()).hexdigest()==m['sha256']
assert (p/'original_remote.ipynb').read_bytes()==(p/'../freya_localization_uncertainty.ipynb').read_bytes()
assert (p/'original_build_nb.py').read_bytes()==(p/'../build_nb.py').read_bytes()
receipt={'code_cells':len(c),'error_outputs':0,'implementation_hashes_match':True,'original_remote_files_unchanged':True,'status':'execution verified; scientific coverage unvalidated'}
(p/'verification.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps(receipt))

from pathlib import Path
import nbformat as nbf
n=nbf.v4.new_notebook()
def md(s):n.cells.append(nbf.v4.new_markdown_cell(s))
def code(s):n.cells.append(nbf.v4.new_code_cell(s))
md("# Freya / 230325aaag: localization qualification attempt\n\nExecuted evidence-review notebook. Heavy imaging is recorded in the companion scripts and logs; executing this notebook reads retained results and does not repeat imaging. All offsets are sky east/north in arcseconds. This is exploratory follow-up, not a preregistered analysis.")
code("from pathlib import Path\nimport json, pandas as pd\nfrom IPython.display import display, Markdown, SVG\ndisplay(Markdown(Path('REPORT.md').read_text()))")
md("## Frozen local reference sample and measurements\nCatalog criteria and role assignments were fixed before measuring these image offsets. PSF restoration amendment preceded offset inspection. Background-derived positional scales are approximate, not verified thermal errors.")
code("for tag in ['field','voltage','burstwide']:\n    print(tag)\n    t=pd.read_csv(tag+'-measurements.csv')\n    display(t.reindex(columns=['ra','dec','role','status','snr','east','north','east_error','north_error']))")
code("display(SVG(filename='field-sources.svg'))\ndisplay(SVG(filename='voltage-sources.svg'))")
md("## Local constant-offset diagnostics and transfer\nFitted variance and source-error scales do not establish predictive coverage. Validation residuals share uncertainty in the fitted mean; they are not independent significance tests.")
code("for name in ['local-validation.json','variance-sensitivity.json','transfer-validation.json','bridge-comparison.json','peak-reference-check.json']:\n    print(name)\n    print(json.dumps(json.loads(Path(name).read_text()),indent=2))")
code("display(SVG(filename='bridge-field-sources.svg'))\ndisplay(SVG(filename='bridge-voltage-sources.svg'))")
md("## Reference-source and imaging sensitivity\nThe original compact-source recipe is not rescued by substituting background noise for thermal noise. Failed or invalid diagnostic branches remain labeled in the companion directory.")
code("print(json.dumps(json.loads(Path('rfc-audit.json').read_text()),indent=2))\nprint(json.dumps(json.loads(Path('wide-beam-check.json').read_text()),indent=2))")
md("## Reproduction and review\nSee protocol.md, protocol-amendment.md, method-review-disposition.md, evidence-notes.md, REPRODUCE.md, and provenance.json. Source measurement sets were read/copied; operations used private copies. No manuscript content was changed and no raw-data trust sign-off is implied.")
code("p=json.loads(Path('provenance.json').read_text())\nprint({k:p[k] for k in ['python','packages','wsclean','scope']})\nprint('Manifest entries:',len(p['files']))\nassert json.loads(Path('image-processing-complete.json').read_text())['status']=='completed'\nassert Path('qualification-summary.json').exists()")
n.metadata['kernelspec']={'display_name':'Python 3','language':'python','name':'python3'}
nbf.write(n,'freya_localization_qualification.ipynb')

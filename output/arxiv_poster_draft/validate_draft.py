"""Validate paper dependencies and numerical tables; package portable sources.

Run with the bundled PDF Python (requires pypdf). Visual QA remains separate.
"""
from pathlib import Path
import csv
import json
import re
import zipfile
from pypdf import PdfReader

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PDF=HERE.parent/'pdf/arxiv_poster_draft'
source=(HERE/'manuscript.tex').read_text(encoding='utf-8')
bib=(HERE/'references.bib').read_text(encoding='utf-8')
keys=re.findall(r'@\w+\{([^,]+),',bib)
cites=set(k for group in re.findall(r'\\cite\{([^}]+)\}',source) for k in group.split(','))
assert len(keys)==len(set(keys))
assert cites<=set(keys), cites-set(keys)
labels=re.findall(r'\\label\{([^}]+)\}',source)
refs=re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',source)
assert len(labels)==len(set(labels))
assert set(refs)<=set(labels)
figs=re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}',source)
assert len(figs)==5 and all((HERE/'figures'/f).is_file() for f in figs)
assert not re.search(r'TODO|FIXME|INSERT HERE|turn\d+(?:search|view)',source)
for path in HERE.glob('*.md'):
    assert not re.search(r'\\[\(\)\[\]]',path.read_text(encoding='utf-8')), path

def read(path):
    with path.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))

tables=re.findall(r'\\begin\{tabular\}.*?\\end\{tabular\}',source,flags=re.S)
assert len(tables)==2
numbers=[]
for table in tables:
    rows=[]
    for line in table.splitlines():
        if re.match(r'\s*(?:4|6|8|10|12)\s*&',line):
            rows.append([float(x.strip()) for x in line.strip().removesuffix('\\\\').split('&')])
    numbers.append(rows)
assert len(numbers[0])==len(numbers[1])==5
poster=read(ROOT/'generic_two_memory_balanced_unbounded_temperature/results/poster_summary.csv')
audit=read(HERE/'evidence/constant_control_summary.csv')
for vals in numbers[0]:
    n=int(vals[0])
    rows={r['protocol']:r for r in poster if int(r['n_qubits'])==n and r['input_family']=='independent_q' and float(r['noise_value'])==.2}
    selected=rows['optimized']; baseline=rows['baseline']
    f=float(selected['final_target_fidelity']);b=float(baseline['final_target_fidelity'])
    expected=[n,float(selected['initial_target_fidelity']),b,f,f-b,float(selected['final_competing_fidelity'])]
    assert max(abs(a-b) for a,b in zip(vals,expected))<=.50001e-6
for vals in numbers[1]:
    n=int(vals[0]);rows={r['protocol']:r for r in audit if int(r['n_qubits'])==n}
    a=rows['optimized'];b=rows['constant_audit']
    expected=[n,float(a['final_fidelity_q020']),float(b['final_fidelity_q020']),float(a['continuous_fidelity_objective']),float(b['continuous_fidelity_objective'])]
    assert max(abs(a-b) for a,b in zip(vals,expected))<=.50001e-6

log=(PDF/'manuscript.log').read_text(encoding='utf-8',errors='replace')
assert 'Overfull' not in log
assert not re.search(r'(Citation|Reference).*undefined',log)
assert 'Fatal error' not in log
pages={}
for name in ('manuscript','publication_assessment'):
    reader=PdfReader(PDF/(name+'.pdf'))
    texts=[p.extract_text() or '' for p in reader.pages]
    assert all(len(t)>100 for t in texts)
    assert not any('\ufffd' in t or '??' in t for t in texts)
    pages[name]=len(texts)

with zipfile.ZipFile(HERE/'arxiv_source_draft.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name in ('manuscript.tex','references.bib'):
        z.write(HERE/name,name)
    z.write(PDF/'manuscript.bbl','manuscript.bbl')
    for name in figs:z.write(HERE/'figures'/name,'figures/'+name)
with zipfile.ZipFile(HERE/'arxiv_source_draft.zip') as z:
    assert z.testzip() is None
    assert set(z.namelist())=={'manuscript.tex','references.bib','manuscript.bbl',*('figures/'+n for n in figs)}

result=dict(citations=len(cites),labels=len(labels),figures=len(figs),
    numerical_tables_checked=2,pdf_pages=pages,missing_references=0,
    overfull_boxes=0,source_archive_members=8,
    note='Visual page inspection was performed separately; scientific audit is in audit.json.')
(HERE/'evidence/draft_validation.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))

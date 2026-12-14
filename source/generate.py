from pathlib import Path
import json
from collections import Counter
base=Path.home()
ultron=base/'Library/Application Support/xyz.chatboxapp.app/skills/ULTRON-Superpowers-Lite-v0.1'
mit=(ultron/'LICENSE').read_text()
cats=[]
counts=Counter()
def add(name,description,body,category):
    dest=Path('BuiltIn')/name
    dest.mkdir(parents=True,exist_ok=True)
    counts[category]+=1
    adapted=name.startswith('ultron-')
    if adapted:
        credit = """  author: "Jesse Vincent (Superpowers) · adapted by DEV KERNEL"
  original_author: "Jesse Vincent"
  adapted_by: "DEV KERNEL"
  source: "https://github.com/obra/superpowers"\n"""
    elif name.startswith('devkernel-'):
        credit = '  author: "DEV KERNEL"'
    else:
        credit = '  author: "DEV KERNEL (AI-assisted catalog)"'
    credit=credit.rstrip()
    (dest/'LICENSE').write_text(mit if adapted else mit.replace('2025 Jesse Vincent','2026 DEV KERNEL'))
    (dest/'SKILL.md').write_text(f"""---
name: {name}
description: {json.dumps(description)}
license: MIT
compatibility: Text instructions for SKILL.md readers or manual use. Project checks require authorized local tools.
metadata:
  version: "0.1.1"
{credit}
  category: "{category}"
  dependencies: "No required packages. Supply task materials and any relevant evidence."
---

{body.strip()}
""")
for line in Path('catalog.txt').read_text().splitlines():
    if line.startswith('#'):
        cats.append(line[1:])
        continue
    name,desc,first,second,out=line.split('|')
    add(name,desc,f"""# {name.replace('-',' ').title()}

{desc}

1. {first}
2. {second}

## Deliverable

{out}

Use supplied evidence and identify missing inputs. Label illustrative examples separately from observed results.""",cats[-1])
for folder in (ultron,base/'Downloads/DEV-KERNEL-Skills-v1.0'):
    for path in folder.glob('*/SKILL.md'):
        _,meta,body=path.read_text().split('---',2)
        fields=dict(line.split(': ',1) for line in meta.strip().splitlines())
        name=fields['name']
        idx=3 if name=='devkernel-security' else 1 if name in ('devkernel-tool-use','devkernel-memory') else 0
        add(name,fields['description'],body,cats[idx])
print(counts)
assert [counts[c] for c in cats]==[20,12,10,8,10,8,8,8,8,8]

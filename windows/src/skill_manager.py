"""DEV KERNEL Skill Manager 0.2.1."""
import os, hashlib, shutil, threading, queue, re, stat
from pathlib import Path
from collections import defaultdict

HOME = Path.home()
AGENTS = {'Codex': HOME/'.codex/skills', 'Claude Code': HOME/'.claude/skills', 'OpenCode': HOME/'.config/opencode/skills', 'Antigravity': HOME/'.gemini/config/skills', 'Chatbox': HOME/'Library/Application Support/xyz.chatboxapp.app/skills', 'Shared agents': HOME/'.agents/skills', 'Android Studio': HOME/'.android-studio/skills'}
SKIP = {'node_modules','.git','.venv','venv','__pycache__','.Trash','Caches','cache','site-packages','.pub-cache','.dart_tool','CloudStorage','Mobile Documents'}

import sys, json, uuid, ctypes
from dataclasses import dataclass

AGENTS.pop('Android Studio')
AGENTS.update({'Hermes':HOME/'.hermes/skills','Antigravity IDE':HOME/'.gemini/antigravity/skills'})
DIRECT={'Claude Code':'claude','OpenCode':'opencode','Codex':'codex'}
VAULT=HOME/'Library/Application Support/DEV KERNEL Skill Manager'
SKIP.update({'.ssh','.aws','.gnupg','.kube','.npm','.docker','.cache','vendor','target','dist','build','Pods','.tox','.gradle','.env','Volumes','Network','net'})
OMIT={x.lower() for x in SKIP}


WINDOWS=sys.platform=='win32'
if WINDOWS:
    roaming=Path(os.environ.get('APPDATA', HOME/'AppData/Roaming'))
    local=Path(os.environ.get('LOCALAPPDATA', HOME/'AppData/Local'))
    VAULT=local/'DEV KERNEL Skill Manager'
    AGENTS['Chatbox']=roaming/'xyz.chatboxapp.app/skills'
    AGENTS['Chatbox Windows']=roaming/'Chatbox/skills'

def reserved(name):
    return bool(re.fullmatch(r'(?i)(con|prn|aux|nul|conin\$|conout\$|com[1-9]|lpt[1-9])',name.split('.')[0].rstrip())) or ':' in name or name.endswith((' ','.'))

def linked(p):
    if not WINDOWS:return p.is_symlink()
    try:return bool(p.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    except FileNotFoundError:return False

def check_local(p):
    if WINDOWS:
        if not re.fullmatch('[a-zA-Z]:',p.drive) or ctypes.windll.kernel32.GetDriveTypeW(ctypes.c_wchar_p(p.anchor))!=3:
            raise ValueError('Use a local fixed drive.')
        if any(reserved(v) for v in p.parts[1:]):raise ValueError('Reserved Windows path')

def safe(p):
    check_local(p)
    if sys.platform=='darwin' and p.is_relative_to('/var/folders') and Path('/var').resolve()==Path('/private/var'):
        p=Path('/private')/p.relative_to('/')
    if not p.is_absolute() or '..' in p.parts or (not p.is_relative_to(BUILTIN) and OMIT.intersection(x.lower() for x in p.parts)):
        raise ValueError(f'Excluded path: {p}')
    for part in [*reversed(p.parents),p]:
        if linked(part): raise ValueError(f'Linked path: {part}')
    if not p.is_dir(): raise ValueError(f'Invalid directory: {p}')
    if sys.platform=='darwin':
        buf=ctypes.create_string_buffer(4096)
        if ctypes.CDLL(None).statfs(os.fsencode(p),buf) or not (int.from_bytes(buf.raw[64:68],'little') & 0x1000):
            raise ValueError(f'Local disks only: {p}')
    return p

def read(p,limit=2000000):
    check_local(p)
    if linked(p):raise ValueError(f'Linked file: {p}')
    st=p.lstat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink!=1 or st.st_size>limit:
        raise ValueError(f'Unsafe or oversized file: {p}')
    with os.fdopen(os.open(p,os.O_RDONLY|getattr(os,'O_NOFOLLOW',0)|getattr(os,'O_NONBLOCK',0)|getattr(os,'O_BINARY',0)),'rb') as f:
        data=f.read(limit+1)
        if len(data)>limit: raise ValueError('File grew')
        return data

def scan(roots):
    groups=defaultdict(list)
    seen=set()
    for root in roots:
        try: safe(Path(root))
        except (ValueError,OSError): continue
        for folder,dirs,files in os.walk(root,followlinks=False):
            base=Path(folder)
            dirs[:]=[d for d in dirs if (not d.startswith('.') or d=='.system') and d.lower() not in OMIT and not linked(base/d) and not os.path.ismount(base/d) and base/d!=VAULT]
            if 'SKILL.md' not in files: continue
            p=base/'SKILL.md'
            if p in seen: continue
            try:
                data=read(p)
                groups[hashlib.sha256(data).hexdigest()].append(p)
                seen.add(p)
            except (ValueError,OSError): continue
    return dict(groups)

def fail(e): raise e

SCRIPTS=set(".sh .bash .zsh .command .fish .ps1 .bat .cmd .py .rb .pl .lua .js .mjs .cjs .ts .tsx .jsx .php .r .swift .scpt .applescript .tcl .awk".split())
SOURCE=set(".go .rs .c .cpp .cc .h .hpp .java .kt .cs .sql .html .css .svg .xml .ipynb .vue .dart .scala .m .mm".split())
RESOURCES=set(".txt .md .mdx .rst .adoc .json .jsonl .yaml .yml .toml .ini .csv .tsv .png .jpg .jpeg .webp .gif .woff .woff2".split())
BUILD_FILES={'makefile','dockerfile','justfile','rakefile','package.json','requirements.txt','pyproject.toml'}

def risk(path,executable=False,data=b''):
    p=Path(path)
    ext=p.suffix.lower()
    if executable:return 'Executable file'
    if data.startswith(b'#!') or ext in SCRIPTS:return 'Script or runnable example'
    if ext in SOURCE or p.name.lower() in BUILD_FILES:return 'Source or build file'
    if ext in {'.yaml','.yml','.json','.toml','.ini','.xml'}:return 'Configuration or data'
    if ext not in RESOURCES and p.name.lower() not in {'license','notice','copying','copyright','readme'}:
        return 'Other supporting file'
    return ''

def bundle(folder,out=None,risks=None):
    safe(folder)
    h=hashlib.sha256()
    total=count=0
    for base,dirs,files in os.walk(folder,onerror=fail):
        dirs.sort()
        for name in dirs+sorted(files):
            p=Path(base)/name
            rel=p.relative_to(folder)
            check_local(p)
            if name=='.DS_Store': continue
            if (len(rel.parts)==1 and not (name in files and
                    (p.suffix.lower() in SCRIPTS|SOURCE|RESOURCES or name.lower() in BUILD_FILES))
                    and name.lower() not in {
                'skill.md','scripts','references','reference','assets','templates','tests','data','agents',
                'notice','notice.txt','notice.md','copying','license','license.txt','license.md','readme.md','port_notes.md','_meta.json','skill-card.md',
                'examples','resources','docs','tools','requirements.txt','package.json','lib','config','prompts',
                'src','samples','snippets','fixtures','images','bin','helpers','support','schemas','workflows'
            }):
                raise ValueError(f'{rel}: unsupported top-level file type or resource folder. Review the original package.')
            if name.lower() in OMIT or name.startswith('.') or linked(p) or os.path.ismount(p) or re.search(r'(?i)credential|password|secret|^tokens?\.|^auth\.json$|\.(pem|key|p12|pfx|kdbx)$|^id_(rsa|ed25519)',name):
                raise ValueError(f'Protected or linked entry: {rel}')
            if name=='SKILL.md' and len(rel.parts)>1: raise ValueError(f'{rel}: nested skills must be imported separately')
            count+=1
            if count>3000: raise ValueError('Too many files')
            h.update(os.fsencode(rel.as_posix())+b'\0')
            if name in dirs:
                h.update(b'D')
                if out: (out/rel).mkdir()
            else:
                data=read(p,32_000_000)
                if risks is not None:
                    reason=risk(rel,bool(p.stat().st_mode & 0o111),data)
                    if reason:risks[rel.as_posix()]=reason
                total+=len(data)
                if total>128_000_000: raise ValueError('Package too large')
                h.update(b'F'+hashlib.sha256(data).digest())
                if out:
                    with (out/rel).open('xb') as f: f.write(data)
                    if p.stat().st_mode & 0o111: (out/rel).chmod(0o700)
    if not (folder/'SKILL.md').is_file(): raise ValueError('Missing SKILL.md')
    return h.hexdigest()

def installed(agent):
    cli=DIRECT.get(agent,agent.lower())
    if WINDOWS:
        paths=[roaming/'npm',HOME/'.local/bin',local/'Programs'/agent,HOME/'.opencode/bin',HOME/'scoop/shims']
        return any((d/(cli+ext)).is_file() for d in paths for ext in ('.cmd','.exe','.bat') if d.drive and len(d.drive)==2)
    return any((Path(d)/cli).is_file() for d in ['/usr/local/bin','/opt/homebrew/bin',HOME/'.local/bin',HOME/'.npm-global/bin']) or (Path('/Applications')/(agent+'.app')).is_dir()

def target(agent):
    if agent not in DIRECT or not installed(agent): raise ValueError('Manual export only')
    return safe(AGENTS['Shared agents' if agent=='Codex' else agent])

def metadata(data):
    text=data.decode('utf8',errors='replace')
    parts=re.split(r'(?m)^---[ \t]*\r?$',text,maxsplit=2)
    fields={}
    if len(parts)==3 and not parts[0].strip():
        for m in re.finditer(r'(?m)^[ ]{0,2}(name|description|category|author|license|compatibility|dependencies|version):[ \t]*([^\n]*)',parts[1]):
            value=m[2].strip()
            if value.startswith(('>', '|')):
                lines=[]
                for line in parts[1][m.end():].splitlines()[1:]:
                    if not line.startswith((' ','\t')):break
                    lines.append(line.strip())
                value=' '.join(lines)
            fields[m[1]]=' '.join(value.strip(chr(34)+chr(39)).split())
    return fields

@dataclass
class Item:
    path:Path
    sha:str
    digest:str
    name:str
    desc:str
    category:str
    agent:str
    issue:str=''
    risks:dict|None=None

BUILTIN=Path(__file__).resolve().parent/'BuiltIn'
CATEGORIES=['Software Engineering','AI & Automation','Design & Creativity','Cybersecurity',
            'Business & Entrepreneurship','Data & Analytics','Writing & Content',
            'Education & Research','System Administration','Productivity','Uncategorized']
ICONS=['⚙','✧','◈','⚿','▦','▥','✎','▤','▣','✓','◇']
KEYWORDS=['code|debugging|engineering|testing|github|developer|software|api|programming',
          'agent|agents|automation|llm|prompt|ai|memory','design|creative|ui|ux|image|branding|video',
          'security|cybersecurity|privacy|permissions','business|market|sales|pricing|startup',
          'data|analytics|sql|spreadsheet|chart','writing|copywriting|content|article|editorial',
          'research|education|study|learning','devops|administration|terminal|docker|backup|system',
          'productivity|calendar|notes|meeting|reminders|tasks|email']
PRESETS={
    'Full-Stack Developer':'devkernel-engineering api-contract schema-migration error-design ultron-test-driven-development accessibility-walkthrough devkernel-security',
    'AI Engineer':'devkernel-tool-use devkernel-memory prompt-evaluation retrieval-audit structured-output human-approval answer-grounding',
    'UI/UX Designer':'interface-hierarchy accessibility-walkthrough design-tokens onboarding-flow empty-states responsive-layout usability-study',
    'Security Engineer':'devkernel-security access-review log-redaction incident-timeline trust-boundaries supply-chain-review privacy-intake',
    'Entrepreneur':'customer-interview market-sizing pricing-experiment unit-economics launch-checklist competitor-matrix proposal-builder',
    'Content Creator':'editorial-brief fact-check plain-language short-video-script storyboard newsletter-editor voice-guide',
    'Student & Researcher':'study-plan literature-matrix socratic-tutor flashcard-builder research-question citation-audit',
    'System Administrator':'backup-drill capacity-plan service-runbook config-drift maintenance-window alert-tuning disk-inventory access-review',
    'DEV KERNEL Pro':'devkernel-engineering devkernel-debugging devkernel-architecture devkernel-security devkernel-testing devkernel-memory devkernel-tool-use ultron-code-review ultron-engineering-planning ultron-systematic-debugging ultron-test-driven-development ultron-verification'
}

def classify(label,name,desc):
    for cat in CATEGORIES:
        if label.casefold()==cat.casefold():return cat
    for value in (name,label,desc):
        words=set(re.findall('[a-z]+',value.lower()))
        for index in (3,2,1,5,8,0,4,6,7,9):
            if words.intersection(KEYWORDS[index].split('|')):return CATEGORIES[index]
    return CATEGORIES[-1]

def origin(i):
    if i.agent=='Built-in':return 'Built-in'
    return 'Imported' if (i.agent.startswith('Custom ') or i.agent=='GitHub') else 'Discovered'

def identity(i):
    return 'builtin:'+i.name if origin(i)=='Built-in' else str(i.path)

def settings():
    try:
        data=json.loads(read(safe(VAULT)/'preferences.json'))
        if isinstance(data,dict) and all(isinstance(data.get(k),dict) for k in ['categories','presets']):
            return data
    except (OSError,ValueError):pass
    return {'categories':{},'presets':{}}

def ensure_vault():
    safe(HOME)
    check_local(VAULT)
    if not VAULT.parent.exists():
        for part in reversed(VAULT.parents):
            if part.is_relative_to(HOME) and part!=HOME:
                part.mkdir(mode=0o700,exist_ok=True)
                safe(part)
    safe(VAULT.parent)
    VAULT.mkdir(mode=0o700,exist_ok=True)
    return safe(VAULT)

def save_settings(data):
    tmp=ensure_vault()/(uuid.uuid4().hex+'.tmp')
    with tmp.open('x') as f:json.dump(data,f)
    tmp.replace(VAULT/'preferences.json')

def preset_keys(title,prefs):
    custom=prefs['presets'].get(title)
    if isinstance(custom,list) and all(isinstance(k,str) for k in custom):return set(custom)
    return {'builtin:'+name for name in PRESETS[title].split()}

def library(roots):
    items=[]
    for sha,paths in scan(roots.values()).items():
        for p in paths:
            agent=next(a for a,r in roots.items() if p.is_relative_to(r))
            rel=p.relative_to(roots[agent])
            try: fields=metadata(read(p))
            except (OSError,ValueError): continue
            risks={}
            try: digest,issue=bundle(p.parent,risks=risks),''
            except (OSError,ValueError) as e: digest,issue='',str(e)
            name=fields.get('name') or p.parent.name
            category=classify(fields.get('category') or (rel.parts[-3] if len(rel.parts)>2 else ''),name,fields.get('description',''))
            items.append(Item(p,sha,digest,name,fields.get('description',''),category,agent,issue,risks))
    return sorted(items,key=lambda i:i.name.lower())

def slug(name):
    if reserved(name) or len(name)>64 or not re.fullmatch('[a-z0-9]+(-[a-z0-9]+)*',name) or name=='synced' or name.startswith('anthropic-skills'):
        raise ValueError(f'Invalid or reserved skill name: {name}')
    return name

def plan(items,agent):
    root=target(agent)
    changes={}
    names=set()
    for i in items:
        name=slug(i.name)
        safe(i.path.parent)
        if not i.digest or not i.desc or len(i.desc)>1024 or metadata(read(i.path)).get('name')!=name:
            raise ValueError(f'{name}: requires safe package and valid name/description')
        dest=root/name
        if linked(dest) or dest in i.path.parents or i.path.parent in dest.parents:
            raise ValueError(f'Linked or overlapping destination: {dest}')
        old=bundle(dest) if dest.exists() else ''
        if name in names: raise ValueError(f'Choose one version of {name} before applying.')
        names.add(name)
        if old==i.digest: continue
        changes[name]=(i,old)
    return changes

def move(src,dst):
    if sys.platform=='darwin':
        libc=ctypes.CDLL(None,use_errno=True)
        if libc.renamex_np(os.fsencode(src),os.fsencode(dst),4):
            raise OSError(ctypes.get_errno(),f'Cannot move {src} to {dst}')
    else:
        if os.path.lexists(dst): raise FileExistsError(dst)
        src.rename(dst)

def apply_one(agent,i,old):
    root=target(agent)
    checked=plan([i],agent)
    if i.name not in checked or checked[i.name][1]!=old: raise ValueError('Target changed')
    tx=ensure_vault()/uuid.uuid4().hex
    tx.mkdir(mode=0o700)
    stage=tx/'stage'; stage.mkdir()
    dest=root/i.name
    if bundle(i.path.parent,stage)!=i.digest or bundle(stage)!=i.digest:
        raise ValueError('Source changed; rescan')
    (tx/'record.json').write_text(json.dumps([agent,i.name,i.digest,old]))
    if target(agent)!=root: raise ValueError('Destination changed')
    if old: move(dest,tx/'before')
    try:
        if old and bundle(tx/'before')!=old: raise ValueError('Target changed')
        move(stage,dest)
    except Exception:
        if old: move(tx/'before',dest)
        raise
    return tx

def record(tx):
    if tx.parent!=VAULT: raise ValueError('Invalid backup')
    agent,name,digest,old=json.loads(read(safe(tx)/'record.json'))
    return target(agent)/slug(name),digest,old

def rollback(tx):
    dest,digest,old=record(tx)
    if bundle(dest)!=digest or (old and bundle(tx/'before')!=old): raise ValueError('Changed since installation; rollback blocked')
    move(dest,tx/'undone')
    try:
        if old: move(tx/'before',dest)
    except Exception:
        move(tx/'undone',dest)
        raise

def export(groups,keys,destination):
    dest=safe(Path(destination).parent)/Path(destination).name
    if any(groups[k][0].parent in dest.parents for k in keys): raise ValueError('Export outside source folders')
    dest.mkdir(mode=0o700)
    for key in keys:
        p=groups[key][0]
        if hashlib.sha256(read(p)).hexdigest()!=key: raise ValueError('Source changed')
        name=re.sub(r'[^a-zA-Z0-9_-]','-',p.parent.name)[:80] or 'skill'
        out=dest/(name+'-'+key[:12]);out.mkdir()
        if bundle(p.parent,out)!=bundle(out): raise ValueError('Export verification failed')
    return dest

def labels(items):
    from collections import Counter
    counts=Counter(i.digest for i in items if i.digest)
    versions=defaultdict(set)
    for i in items:
        versions[i.name.casefold()].add(i.digest or i.sha)
    return {i.path:' · '.join(filter(None,[
        'Preview only' if i.issue else '',
        f'Exact ×{counts[i.digest]}' if counts[i.digest]>1 else '',
        'Conflict' if len(versions[i.name.casefold()])>1 else ''])) or 'Unique' for i in items}

def export_items(items,parent):
    if any(part.suffix.lower()=='.app' for part in [parent,*parent.parents]) or any(parent.is_relative_to(p) for p in [*AGENTS.values(),BUILTIN,VAULT]):
        raise ValueError('Choose a folder outside managed skill locations.')
    dest=safe(parent)/('DEV-KERNEL-export-'+uuid.uuid4().hex[:10])
    for i in items:
        if not i.digest or i.path.parent in dest.parents: raise ValueError('Unsafe package or export location')
    dest.mkdir(mode=0o700)
    for n,i in enumerate(items):
        name=re.sub('[^a-zA-Z0-9_-]','-',i.name)[:80] or 'skill'
        if reserved(name):raise ValueError('Invalid Windows export name')
        out=dest/name
        if out.exists(): out=dest/(name+'-'+str(n))
        out.mkdir()
        if bundle(i.path.parent,out)!=i.digest or bundle(out)!=i.digest: raise ValueError(f'Source changed. Incomplete export: {dest}')
    return dest


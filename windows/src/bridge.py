import sys,json,re
from pathlib import Path
import skill_manager as c
import github as gh

def scan(req):
    roots={'Built-in':c.BUILTIN,'GitHub':c.VAULT/'Imports',**c.AGENTS}
    for n,p in enumerate(req.get('custom',[])):
        try:roots['Custom '+str(n+1)]=c.safe(Path(p))
        except (ValueError,OSError):continue
    return c.library(roots)

def package_risks(i,source):
    risks=dict(i.risks or {})
    for path,reason in (source.get('risks') or {}).items():
        if reason=='Executable file':risks[path]='Executable in Git · imported as data'
    return risks

def info(items):
    flags=c.labels(items)
    prefs=c.settings()
    rows=[]
    managed=set()
    if c.VAULT.is_dir():
        for tx in c.safe(c.VAULT).iterdir():
            if not re.fullmatch('[0-9a-f]{32}',tx.name) or c.linked(tx) or (tx/'stage').exists() or (tx/'undone').exists():continue
            try:
                dest,digest,_=c.record(tx)
                managed.add((dest,digest))
            except (ValueError,KeyError,OSError,TypeError):continue
    for i in items:
        key=c.identity(i)
        raw=c.read(i.path)
        meta=c.metadata(raw)
        source={}
        if i.agent=='GitHub':
            try:
                source=json.loads(c.read(i.path.parent.parent/'source.json'))
                if not i.digest or source['digest']!=i.digest or i.path.parent.parent.name!=i.digest:raise ValueError()
            except (KeyError,ValueError,OSError,TypeError):
                source={}
                i.issue='Import changed. Review the original package again.'
        category=prefs['categories'].get(key,i.category)
        if category not in c.CATEGORIES:category='Uncategorized'
        status=i.agent if i.agent in c.AGENTS else ''
        if status=='Shared agents':status='Shared agents (Codex)'
        if status and (i.path.parent,i.digest) in managed:status='Managed · '+status
        rows.append(dict(risks=package_risks(i,source),id=key,name=i.name,desc=i.desc,category=category,agent=i.agent,origin=c.origin(i),
            digest=i.digest,issue=i.issue,state=flags[i.path],path=str(i.path),installed=status,
            author=meta.get('author') or 'Not stated',license=source.get('license') or meta.get('license',''),
            compat=meta.get('compatibility',''),dependencies=meta.get('dependencies',''),version=meta.get('version',''),
            url=source.get('url',''),commit=source.get('commit',''),markdown=raw.decode(errors='replace')))
    return rows

def handle(req):
    op=req['op']
    prefs=c.settings()
    if op=='search':return dict(repos=gh.search(req['q']))
    if op=='discover':return dict(paths=gh.discover(req['repo']))
    if op in ('preview','import'):
        args=(req['repo'],req['commit'],req['path'])
        if op=='preview':return dict(preview=gh.inspect(*args)[0])
        c.ensure_vault()
        i=gh.import_skill(*args)
        return dict(message=i['name']+' imported. Review it under All Skills → Imported before installing.')
    if op=='preset':
        name=req['name']
        if name not in c.PRESETS:raise ValueError('Unknown preset')
        if req.get('reset'):prefs['presets'].pop(name,None)
        else:prefs['presets'][name]=req['ids']
        c.save_settings(prefs)
    if op=='category':
        if req['category'] not in c.CATEGORIES:raise ValueError('Unknown category')
        prefs['categories'][req['id']]=req['category']
        c.save_settings(prefs)
    if op in ('scan','category','preset'):
        targets=[]
        for agent in c.DIRECT:
            try:c.target(agent);targets.append(agent)
            except (OSError,ValueError):pass
        return dict(skills=info(scan(req)),categories=c.CATEGORIES,targets=targets,
                    agents=[a for a,p in c.AGENTS.items() if a not in ('Shared agents','Antigravity IDE','Chatbox Windows') and (c.installed(a) or p.is_dir() or (a=='Chatbox' and c.AGENTS.get('Chatbox Windows',p).is_dir()) or (a=='Antigravity' and c.AGENTS['Antigravity IDE'].is_dir()))],
                    presets={title:sorted(c.preset_keys(title,prefs)) for title in c.PRESETS})
    if op in ('undo','restore'):
        if c.VAULT.exists():
            for tx in sorted(c.safe(c.VAULT).iterdir(),key=lambda p:p.lstat().st_mtime_ns,reverse=True):
                if not re.fullmatch('[0-9a-f]{32}',tx.name) or c.linked(tx) or not tx.is_dir() or (tx/'stage').exists() or (tx/'undone').exists():continue
                dest,_,old=c.record(tx)
                if op=='undo':return dict(token=tx.name,message=('Restore the previous version at ' if old else 'Move the installation to backup from ')+str(dest)+'?')
                if tx.name!=req['token']:raise ValueError('Latest installation changed. Review again.')
                c.rollback(tx);return dict(message='Rolled back '+dest.name)
        raise ValueError('No installation is available to roll back.')
    items=scan(req)
    byid={c.identity(i):i for i in items}
    chosen=[]
    for key,digest in req['chosen'].items():
        i=byid.get(key)
        if not i or not digest or i.digest!=digest or i.issue:raise ValueError('Selection changed. Rescan and review.')
        chosen.append(i)
    rows=info(chosen)
    if not chosen or any(row['issue'] for row in rows):raise ValueError('Choose an eligible package.')
    if op=='export':
        return dict(message='Exported to '+str(c.export_items(chosen,Path(req['parent']))))
    agent=req['agent']
    changes=c.plan(chosen,agent)
    if not changes:raise ValueError('All selected versions are already installed.')
    snapshot={name:old for name,(i,old) in changes.items()}
    risks={row['name']:row['risks'] for row in rows if row['name'] in changes and row['risks']}
    if op=='review':
        return dict(risks=risks,destination=str(c.target(agent)),changes=snapshot)
    if op!='apply' or snapshot!=req['changes']:raise ValueError('Destination changed. Review again.')
    if risks and req.get('approvedRisks')!=risks:
        raise ValueError('Explicit review of scripts and supporting files is required before installation.')
    done=[]
    for name,(item,old) in changes.items():
        try:c.apply_one(agent,item,old);done.append(name)
        except Exception as e:raise ValueError(f'Installed {len(done)} before stopping. {e}')
    return dict(message=f'Installed {len(done)} skills in {agent}.')

if __name__=='__main__':
    try:result=handle(json.load(sys.stdin))
    except Exception as exc:result={'error':str(exc) or 'Unable to complete the operation.'}
    print(json.dumps(result))

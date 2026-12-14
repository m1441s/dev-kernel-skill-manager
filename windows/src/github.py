"""Anonymous, bounded GitHub requests. No archives, shells or checkout hooks."""
from pathlib import Path
from urllib.parse import quote
import hashlib, json, re, subprocess, time, uuid, shutil
import skill_manager as core

API='https://api.github.com'
LICENSES=Path(__file__).parent/'Licenses'
ALLOWED=('MIT','Apache-2.0','BSD-2-Clause','BSD-3-Clause','CC0-1.0')
LEGAL=re.compile(r'^(?:licen[cs]e|copying|copyright|notice|third[-_ ]party|patents|terms)',re.I)
REPO=r'[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}'
MAX_FILE=1_000_000
MAX_TOTAL=5_000_000

def check(ok,message):
    if not ok:raise ValueError(message)

def repo_name(value):
    value=value.strip().removeprefix('https://github.com/').rstrip('/').removesuffix('.git')
    check(re.fullmatch(REPO,value) and value.split('/')[1] not in ('.','..'),'Use https://github.com/owner/repository')
    return value

def sha(value):
    check(re.fullmatch('[0-9a-f]{40}',value),'Invalid Git identifier')
    return value

def fetch(url,limit):
    check(url.startswith((API+'/','https://raw.githubusercontent.com/')),'Untrusted host')
    if core.WINDOWS:return windows_fetch(url,limit)
    result=subprocess.run(['/usr/bin/curl','-q','--silent','--show-error','--globoff','--proto','=https',
        '--max-filesize',str(limit),'--connect-timeout','7','--max-time','18',
        '-A','DEV-KERNEL-Skill-Manager/0.2.1','-w','\n%{http_code}:%header{x-ratelimit-reset}:%header{retry-after}',url],
        env={'PATH':'/usr/bin:/bin'},capture_output=True,timeout=21)
    check(result.returncode!=63,'GitHub response exceeds the download limit.')
    check(not result.returncode,'Could not reach GitHub. Check your connection and try again.')
    body,_,info=result.stdout.rpartition(b'\n')
    code,reset,retry=info.decode().split(':',2)
    if code in ('403','429'):
        when=(' after '+time.strftime('%H:%M',time.localtime(int(reset)))) if reset.isdigit() else ' later'
        if retry.isdigit():when=' in '+retry+' seconds'
        raise ValueError('GitHub request limited or denied. Retry'+when+'.')
    check(code=='200',f'GitHub returned {code}. Check the public repository and try again.')
    check(len(body)<=limit,'Download too large.')
    return body

def api(path):
    return json.loads(fetch(API+path,8_000_000))

def summary(r):
    return dict(repo=repo_name(r['full_name']),license=(r.get('license') or {}).get('spdx_id') or 'Unknown',
                stars=r['stargazers_count'],updated=r['updated_at'][:10],desc=r.get('description') or '')

def search(q):
    q=q.strip()
    if '/' in q:
        return [summary(api('/repos/'+repo_name(q)))]
    check(len(q)<=100,'Shorten the query.')
    data=api('/search/repositories?sort=stars&per_page=25&q='+quote((q+' "SKILL.md" in:readme').strip(),safe=''))
    return [summary(r) for r in data['items']]

def tree(repo,commit):
    data=api('/repos/'+repo_name(repo)+'/git/trees/'+sha(commit)+'?recursive=1')
    check(not data.get('truncated'),'Incomplete repository tree. Choose a smaller repository.')
    return data['tree']

def discover(value):
    repo=repo_name(value)
    commit=sha(api('/repos/'+repo+'/commits?per_page=1')[0]['sha'])
    files=tree(repo,commit)
    return [dict(path=f['path'],commit=commit,category=core.classify('',f['path'],'')) for f in files if f.get('mode') in ('100644','100755')
            and f['path'].split('/')[-1]=='SKILL.md' and len(f['path'])<400]

def legal_id(data):
    text=data.decode('utf8').strip()
    check(not re.search(r'(?i)non[- ]commercial|only for personal use|no distribution|no redistribution|do not distribute|additional restrictions apply',text),'Nonstandard license restriction.')
    def normalize(t):
        t=re.sub(r'(?im)^(?:the )?(?:mit license|mit license \(mit\)|the mit license \(mit\))\s*$','',t)
        t=re.sub(r'(?im)^copyright (?:\(c\) |© )?(?:[0-9]{4}|<year>)[^\n]{1,180}$','',t)
        return re.sub(r'\s+',' ',t.strip()).casefold()
    for identifier in ALLOWED:
        if normalize(text)==normalize((LICENSES/(identifier+'.txt')).read_text()):
            return identifier
    raise ValueError('Unrecognized or modified license text. Manual review required.')

def validate_path(path):
    check(not any(core.reserved(part) for part in path.split('/')),f'Reserved Windows path: {path}')
    check(len(path)<=380 and all(re.fullmatch('[a-zA-Z0-9_][a-zA-Z0-9_. -]{0,119}',s)
          and not s.endswith(('.',' ')) and s.lower() not in core.OMIT
          for s in path.split('/')),f'Unsafe or unsupported path: {path}')
    check(not re.search(r'(?i)credential|password|secret|\.(pem|key|pfx|p12|kdbx)$',path),f'{path}: protected file in package.')

def blob(repo,commit,entry):
    path=entry['path']
    validate_path(path)
    check(entry['mode'] in ('100644','100755') and 0<=entry['size']<=MAX_FILE,f'{path}: unsafe file type or size.')
    data=fetch('https://raw.githubusercontent.com/'+repo+'/'+commit+'/'+quote(path),MAX_FILE)
    check(len(data)==entry['size'] and hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==entry['sha'],f'{path}: Git blob mismatch. Preview again.')
    return data

def manifest(repo,commit,path,entries):
    validate_path(path)
    check(path.split('/')[-1]=='SKILL.md','Missing SKILL.md')
    prefix=path[:-8]
    parents=['']+['/'.join(path.split('/')[:n])+'/' for n in range(1,path.count('/'))]
    matches={}
    seen=set()
    for f in entries:
        p=f['path']
        if f['type']=='tree':continue
        if p.startswith(prefix):
            rel=p[len(prefix):]
        elif p.rpartition('/')[0]+('/' if '/' in p else '') in parents and LEGAL.match(p.split('/')[-1]):
            rel='references/upstream/'+p
        else:continue
        validate_path(p);validate_path(rel)
        check(f['mode'] in ('100644','100755') and f['type']=='blob',f'{p}: Symlinks and submodules are blocked.')
        check(0<=f['size']<=MAX_FILE,f'{p}: File exceeds 1 MB.')
        check(rel.casefold() not in seen,f'{p}: Colliding filenames.')
        check(rel=='SKILL.md' or rel.split('/')[-1].casefold()!='skill.md',f'{p}: Nested skills require separate review.')
        seen.add(rel.casefold());matches[rel]=f
    check('SKILL.md' in matches and len(matches)<=60 and sum(f['size'] for f in matches.values())<=MAX_TOTAL,'Missing skill or package exceeds 60 files / 5 MB.')
    return matches

def verify_terms(data,expected):
    for line in data.decode('utf8',errors='replace').splitlines():
        m=re.search(r'(?i)(?:SPDX-License-Identifier:|^\s*["\x27]?licen[cs]e["\x27]?\s*:)\s*(.*)',line)
        if m:
            value=m[1].strip(' ,\t"\x27')
            check(value.lower() in (expected.lower(),'license','license.txt','license.md','see license','see license.txt','see license.md'),'Unknown or conflicting package license.')
        check(not re.search(r'(?i)non[- ]commercial|all rights reserved|proprietary license|not for redistribution|do not redistribute|personal use only|no redistribution|licensed under (?:the )?(?:GNU|GPL|AGPL|LGPL|MPL)|business source license',line),'Additional restrictions require manual review.')
        if re.search(r'(?i)licensed under|^#+\s*licen[cs]e',line):
            for kind in ALLOWED:
                if kind!=expected and re.search(r'(?i)\b'+re.escape(kind)+r'\b',line):
                    raise ValueError('Conflicting package terms.')


def inspect(value,commit,path):
    repo=repo_name(value);sha(commit)
    r=summary(api('/repos/'+repo))
    check(r['license'] in ALLOWED,'Unknown or unsupported repository license. Import blocked.')
    entries=tree(repo,commit)
    files=manifest(repo,commit,path,entries)
    legal=[(k,f) for k,f in files.items() if LEGAL.match(f['path'].split('/')[-1])]
    check(any(re.fullmatch(r'(?i)(license|copying)(\.md|\.txt)?',f['path']) for k,f in legal),'Missing root license at the selected commit.')
    check(len(legal)<=8,'Too many licensing files. Review manually.')
    loaded={}
    for k,f in legal:
        data=loaded[k]=blob(repo,commit,f)
        try:
            if f['path'].split('/')[-1].lower().startswith(('notice','copyright')):
                verify_terms(data,r['license'])
            else:check(legal_id(data)==r['license'],'Repository and package licenses disagree.')
        except ValueError as exc:raise ValueError(f'{k}: {exc}') from exc
    data=loaded['SKILL.md']=blob(repo,commit,files['SKILL.md'])
    try:verify_terms(data,r['license'])
    except ValueError as exc:raise ValueError(f'{path}: {exc}') from exc
    fields=core.metadata(data)
    name=core.slug(fields.get('name',''))
    check(fields.get('description'),'Missing skill description.')
    risks={k:core.risk(k,f['mode']=='100755',loaded.get(k,b'')) for k,f in files.items()}
    info=dict(risks={k:v for k,v in risks.items() if v},repo=repo,url='https://github.com/'+repo,author=fields.get('author') or 'Not stated',
              license=r['license'],commit=commit,path=path,name=name,desc=fields['description'],
              category=core.classify(fields.get('category',''),name,fields['description']),
              markdown=data.decode('utf8'),files=sorted(files),size=sum(f['size'] for f in files.values()))
    return info,files,loaded

def import_skill(repo,commit,path):
    info,files,loaded=inspect(repo,commit,path)
    root=core.VAULT/'Imports'
    core.safe(core.VAULT)
    root.mkdir(mode=0o700,exist_ok=True)
    core.safe(root)
    tmp=root/('.pending-'+uuid.uuid4().hex);tmp.mkdir(mode=0o700)
    try:
        folder=tmp/info['name'];folder.mkdir()
        for key,f in files.items():
            data=loaded[key] if key in loaded else blob(info['repo'],commit,f)
            if key not in loaded:
                if b'\x00' in data:
                    check(Path(key).suffix.lower() in ('.png','.jpeg','.jpg','.gif','.webp','.woff','.woff2'), f'{key}: unknown binary file. Manual review required.')
                else:
                    try:verify_terms(data,info['license'])
                    except ValueError as exc:raise ValueError(f'{key}: {exc}') from exc
            dest=folder/key
            dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open('xb') as handle:handle.write(data)
        detected={}
        digest=core.bundle(folder,risks=detected)
        for k,v in detected.items():info['risks'].setdefault(k,v)
        check(sorted(p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file())==info['files'],
              'Staged files differ from the verified manifest.')
        info.pop('markdown')
        info['digest']=digest
        (tmp/'source.json').write_text(json.dumps(info))
        check(not (root/digest).exists(),'An exact copy is already in Imports.')
        core.move(tmp,root/digest)
        return info
    finally:
        if tmp.exists():shutil.rmtree(tmp)

def windows_fetch(url,limit):
    from urllib.request import build_opener,HTTPRedirectHandler,Request,ProxyHandler
    from urllib.error import HTTPError,URLError
    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self,*args):return None
    client=build_opener(ProxyHandler({}),NoRedirect())
    try:
        with client.open(Request(url,headers={'User-Agent':'DEV-KERNEL-Skill-Manager/0.2.1'}),timeout=18) as r:
            check(r.status==200,'Unexpected GitHub response.')
            data=r.read(limit+1)
            check(len(data)<=limit,'GitHub response exceeds the download limit.')
            return data
    except HTTPError as e:
        if e.code in (403,429):
            wait=e.headers.get('Retry-After','')
            raise ValueError('GitHub limit reached or request denied. Retry '+(f'in {wait} seconds.' if wait.isdigit() else 'later.'))
        raise ValueError(f'GitHub returned {e.code}. Check repository access.')
    except (TimeoutError,URLError) as e:raise ValueError('Cannot reach GitHub. Check the connection and retry.') from e

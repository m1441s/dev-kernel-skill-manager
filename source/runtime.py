import sys,subprocess as sp,shutil,zipfile,plistlib
from pathlib import Path
P=Path(sys.base_prefix)
lib=P/'lib/python3.12'
app=Path(sys.argv[1])/'Contents'
app.mkdir(parents=True,exist_ok=False)
R=app/'Resources';F=app/'Frameworks';M=app/'MacOS'
for p in (R,F,M):p.mkdir()
def run(*args):sp.run(args,check=True,stderr=sp.PIPE)
info=dict(CFBundleExecutable='SkillManager',CFBundleIdentifier='local.devkernel.skillmanager.native',CFBundleName='DEV KERNEL Skill Manager',CFBundlePackageType='APPL',CFBundleShortVersionString='0.2.1',CFBundleVersion='201',NSHighResolutionCapable=True,CFBundleIconFile='Kernel.icns',LSMinimumSystemVersion='13.0')
(app/'Info.plist').write_bytes(plistlib.dumps(info))
for name in ('LICENSE.txt','THIRD_PARTY_NOTICES.md'):shutil.copyfile('../'+name,R/name)
for a in ('skill_manager.py','github.py','bridge.py','Kernel.icns','Quick Start.txt','Notices.txt'):shutil.copyfile(a,R/a)
shutil.copytree('BuiltIn',R/'BuiltIn',ignore=shutil.ignore_patterns('.DS_Store'))
shutil.copytree('Licenses',R/'Licenses')
with zipfile.ZipFile(R/'python312.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in lib.glob('*.py'):
        if not p.name.startswith(('_sysconfig','sitecustomize','usercustomize','this.py','antigravity')):z.write(p,p.name)
    for sub in ('collections','encodings','ctypes','json','re','importlib','urllib','concurrent','logging','email','unittest','xml','html'):
        for p in (lib/sub).rglob('*.py'):
            if 'test' not in p.parts:z.write(p,str(p.relative_to(lib)))
bins=[P/'Python']
for name in '_ctypes _struct _sha1 _sha2 _sha3 _blake2 _md5 zlib _json _opcode _uuid _queue math binascii _bisect _random _heapq _csv unicodedata _datetime select fcntl _posixsubprocess'.split():
    bins.extend((lib/'lib-dynload').glob(name+'.*.so'))
exe=M/'LibraryEngine'
run('clang','-arch','arm64','-mmacosx-version-min=12.0','-framework','CoreFoundation','-I'+str(P/'include/python3.12'),'launcher.c',P/'Python','-o',exe)
for b in bins:run('lipo',b,'-thin','arm64','-output',F/b.name)
for b in [*F.iterdir(),exe]:
    flags=[]
    for dep in sp.check_output(['otool','-L',b],text=True).splitlines()[1:]:
        path=dep.strip().split(' (')[0]
        if path.startswith(str(P)):
            name=Path(path).name
            assert (F/name).exists(),path
            if name==b.name:flags.extend(['-id','@loader_path/'+name])
            else:flags.extend(['-change',path,('@executable_path/../Frameworks/' if b==exe else '@loader_path/')+name])
    if flags:run('install_name_tool',*flags,b)
    run('codesign','--force','--sign','-',b)
    for dep in sp.check_output(['otool','-L',b],text=True).splitlines()[1:]:
        assert dep.strip().startswith(('/usr/lib/','/System/Library/','@')),dep
print('Verified local linkage for',len(bins)+1,'binaries')

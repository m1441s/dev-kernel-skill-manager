from pathlib import Path
import hashlib,struct,zipfile,shutil,subprocess,os,sys
here=Path(__file__).resolve().parent
os.chdir(here)
source=Path('../source')
runtime=Path('work/runtime.zip')
digest='9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38'
if hashlib.sha256(runtime.read_bytes()).hexdigest()!=digest:raise ValueError('Wrong Python 3.13.17 Windows embeddable distribution')
name='DEV KERNEL Skill Manager 0.2.1'
folder=Path('output')/name
folder.mkdir(parents=True,exist_ok=False)
engine=folder/'engine'
with zipfile.ZipFile(runtime) as z:
    assert z.testzip() is None
    z.extractall(engine)
for sub in ['BuiltIn','Licenses']:
    shutil.copytree(source/sub,engine/sub,ignore=shutil.ignore_patterns('.DS_Store','__pycache__'))
for file in ['skill_manager.py','bridge.py','github.py']:shutil.copyfile(Path('src')/file,engine/file)
shutil.copyfile('Windows Quick Start.txt',folder/'Quick Start.txt')
shutil.copyfile('../LICENSE.txt',folder/'LICENSE.txt')
shutil.copyfile('../THIRD_PARTY_NOTICES.md',folder/'THIRD_PARTY_NOTICES.md')
terms=(source/'Notices.txt').read_text(encoding='utf8').split('Python 3.12 (')[0]
(folder/'Notices.txt').write_text(terms+'\nSPDX reference license texts: https://github.com/spdx/license-list-data\nPython 3.13.17 Windows embeddable runtime, see engine/LICENSE.txt\n',encoding='utf8')
imgs=[(size,(source/'Kernel.iconset'/('icon_'+file+'.png')).read_bytes()) for size,file in [(16,'16x16'),(32,'32x32'),(64,'32x32@2x'),(128,'128x128'),(256,'256x256')]]
ico=struct.pack('<HHH',0,1,len(imgs))
offset=6+16*len(imgs)
for size,data in imgs:
    ico+=struct.pack('<BBBBHHII',size%256,size%256,0,0,1,32,len(data),offset)
    offset+=len(data)
Path('work/Kernel.ico').write_bytes(ico+b''.join(data for size,data in imgs))
exe=folder/(name+'.exe')
flags=['-sdk:4.8'] if os.name!='nt' else ['-codepage:65001']
compiler='mcs' if os.name!='nt' else str(Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe')
subprocess.run([compiler]+flags+['-target:winexe','-platform:x64','-optimize+','-r:System.Windows.Forms.dll','-r:System.Drawing.dll','-r:System.Web.Extensions.dll','-win32icon:work/Kernel.ico','-out:'+str(exe),'src/Manager.cs'],check=True)
(folder/(name+'.exe.config')).write_text('<?xml version="1.0"?><configuration><startup><supportedRuntime version="v4.0" sku=".NETFramework,Version=v4.8"/></startup></configuration>')
out=Path('DEV-KERNEL-SkillManager-0.2.1-Windows-x64.zip')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for file in sorted(folder.rglob('*')):
        if file.is_file():z.write(file,file.relative_to('output'))
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None and sum(x.endswith('/SKILL.md') for x in z.namelist())==100
print(out,out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())

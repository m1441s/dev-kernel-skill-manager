from pathlib import Path
from struct import pack
def frame(key,data):return key.encode()+pack('>I',8+len(data))+data
data=b''
for n,key in zip([16,32,128,256,512],['icp4','icp5','ic07','ic08','ic09']):
    for suffix,code in [('',key),('@2x',{16:'ic11',32:'ic12',128:'ic13',256:'ic14',512:'ic10'}[n])]:
        data+=frame(code,Path(f'Kernel.iconset/icon_{n}x{n}{suffix}.png').read_bytes())
Path('Kernel.icns').write_bytes(frame('icns',data))

"""Lấy thoại tham chiếu tự sản xuất của Xá Lộ 2097, không tổng hợp lại/không clone."""
from pathlib import Path
import shutil,subprocess
d=Path(__file__).resolve().parent
shutil.copyfile(d/'v2'/'voice.json',d/'voice.json')
pcm=bytearray()
for no in range(1,11):
 p=d/f'GIONG-001-{no:02d}.wav'
 shutil.copyfile(d/'v2'/p.name,p)
 pcm.extend(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(p),'-ar','48000','-ac','1','-f','s16le','-']))
 pcm.extend(b'\0'*19200)
subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar','48000','-ac','1','-i','-','-lavfi','showspectrumpic=s=640x360:legend=disabled',str(d/'preview.png')],input=pcm,check=True)

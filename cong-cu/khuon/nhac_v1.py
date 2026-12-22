"""Bản dùng thử ≤30 giây của nhạc nguyên bản nội bộ, không sửa tài sản nguồn."""
from pathlib import Path
import sys,subprocess,shutil
CUT={
 'NHAC-001':(30,'mix.wav'),
 'NHAC-002':(28,'mix.wav'),
 'NHAC-009':(28,'mix.wav'),
 'NHAC-014':(None,'mix-01.wav'),
 'NHAC-015':(27,'mix.wav'),
 'NHAC-034':(None,'mix.wav'),
 'NHAC-038':(None,'mix.wav'),
 'NHAC-039':(None,'mix.wav')
}
def run(*cmd): subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,cmd)],check=True)
def make(code,d):
 d=Path(d); seconds,tail=CUT[code]; raw=d/'v2'/f'{code}-{tail}'
 wav=d/f'{code}-v1.wav'
 if code=='NHAC-014':
  parts=[d/'v2'/f'{code}-mix-{j:02d}.wav' for j in (1,3,6)]
  fx=';'.join(f'[{i}:a]atrim=start=2:end=12,asetpts=PTS-STARTPTS,pan=mono|c0=0.5*c0+0.5*c1[a{i}]' for i in range(3))
  fx+=";[a0][a1]acrossfade=d=0.4:c1=tri:c2=tri[b];[b][a2]acrossfade=d=0.4:c1=tri:c2=tri,afade=t=in:d=0.15,afade=t=out:st=28.5:d=0.7[v]"
  run(*[z for p in parts for z in ('-i',p)],'-filter_complex',fx,'-map','[v]','-ar',48000,'-c:a','pcm_s24le',wav)
 elif seconds is None:shutil.copyfile(raw,wav)
 else:
  # Downmix first so the V1 packet stays light. No peak boost; apply a brief ending glide.
  run('-i',raw,'-t',seconds,'-af',f'pan=mono|c0=0.5*c0+0.5*c1,afade=t=out:st={seconds-.65}:d=0.65','-ar',48000,'-c:a','pcm_s24le',wav)
 if code=='NHAC-001':shutil.copyfile(d/'v2'/f'{code}-dau-hieu-5s.wav',d/f'{code}-dau-hieu-5s.wav')
 run('-i',wav,'-lavfi','showspectrumpic=s=640x360:legend=disabled',d/'preview.png')
if __name__=='__main__':make(*sys.argv[1:])

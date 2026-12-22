"""Copy validated project-original V2 near perspective as a V1 reference."""
from pathlib import Path
import shutil,subprocess
d=Path(__file__).resolve().parent
code=Path(__file__).stem
for j in range(1,4):
    key=f"{code}-{j:02d}"
    shutil.copyfile(d/"v2"/(key+"-gan.wav"), d/(key+".wav"))
subprocess.run(["ffmpeg","-v","error","-y","-i",str(d/(code+"-01.wav")),"-lavfi","showspectrumpic=s=640x360:legend=disabled",str(d/"preview.png")],check=True)

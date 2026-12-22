"""Reduce packed maps from khai-v2/Khai.blend, without changing modeling or rig.

Usage: blender -b /path/Khai.blend -P xuat-v1.py -- /path/to/Pillow-python
Pass the Python executable with Pillow installed. This outputs the V1 .blend
alongside this script, not over the original Khai.blend.
"""
import bpy, sys, tempfile, subprocess
from pathlib import Path

python = sys.argv[sys.argv.index("--") + 1]
resize = """
from PIL import Image
from pathlib import Path
import sys
p=Path(sys.argv[1])
im=Image.open(p)
im.thumbnail((768,768) if 'lightskin' in p.name else (512,512),Image.Resampling.LANCZOS)
if im.mode=='RGBA' and im.getextrema()[3] != (255,255): im.save(p,optimize=True)
else: im.convert('RGB').save(p,format='JPEG',quality=88,optimize=True)
"""
with tempfile.TemporaryDirectory() as folder:
    for tex in bpy.data.images:
        if tex.packed_file:
            p = Path(folder, tex.name)
            p.write_bytes(tex.packed_file.data)
            subprocess.run([python, "-c", resize, str(p)], check=True)
            data=p.read_bytes()
            tex.pack(data=data,data_len=len(data))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name("NGUOI-001.blend")),compress=True)

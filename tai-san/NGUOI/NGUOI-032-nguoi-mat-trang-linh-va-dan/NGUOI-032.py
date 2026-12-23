"""Reproduce four complete, distinct NGUOI-032 variants and one combined V1 preview."""
from pathlib import Path
import bpy,subprocess,tempfile,os
p=Path(__file__).resolve()
kind=p.parents[3]/'cong-cu/khuon'
blender=bpy.app.binary_path
with tempfile.TemporaryDirectory(prefix='xalo-NGUOI-032-') as D:
 tmp=Path(D)
 for i in range(4):
  env=dict(os.environ,XALO_NV32_VARIANT=str(i),XALO_NV32_COMBINE='1')
  subprocess.run([blender,'-b','-t','3','--python-exit-code','1','-P',str(kind/'nhan_vat_v1_dot2.py'),'--',p.stem,str(tmp/str(i))],env=env,check=True)
 subprocess.run([blender,'-b','-t','3','--python-exit-code','1','-P',str(kind/'nhan_vat_32_ghep.py'),'--',str(tmp),str(p.parent)],check=True)

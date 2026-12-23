"""chay.sh chay_ng.py -- NGUOI-001 … [--nhanh (chỉ ảnh tĩnh)]"""
import sys, tempfile, importlib, traceback
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from xuat import *
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for ma in [x for x in a if x.startswith('NGUOI-')]:
        try:
            d = next(REPO.glob(f'tai-san/NGUOI/{ma}-*')); k = f'n{ma[-3:]}'; m = next(m for m in (importlib.import_module(f.stem) for f in sorted(HERE.glob('ng_*.py'))) if hasattr(m, k)); (bpy.ops.wm.read_factory_settings(use_empty=True), hasattr(getattr(MH, '_S', None), 'clear') and MH._S.clear()) if ma != 'NGUOI-001' else None; N, kw = getattr(m, k)(Path(tempfile.mkdtemp())); giao(N, d, xem='tinh' if '--nhanh' in a else False, **kw)
        except Exception as e: traceback.print_exc(); print('V2_LOI', ma, repr(e)[:200], flush=True)

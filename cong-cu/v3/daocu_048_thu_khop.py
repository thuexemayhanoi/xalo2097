"""Kiểm tỷ lệ ghi hình DAOCU-048 trên sàn thùng MAY-001. Không chỉnh tài sản xe."""
import bpy,sys,json,time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
may=next((ROOT/'tai-san/MAY').glob('MAY-001-*/v2/MAY-001.blend'))
hop=next((ROOT/'tai-san/DAOCU').glob('DAOCU-048-*/v3/DAOCU-048.blend'))
outfile=hop.parent/'goc-04-thu-ty-le.png'
bpy.ops.wm.open_mainfile(filepath=str(may),load_ui=False)
s=bpy.context.scene
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1
c0="DAOCU-048"
base=bpy.data.objects
vehicle=[x for x in s.objects if x.type=="MESH" and not x.hide_render and x.name.startswith("MAY-001")]
with bpy.data.libraries.load(str(hop),link=False) as (a,b):
    b.objects=[n for n in a.objects if n.startswith(c0) and n not in [c0+"_nen",c0+"_cam"] and "_cam_" not in n and "_QA_" not in n and n not in [c0+"_den.003",c0+"_den.004",c0+"_den.005"]]
obs=[ob for ob in b.objects if ob is not None and ob.type in ("MESH","CURVE","FONT","EMPTY")]
c=bpy.data.collections.new("DAOCU-048_THU_KHOP");s.collection.children.link(c)
for ob in obs:c.objects.link(ob)
bpy.context.view_layer.update()
def t_mesh(o):
    obj=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=obj.to_mesh()
    if not m:return [],[]
    vv=[obj.matrix_world@v.co for v in m.vertices]
    pp=[tuple(p.vertices) for p in m.polygons]
    obj.to_mesh_clear()
    return vv,pp
def bb(vec):
    return [min(v[i] for v in vec) for i in range(3)],[max(v[i] for v in vec) for i in range(3)]
def bbo(ob):
    return bb(t_mesh(ob)[0])
floor=bbo(base["MAY-001_box.065"])
front=bbo(base["MAY-001_box.100"])
side=bbo(base["MAY-001_box.080"])
xyz=(-.81,-.388,floor[1][2]+.0016)
for o in obs:
    if o.parent not in obs:o.location+=Vector(xyz)
lid=base['DAOCU-048_v3_cum_nap_thao']
# Closed and full 0.14 m lid-removal throw must be mesh-clear.
states={}
for lift,st in ((0.0,"lap"),(.14,"thao_nap")):
    lid.location.z=lift+xyz[2]
    bpy.context.view_layer.update()
    prop_mesh=[(o,*t_mesh(o)) for o in obs if o.type=="MESH"]
    lo,hi=bb([v for _,vs,_ in prop_mesh for v in vs])
    tree=BVHTree.FromPolygons([v for _,vs,_ in prop_mesh for v in vs],[tuple(i+sum(len(prop_mesh[j][1]) for j in range(k)) for i in ix) for k,(_,_,ps) in enumerate(prop_mesh) for ix in ps])
    clashes=[]
    for o in vehicle:
        vv,pp=t_mesh(o)
        if not vv or not pp:continue
        lk,hk=bb(vv)
        if not all(lo[i] <= hk[i] and lk[i] <= hi[i] for i in range(3)): continue
        if tree.overlap(BVHTree.FromPolygons(vv,pp)):clashes.append(o.name)
    q={"kich_thuoc_m":[round(hi[i]-lo[i],4) for i in range(3)],"do_nang_nap_m":lift,
       "khe_den_vach_truoc_m":round(lo[1]-front[1][1],4),"khe_den_vach_hong_m":round(lo[0]-side[1][0],4),
       "khe_san_m":round(lo[2]-floor[1][2],4),"luoi_xuyen_xe":clashes}
    assert not clashes and min(q["khe_den_vach_truoc_m"],q["khe_den_vach_hong_m"])>=.05,q
    assert 0<=q["khe_san_m"]<=.004,q
    states[st]=q
camdat=bpy.data.cameras.new("DAOCU-048_fit");camera=bpy.data.objects.new(camdat.name,camdat);s.collection.objects.link(camera)
camera.location=(.08,.544,1.82);aim=Vector((-.801,-.537,1.30));camera.rotation_euler=(aim-camera.location).to_track_quat("-Z","Y").to_euler()
camdat.lens=54;camdat.clip_end=50;s.camera=camera
for n,p,e,color,size in (("tam_ct",(-1.30,.23,2.55),160,(.82,.90,1.0),1.0),("hot_pin",(.65,-.35,2.36),121,(1.0,.68,.43),.8)):
    l=bpy.data.lights.new("DAOCU-048_fit_"+n,"AREA");l.energy=e;l.shape="DISK";l.size=size;l.color=color
    ob=bpy.data.objects.new(l.name,l);s.collection.objects.link(ob);ob.location=p;ob.rotation_euler=(aim-ob.location).to_track_quat("-Z","Y").to_euler()
s.render.engine="CYCLES";s.cycles.device="CPU";s.cycles.use_denoising=True;s.cycles.samples=14
s.render.threads_mode="FIXED";s.render.threads=2;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format="PNG"
s.render.filepath=str(outfile)
lid.location.z=xyz[2]
t=time.monotonic();bpy.ops.render.render(write_still=True);dt=round(time.monotonic()-t,2)
report={"mien_thu":"sàn thùng sau MAY-001, góc trái gần cabin; chưa khẳng định hợp cabin CANH-009 hoặc chỗ gắn chính thức",
       "plate_xyz_m":xyz,"scope_geometric":"BVH lưới đánh giá hai vị trí của nắp; không tuyên bố mô phỏng độ bền hoặc chuyển động liên tục.",
       "units":"m","trang_thai":states,"hinh":outfile.name,"checkpoint_nguon":str(may.relative_to(ROOT)),"giay_render":dt}
(hop.parent/'kiem-thu-khop.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
p=hop.parent/'status.json';v=json.loads(p.read_text());v["ghi_chu"]["gioi_han"]=report["mien_thu"];v["thu_khop"]="kiem-thu-khop.json";p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n")
print("DAOCU-048 FIT",report,flush=True)

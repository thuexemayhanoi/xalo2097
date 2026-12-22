# dump the smooth (no shake) camera path used by the key renders
s=open("scene.py").read().split("# ---------- render")[0].replace('open("state.json","w")','open("/dev/null","w")')
exec(compile(s,"scene","exec"))
REST=True; o=[]
for f in range(1,F+1): setcam(f); bpy.context.view_layer.update(); o.append([list(r) for r in cam.matrix_world])
json.dump(o,open("rest.json","w")); print("rest",len(o))

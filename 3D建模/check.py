import bpy,bmesh
g=bpy.context.evaluated_depsgraph_get()
count=0
for o in g.objects:
 if o.type not in ('MESH','CURVE'):continue
 m=o.to_mesh();count+=len(m.loop_triangles)
 if o.name.startswith(('脸','一体手掌','腿','轻量 · 奶桃','轻量 · 肤色')):
  b=bmesh.new();b.from_mesh(m);left=set(b.verts);components=[]
  while left:
   todo=[left.pop()];k=0
   while todo:
    p=todo.pop();k+=1
    for e in p.link_edges:
     q=e.other_vert(p)
     if q in left:todo.append(q);left.remove(q)
   components.append(k)
  print(o.name,components,sum(not e.is_manifold for e in b.edges),sum(not v.is_manifold for v in b.verts))
  b.free()
 o.to_mesh_clear()
print(count)

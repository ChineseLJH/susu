import bpy,collections,time
from mathutils import Vector
t=time.monotonic()
g=bpy.context.evaluated_depsgraph_get()
a=collections.Counter()
for o in g.objects:
 if o.type not in ('CURVE','MESH'):continue
 m=o.to_mesh();a[o.name.split('.')[0]]+=len(m.loop_triangles);o.to_mesh_clear()
print(len(g.objects),sum(a.values()),a.most_common(14),round(time.monotonic()-t,3))

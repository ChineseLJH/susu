# Run with Blender 5 from the original full body file, before evaluating modifiers.
import bpy,bmesh,os,collections
from mathutils import Vector as V,Matrix
from math import *
D=bpy.data;O=D.objects;C=bpy.context.scene
root=os.path.dirname(os.path.abspath(__file__))
def mesh(name,verts,faces,mat):
 m=D.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
 b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free()
 o=O.new(name,m);C.collection.objects.link(o);m.materials.append(D.materials[mat])
 for f in m.polygons:f.use_smooth=True
 return o
def sweep(name,rows,mat,loop=False):
 n=len(rows[0]);k=len(rows)
 faces=[(i*n+j,i*n+(j+1)%n,((i+1)%k)*n+(j+1)%n,((i+1)%k)*n+j) for i in range(k if loop else k-1) for j in range(n)]
 if not loop:faces.extend([tuple(range(n)),tuple(range(n*(k-1),n*k))])
 return mesh(name,sum(rows,[]),faces,mat)
def shell(o,t,mat):
 o.data.materials.append(D.materials[mat]);m=o.modifiers.new('布料厚度','SOLIDIFY');m.thickness=t;m.material_offset=len(o.data.materials)-1;m.use_even_offset=False
def angles(n):return [2*pi*i/n for i in range(n)]
for o in list(O):
 for m in list(o.modifiers):
  if m.type=='SUBSURF':
   m.show_viewport=False;m.quality=2
   if o.name!='脸':o.modifiers.remove(m)
 if o.type=='MESH' and o.name.startswith(('手指','拇指')):
  for p in o.data.vertices:
   t=(p.co.z-min(v.co.z for v in o.data.vertices))/.38
   p.co.y-=.085*max(0,1-t)**2
for n in ['裙褶','内衬']:
 o=O[n];b=bmesh.new();b.from_mesh(o.data);b.verts.ensure_lookup_table()
 bmesh.ops.delete(b,geom=[b.verts[-1],b.verts[-2]],context='VERTS')
 b.to_mesh(o.data);b.free();shell(o,.035 if n=='裙褶' else .022,'靛蓝' if n=='裙褶' else '冰蓝衬布')
for s,suffix in [(-1,''),(1,'.001')]:
 a=V((s*.596,0,-.803)).normalized();u=V((.803,0,s*.596));v=V((0,1,0));base=V((s*3.327,0,-5.783))
 o=O['宽袖'+suffix];b=bmesh.new();b.from_mesh(o.data)
 bmesh.ops.bisect_plane(b,geom=list(b.verts)+list(b.edges)+list(b.faces),plane_co=base-a*.47,plane_no=a,clear_outer=True,dist=.00001)
 b.to_mesh(o.data);b.free();shell(o,.055,'冰蓝衬布')
 for n in ['袖口','袖口金边','袖里']:O.remove(O[n+suffix],do_unlink=True)
 def tube(n,profile,mat):
  return sweep(n,[[base+a*h+u*(r*cos(t))+v*(r*sin(t)) for t in angles(64)] for h,r in profile],mat,True)
 tube('翻折袖口',[(-.52,1),(-.49,1.016),(-.04,1.035),(0,1.024),(.008,.99),(.008,.947),(-.018,.932),(-.51,.89)],'藏青呢')
 tube('袖口金线',[(-.545,1.026),(-.485,1.033),(-.485,.976),(-.545,.976)],'金线')
 tube('袖内衬',[(-.02,.94),(-.04,.91),(-.55,.855),(-1.24,.676),(-1.24,.706),(-.56,.885)],'墨蓝皮革')
 tube('袖缘绣线',[(-.086,1.038),(-.066,1.039),(-.066,1.02),(-.086,1.02)],'浅金绣线')
 sweep('腕部',[[base+a*h+u*(r*cos(t))+v*(r*sin(t)-.095) for t in angles(32)] for h,r in [(-1.7,.255),(-.64,.24),(-.17,.19),(.06,.19)]],'肤色')
 sweep('安全裤',[[V((s*x+rx*cos(t),ry*sin(t),z)) for t in angles(48)] for z,x,rx,ry in [(-5.38,.53,.64,.69),(-5.9,.62,.77,.74),(-6.52,.73,.794,.73),(-6.62,.74,.784,.72)]],'午夜蓝')
# Layered asymmetric locks over crown
ramp=D.materials['雪银 · 冰蓝'].node_tree.nodes.get('Color Ramp').color_ramp
ramp.elements[-1].color=(.83,.856,.975,1)
ramp.elements[3].color=(.705,.747,.95,1)
C.view_settings.exposure=-.24
for i,ph in enumerate(angles(17)):
 rows=[]
 for j in range(33):
  t=j/32;theta=.0+t*(1.02+.15*sin(i*4.2))
  w=(.13+.20*sin(pi*t)**.6)*(1-.96*t**5)
  phi=ph+.62*(1-t)**2+.09*sin(t*pi+i)
  row=[]
  for q in angles(16):
   f=phi+w*cos(q);h=.15*sin(q)*sin(pi*t)**.6
   z=2.53*cos(theta)+h-.29*t**5+.024*sin(3*ph)*sin(pi*t)
   row.append((-.23*(1-t)**2+(2.54+h)*sin(theta)*cos(f),-.16*(1-t)**2+(2.81+h)*sin(theta)*sin(f),z))
  rows.append(row)
 sweep('偏分顶发',rows,'雪银 · 冰蓝')
 for k in [3,6]:
  d=D.curves.new('顶发纹理','CURVE');d.dimensions='3D';d.bevel_depth=.009 if k==6 else .012;d.bevel_resolution=0
  d.materials.append(D.materials['发丝暗线' if k==6 else '银丝'])
  sp=d.splines.new('POLY');sp.points.add(32)
  for j,p in enumerate(sp.points):
   x,y,z=rows[j][k];p.co=(x,y,z+.004,1);p.radius=sin(pi*j/32)**.65
  C.collection.objects.link(O.new('顶发纹理',d))
for p in O['脸'].data.vertices:
 x,y,z=p.co
 if y<-1:
  p.co.y-=.093*exp(-(x/.174)**2-((z+1.15)/.148)**2)
# Keep like curves editable as separate splines.
groups=collections.defaultdict(list)
for o in O:
 if o.type=='CURVE':
  d=o.data;groups[(o.name.split('.')[0],o.active_material,d.bevel_depth,d.bevel_resolution,d.resolution_u,d.dimensions,d.use_fill_caps,tuple(o.scale))].append(o)
for g in groups.values():
 if len(g)<3:continue
 with bpy.context.temp_override(active_object=g[0],selected_editable_objects=g,selected_objects=g):
  bpy.ops.object.join()
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.overlay.show_overlays=False;space.shading.color_type='MATERIAL';space.region_3d.view_perspective='CAMERA'
C.cycles.samples=48
C.cycles.use_denoising=False
C.render.use_simplify=False
for m in D.materials:
 if m.use_nodes:
  bs=m.node_tree.nodes.get('Principled BSDF')
  if bs:m.diffuse_color=bs.inputs[0].default_value[:]
D.materials['雪银 · 冰蓝'].diffuse_color=(.8,.84,1,1)
D.materials['蓝金瞳'].diffuse_color=(.06,.35,.7,1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'Susu.blend'),compress=True)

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
import sys
L='lite' in sys.argv
ctx=bpy.context
def active(o):
 ctx.view_layer.objects.active=o
def apply(o,m):
 active(o);bpy.ops.object.modifier_apply(modifier=m.name)
def smooth(o,iterations,amount):
 m=o.modifiers.new('柔化','SMOOTH');m.iterations=iterations;m.factor=amount;apply(o,m)
def stroke(name,coords,mat,r):
 d=D.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=0;d.resolution_u=4
 sp=d.splines.new('POLY');sp.points.add(len(coords)-1)
 for j,(p,v) in enumerate(zip(sp.points,coords)):
  p.co=(*v,1);p.radius=.02+sin(pi*j/(len(coords)-1))**.52
 d.materials.append(D.materials[mat]);C.collection.objects.link(O.new(name,d))
def base(o):return o.name.split('.')[0]
def modify(o,func):
 mat=o.matrix_world;inv=mat.inverted()
 if o.type=='MESH':
  for p in o.data.vertices:p.co=inv@V(func(*(mat@p.co)))
 elif o.type=='CURVE':
  for sp in o.data.splines:
   for p in sp.points:p.co=(*(inv@V(func(*(mat@p.co.xyz)))),p.co.w)
   for p in sp.bezier_points:p.co=inv@V(func(*(mat@p.co)))
def sat(t):return min(1,max(0,t))
def gauss(t):return exp(-t*t)
for o in list(O):
 if base(o) in ('偏分顶发','顶发纹理','手掌','手指','拇指','发顶','颈','腕部'):O.remove(o,do_unlink=True)
# A single continuous, fluted crown, with an elongated off-centre part.
def crown(t,a):
 flow=a+.11*sin(2*a+.6)*sin(t*pi)+.054*sin(4*a-2*t)
 f=sin(12*a+.98*sin(3*a)+.47*sin(5*a))*.043+.014*sin(23*a+2*sin(4*a))
 back=(1+sin(a))*.5
 theta=t*(1.035+.53*back+.09*sin(5*a)+.07*sin(9*a+.8))
 h=f*sin(pi*t)**.86-.33*t**6
 x=(2.565+h)*sin(theta)*cos(flow)-.24*(1-t)**2
 y=(2.74+.16*sin(a)+h)*sin(theta)*sin(flow)-.06+.64*sin(a)*(1-t)**3
 z=(2.52+h)*cos(theta)+.04*sin(theta)*cos(flow)-.055*gauss(x/.16)*gauss(y/.7)
 return x,y,z
rows=[[crown(.002+.998*j/45,a) for a in angles(216)] for j in range(46)]
# close along the part; the underside is buried inside the bob
rows.append([(x*.8,y*.8,z-.28) for x,y,z in rows[-1]])
cap=sweep('银发 · 连续分缝',rows,'雪银 · 冰蓝')
for k,a in enumerate(angles(31)):
 a+=.046*sin(2.7*k)
 pts=[]
 for j in range(28):
  t=.045+.12*abs(sin(k))+.72*j/27
  x,y,z=crown(t,a+.025*sin(4*t+k));pts.append((x*1.001,y*1.001,z+.003))
 stroke('发梢细光',pts,'银丝' if k%3 else '发丝暗线',.008)
def hair(x,y,z):
 t=sat((z-.23)/1.85)
 return x*(1-.059*t*t)+.055*sin(z*2.3+y)*t,y*(1-.058*t*t),z-.13*t*t
for o in list(O):
 if base(o) in ('细丝','翘发'):
  for sp in list(o.data.splines):
   if any(p.co.z>2.5 for p in sp.points):o.data.splines.remove(sp)
  if not o.data.splines:O.remove(o,do_unlink=True);continue
 if base(o) in ('发束','卷发','发丝','细丝','后发细卷'):modify(o,hair)
 if o.name=='呆毛':modify(o,lambda x,y,z:(x+.15*sin((z-2.23)*2.5),y+.22*(z-2.25),z+.075*x))
# Hide scalp at temples while allowing the face to taper toward the jaw.
sweep('鬓发底层', [[(2.16*sin(t)*cos(a),.12+1.96*sin(t)*sin(a)+.42*sat((t-1.23)/.7)*max(0,-sin(a)),.18+2.19*cos(t)) for a in angles(64)] for t in [.02+i*.083 for i in range(25)]],'雪银 · 冰蓝')
# Arched, asymmetric flyaway bangs follow the part into the fringe
for s in (-1,1):
 for k in range(3):
  rows=[]
  for j in range(32):
   t=j/31;angle=.12+t*(1.43-.145*k+.04*s)
   x=-.21*(1-t)+s*(.26+.47*k)*sin(angle)+.19*sin(t*4+s*.6)
   y=-(2.435-.153*k)*sin(angle)-.045+.245*t**6
   z=2.515*cos(angle)-.11*t
   w=(.155+.044*k)*(.012+sin(pi*t)**.79)
   rows.append([(x+w*cos(q),y-.51*w*sin(q)*sin(angle),z+.51*w*sin(q)*cos(angle)) for q in angles(12)])
  sweep('碎刘海',rows,'雪银 · 冰蓝')
# Layered face treatment: recessed orbital area and modelling of nose, chin and cheek.
def face(x,y,z):
 e=gauss((abs(x)-.77)/.49)*gauss((z+.88)/.39)
 return x*(1-.029*gauss((z+1.78)/.29)),y+sat(-y)*(.095*e+.019*gauss(x/.19)*gauss((z+1.12)/.16)-.045*gauss((z+1.45)/.27)*gauss(x/.7)),z
modify(O['脸'],face)
for o in list(O):
 if base(o) in ('眼白','虹膜','虹膜边缘','瞳孔','高光','金瞳','星芒','晨光') or (base(o)=='线条' and o.active_material.name in ['睫毛','睫毛反光','星光','冰晶','眉','笑']):
  modify(o,lambda x,y,z:(x,y+.055*gauss((abs(x)-.77)/.48)*gauss((z+.88)/.52),z))
 if o.name=='微笑':modify(o,lambda x,y,z:(x*1.09,y-.048,z+.035*abs(x)))
 if o.name in ('线条.027','线条.059'):modify(o,lambda x,y,z:(x,y-.085,z-.10))
for s in (-1,1):
 for k in range(3):
  stroke('颊红',[(s*(.93+k*.085+.04*j/6),-1.54+.056*k+.008*j,-1.355+.012*j+.022*k) for j in range(7)],'腮红',.011)
# Continuous throat and jaw, blended only near the submental crease.
profile=[(-2.72,.72,.51,-.075),(-2.54,.584,.46,-.087),(-2.39,.432,.39,-.116),(-2.31,.374,.36,-.136),(-2.24,.342,.347,-.155),(-2.16,.334,.35,-.171),(-2.08,.345,.369,-.177),(-2.01,.365,.416,-.174),(-1.95,.396,.473,-.16),(-1.89,.453,.53,-.135),(-1.81,.533,.60,-.106),(-1.69,.60,.657,-.088),(-1.48,.64,.69,-.08)]
neck=sweep('颈肩过渡',[[(w*cos(q),y+r*sin(q),z) for q in angles(48)] for z,w,r,y in profile],'奶桃')
head=O['脸'];head.modifiers.clear()
union=head.modifiers.new('下颌融合','BOOLEAN');union.operation='UNION';union.solver='EXACT';union.object=neck
apply(head,union);O.remove(neck,do_unlink=True)
bm=bmesh.new();bm.from_mesh(head.data)
zone=[p for p in bm.verts if -2.095<p.co.z<-1.55 and abs(p.co.x)<.71 and -.995<p.co.y<.69]
for _ in range(7):bmesh.ops.smooth_vert(bm,verts=zone,factor=.49,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.to_mesh(head.data);bm.free()
for f in head.data.polygons:f.use_smooth=True
# Round knee transitions without moving the sock seam.
for leg in [O['腿'],O['腿.001']]:
 mod=leg.modifiers.new('膝部过渡','SUBSURF');mod.levels=1;mod.render_levels=1;mod.use_limit_surface=False;apply(leg,mod)
# Loft palm, tapered three-joint fingers, then union the webbing with a voxel remesh.
for s in [-1,1]:
 a=V((s*.596,0,-.803));u=V((s*.803,0,.596));v=V((0,1,0));origin=V((s*3.327,-.095,-5.783))
 def handpoint(h,x,y):return origin+a*h+u*x+v*y
 parts=[]
 def finger(profile):
  parts.append(sweep('掌指',[[handpoint(h,x+w*cos(j),y+d*sin(j)) for j in angles(16)] for h,x,y,w,d in profile],'肤色'))
 finger([(-3.98,.01,.091,.21,.212),(-3.68,0,.086,.30,.31),(-2.53,-.045,.076,.285,.274),(-1.93,-.062,.07,.254,.244),(-1.63,-.043,.05,.268,.248),(-1.02,-.019,.021,.24,.223),(-.58,0,.006,.201,.176),(-.33,.004,0,.178,.151),(-.22,.004,0,.18,.144),(-.13,.005,0,.204,.148),(-.058,.01,-.005,.236,.156),(.045,.012,-.012,.279,.162),(.145,.02,-.021,.322,.154),(.244,.02,-.028,.34,.136),(.316,.021,-.03,.326,.109),(.365,.02,-.034,.279,.079),(.407,.01,-.038,.173,.035)])
 for i,(x,length) in enumerate([(-.216,.493),(-.066,.556),(.091,.515),(.239,.39)]):
  rows=[]
  for t,r in [(0,.079),(.28,.079),(.55,.071),(.76,.068),(.9,.059),(.97,.035),(1,.012)]:
   rows.append((.279+t*length,x*(1+.58*t)+.018*t+.014*sin(t*pi),-.03-.026*t-(.075+i*.015)*t*t,r,r*.94))
  finger(rows)
 finger([(-.042,-.115,-.018,.084,.091),(.05,-.192,-.04,.117,.115),(.138,-.276,-.058,.115,.106),(.247,-.407,-.082,.092,.087),(.343,-.501,-.139,.071,.068),(.376,-.526,-.168,.032,.031)])
 o=parts[0];active(o)
 with ctx.temp_override(active_object=o,selected_editable_objects=parts,selected_objects=parts):bpy.ops.object.join()
 o.name='一体手掌';o.data.remesh_voxel_size=.024
 bpy.ops.object.voxel_remesh();smooth(o,7,.62)
 for f in o.data.polygons:f.use_smooth=True
# Tailored folds on sleeves, upper jacket and pleated skirt.
def sleeve(x,y,z):
 s=1 if x>0 else -1
 h=(abs(x)-3.327)*.596-(z+5.783)*.803
 w=(abs(x)-3.327)*.803+(z+5.783)*.596
 q=atan2(y,w);fall=gauss((h+1.98)/1.02)
 r=fall*(.028*cos(5*q+1.03*h)+.021*cos(9*q-h)+.04*sin(10*h+3*cos(q))*gauss((h+2.85)/.49))
 return x+s*.803*r*cos(q),y+r*sin(q),z+.596*r*cos(q)-.042*fall
def skirt(x,y,z):
 q=atan2(y*1.34,x);t=sat((-z-5.15)/1.83)
 w=t*(.015*sin(5*q+.6)+.009*cos(9*q))
 return x*(1+w),y*(1+w),z+t*t*(.073*sin(3*q+.25)+.037*sin(7*q))
for o in list(O):
 if base(o)=='宽袖':modify(o,sleeve)
 if base(o) in ['裙褶','内衬']:modify(o,skirt)
 if base(o) in ['白衬衣','燕尾外套']:modify(o,lambda x,y,z:(x,y*(1+.042*sin(12*z+3*x)*gauss((z+4.32)/.45)),z))
# Camera-independent toon key, two shadow steps and grazing-angle ink.
for m in D.materials:
 if not m.node_tree or m.name in ['星光','水晶','水晶.001','瞳光','粉晶','紫晶','紫晶.001','蓝晶','金线','浅金','琥珀金','浅金绣线','蓝金瞳','睫毛','微笑','笑','眼白']:continue
 nodes=m.node_tree.nodes;link=m.node_tree.links.new
 bs=nodes.get('Principled BSDF')
 if not bs:continue
 def node(t,x,y):
  n=nodes.new('ShaderNode'+t);n.location=(x,y);return n
 def color(n,idx,src):
  if isinstance(src,tuple):n.inputs[idx].default_value=src
  else:link(src,n.inputs[idx])
 def mix(x,y,mode,left,right,f=1):
  n=node('MixRGB',x,y);n.blend_type=mode;n.inputs[0].default_value=f;color(n,1,left);color(n,2,right);return n.outputs[0]
 def ramp(src,x,y,stops):
  n=node('ValToRGB',x,y);link(src,n.inputs[0]);r=n.color_ramp
  r.elements.remove(r.elements[1])
  for i,(t,c) in enumerate(stops):
   e=r.elements.new(t) if i else r.elements[0];e.position=t;e.color=(*c,1)
  return n.outputs[0]
 inp=bs.inputs[0];src=inp.links[0].from_socket if inp.is_linked else tuple(inp.default_value)
 geo=node('NewGeometry',0,-700);dot=node('VectorMath',200,-700);dot.operation='DOT_PRODUCT';link(geo.outputs['Normal'],dot.inputs[0]);dot.inputs[1].default_value=(-.39,-.62,.68)
 skin=m.name in ['肤色','奶桃']
 shade=ramp(dot.outputs['Value'],410,-700,[(0,(.86,.62,.63) if skin else (.53,.6,.81)),(.09,(.97,.84,.81) if skin else (.78,.83,.97)),(.43,(.99,.87,.84) if skin else (.8,.86,.99)),(.51,(1.09,1.06,1.09))])
 src=mix(710,-480,'MULTIPLY',src,shade)
 if m.name=='雪银 · 冰蓝':
  sep=node('SeparateXYZ',160,-1110);link(geo.outputs[0],sep.inputs[0]);sc=node('Math',355,-1110);sc.operation='MULTIPLY';sc.inputs[1].default_value=.64;link(sep.outputs[2],sc.inputs[0])
  band=ramp(sc.outputs[0],560,-1110,[(.46,(0,0,0)),(.55,(.115,.113,.093)),(.63,(0,0,0))])
  src=mix(920,-440,'ADD',src,band)
 lw=node('LayerWeight',720,-840)
 edge=ramp(lw.outputs['Facing'],950,-840,[(.81,(1,1,1)),(.97,(.76,.64,.65) if skin else (.36,.36,.54))])
 src=mix(1220,-440,'MULTIPLY',src,edge)
 em=node('Emission',1440,-440);link(src,em.inputs[0]);em.inputs[1].default_value=1.35
 blend=node('MixShader',1660,-220);blend.inputs[0].default_value=.77;link(bs.outputs[0],blend.inputs[1]);link(em.outputs[0],blend.inputs[2])
 out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL');out.location=(1890,-220);link(blend.outputs[0],out.inputs[0])
C.view_settings.exposure=-.09
C.cycles.samples=24;C.cycles.max_bounces=3
C.camera.location=(0,-22,-4.16);C.camera.rotation_euler=(pi/2,0,0);C.camera.data.ortho_scale=16.45
# Bake evaluated meshes in the delivery copies. Source V3 stays intact.
curve_names=set()
if L:
 for o in list(O):
  if base(o) in ('发丝','细丝','发梢细光'):O.remove(o,do_unlink=True)
 o=O['裙褶'];old=o.data
 inds=[0,1,4,5,7,8,12]
 vertices=[old.vertices[i*240+j].co[:] for i in inds for j in range(0,240,3)]
 faces=[(i*80+j,(i+1)*80+j,(i+1)*80+(j+1)%80,i*80+(j+1)%80) for i in range(6) for j in range(80)]
 m=D.meshes.new('裙摆条纹');m.from_pydata(vertices,[],faces);m.update()
 for mat in old.materials:m.materials.append(mat)
 for f in m.polygons:f.material_index=int(f.index//80 in (2,4));f.use_smooth=True
 o.data=m
bpy.ops.object.select_all(action='DESELECT')
for o in list(O):
 if o.type not in ['MESH','CURVE']:continue
 if o.type=='CURVE':
  if L:curve_names.add(o.name);o.data.bevel_resolution=0;o.data.resolution_u=1
  if L:o.select_set(True)
  continue
 if o.name=='脸':o.modifiers.clear()
 n=len(o.data.polygons);name=base(o)
 if name in ['一体手掌','卷发','发束','银发 · 连续分缝','呆毛','脸','裙褶','内衬','宽袖','腿']:
  ratio={'一体手掌':.13,'卷发':.38,'发束':.4,'银发 · 连续分缝':.52,'脸':1,'裙褶':1,'内衬':1,'宽袖':1}.get(name,.67)
  if L:ratio={'一体手掌':.041,'卷发':.035,'发束':.043,'银发 · 连续分缝':.105,'脸':.38,'裙褶':.27,'内衬':.21,'宽袖':.31}.get(name,.21)
 else:
  ratio=min(1,(125 if L else 600)/n)
  if n>1100:ratio=.025 if L else .135
  if name in ['眼白','虹膜','瞳孔','虹膜边缘','萝卜','发顶','鞋头','鞋身','后发','鬓发底层']:ratio=.12 if L else .55
 if L:
  if name=='裙褶':ratio=1
  elif name in ('卷发','发束','碎刘海'):ratio=.026 if name!='碎刘海' else .105
  elif name=='脸':ratio=.20
  elif name=='宽袖':ratio=.22
  elif name not in ('银发 · 连续分缝','一体手掌','内衬','腿','眼白','虹膜边缘','虹膜','呆毛'):ratio*=.55
 if name=='一体手掌':ratio=min(1,(780 if L else 3600)/(n*2))
 if name=='腿':ratio=.095 if L else .53
 if ratio<1:
  mod=o.modifiers.new('细节预算','DECIMATE');mod.ratio=ratio
  if not L:mod.show_render=True
 if (L or ratio<1) and not (not L and name in ('内衬','裙褶','宽袖')):o.select_set(True)
active(ctx.selected_objects[0]);bpy.ops.object.convert(target='MESH')
if L:
 bpy.ops.object.select_all(action='DESELECT')
 for o in list(O):
  if o.type=='MESH' and o.name in curve_names:
   mod=o.modifiers.new('线条简化','DECIMATE');mod.ratio=.21 if base(o)=='线条' else .125;o.select_set(True)
 if ctx.selected_objects:
  active(ctx.selected_objects[0]);bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
if L:
 groups=collections.defaultdict(list)
 for o in O:
  if o.type=='MESH' and len(o.data.materials)==1:groups[o.active_material].append(o)
 for material,parts in groups.items():
  if len(parts)<2:continue
  o=parts[0];active(o)
  with ctx.temp_override(active_object=o,selected_editable_objects=parts,selected_objects=parts):bpy.ops.object.join()
  o.name='轻量 · '+material.name
ctx.preferences.filepaths.save_version=0
C.render.filepath='//render/V4_2_'
D.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'Susu'+('_Lite' if L else '')+'.blend'),compress=True)

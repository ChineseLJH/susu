import bpy as b, math, os, sys
from math import sin,cos,pi,sqrt
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__))
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
def group(name):
 global col
 col=b.data.collections.new(name);sc.collection.children.link(col)
def C(hex):
 return tuple((int(hex[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(name,h,metal=0,glow=.18):
 m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=C(h)
 t=m.node_tree;p=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=C(h)
 p.inputs['Roughness'].default_value=.49;p.inputs['Specular IOR Level'].default_value=.16;p.inputs['Metallic'].default_value=metal
 p.inputs['Emission Color'].default_value=C(h);p.inputs['Emission Strength'].default_value=glow
 return m
def grad(name,stops,globalZ=False,glow=.24):
 m=mat(name,stops[-1][1],0,glow);t=m.node_tree;n=t.nodes;l=t.links.new
 a=n.new('ShaderNodeSeparateXYZ');r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e.remove(e[1])
 if globalZ:
  v=n.new('ShaderNodeMapRange');v.inputs[1].default_value=-2.6;v.inputs[2].default_value=2.5
  l(n.new('ShaderNodeNewGeometry').outputs['Position'],a.inputs[0]);l(a.outputs[2],v.inputs[0]);l(v.outputs[0],r.inputs[0])
 else:
  l(n.new('ShaderNodeTexCoord').outputs['Generated'],a.inputs[0]);l(a.outputs[2],r.inputs[0])
 for i,(q,h) in enumerate(stops):
  k=e.new(q) if i else e[0];k.position=q;k.color=C(h)
 p=next(q for q in n if q.type=='BSDF_PRINCIPLED')
 for j in ['Base Color','Emission Color']:l(r.outputs[0],p.inputs[j])
 return m
hair=grad('雪银 · 冰蓝',[(0,'96e2ff'),(.15,'78baff'),(.32,'c4d6ff'),(.51,'edeaff'),(1,'fffaff')],True)
under=grad('内层',[(0,'579cef'),(.28,'86acfc'),(.63,'cccef6'),(1,'f7f4ff')],True)
skin=mat('奶桃','ffdfcc',0,.32);white=mat('眼白','fffafa',0,.45);shine=mat('星光','ffffff',0,1.6)
ink=mat('睫毛','311e31');lip=mat('笑','b34447');brow=mat('眉','916976');pink=mat('腮红','ff9789')
blue=grad('蓝金瞳',[(0,'ffcc58'),(.19,'ffe88a'),(.37,'8bdfff'),(.58,'4287db'),(.8,'293667'),(1,'16142f')],False,.55)
gold=mat('琥珀金','ffaf29',.48);navy=mat('午夜蓝','172448');orange=mat('胡萝卜','ff8126');green=mat('嫩绿','95d538');amber=mat('瞳光','ffcf57',0,.65)
pearl=grad('银丝',[(0,'9be6ff'),(.37,'e0edff'),(.65,'ffffff'),(1,'fffefe')],True,.47)
shade=grad('发丝暗线',[(0,'4988d9'),(.36,'8ea3e3'),(.6,'c4bbe0'),(1,'d3cae6')],True)
glint=mat('冰晶','aafaff',0,.95)
rose=mat('睫毛反光','804250')
alloy=mat('浅金','ffe59a',.55)
for m in [gold,alloy,orange,green,blue]:
 q=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
 q.inputs['Roughness'].default_value=.27
 q.inputs['Coat Weight'].default_value=.32
def V(x,y,d):return Vector(((x-350)/100,d/100,(350-y)/100))
def obj(name,data):
 o=b.data.objects.new(name,data);col.objects.link(o);return o
def mesh(name,vs,fs,m,sub=0):
 a=b.data.meshes.new(name);a.from_pydata(vs,[],fs);a.update();a.materials.append(m)
 for p in a.polygons:p.use_smooth=True
 o=obj(name,a)
 if sub:
  mod=o.modifiers.new('柔化','SUBSURF');mod.levels=sub;mod.render_levels=sub
 return o
def ball(name,x,y,d,w,h,z,m,angle=0):
 b.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,location=V(x,y,d))
 o=b.context.object;o.name=name;sc.collection.objects.unlink(o);col.objects.link(o);o.scale=(w/100,z/100,h/100);o.rotation_euler[1]=angle;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def smooth(P,N=6):
 P=list(map(Vector,P));out=[]
 for i in range(len(P)-1):
  a,c,d,e=P[max(0,i-1)],P[i],P[i+1],P[min(i+2,len(P)-1)]
  for j in range(N):
   t=j/N;out.append(c+.5*t*((d-a)+t*((2*a-5*c+4*d-e)+t*(3*c-a-3*d+e))))
 return out+[P[-1]]
def loft(name,rings,m,sub=1):
 n=len(rings[0]);fs=[]
 for i in range(len(rings)-1):
  for j in range(n):
   a=i*n+j;k=i*n+(j+1)%n;fs.append((a,a+n,k+n,k))
 fs.extend([tuple(range(n)),tuple(range(len(rings)*n-1,(len(rings)-1)*n-1,-1))])
 return mesh(name,sum(rings,[]),fs,m,sub)
def line(name,P,m,r=2):
 a=b.data.curves.new(name,'CURVE');a.dimensions='3D';a.bevel_depth=r/100;a.bevel_resolution=1;a.use_fill_caps=True
 s=a.splines.new('POLY');L=P if len(P)>20 else smooth(P);s.points.add(len(L)-1)
 for p,(x,y,d,w) in zip(s.points,L):p.co=(*V(x,y,d),1);p.radius=max(.01,w)
 o=obj(name,a);a.materials.append(m);return o
def lock(P,m=hair,th=.44,name='发束',s=1):
 L=smooth(P,9);R=[];strands=[[],[],[]]
 for i,(x,y,d,w) in enumerate(L):
  v=L[min(i+1,len(L)-1)]-L[max(i-1,0)];u=Vector((v[1],-v[0])).normalized();w=max(w,.1)
  R.append([V(350+s*(x-350+u.x*w*cos(t)),y+u.y*w*cos(t),d+w*th*sin(t)*(1+.045*sin(11*t+i*.03))) for t in angles])
  if m in (hair,under) and max(a[3] for a in P)>9:
   f=i/(len(L)-1)
   for k,t in enumerate([4.02,4.22,5.61]):
    t+=.1*sin(f*5)
    strands[k].append((350+s*(x-350+u.x*w*cos(t)),y+u.y*w*cos(t),d+w*th*sin(t)*(1+.045*sin(11*t+i*.03)),min(1,w/13)*sin(f*pi)**.6))
 for k,S in enumerate(strands):
  if S:line('细丝',S,shade if k!=1 else pearl,[.88,1.13,.63][k])
 if s<0:R=[r[::-1] for r in R]
 return loft(name,R,m)
angles=[i*pi/24 for i in range(48)]
group('01   脸型')
profile=[(159,1,0,1),(196,122,0,117),(280,176,0,159),(375,184,-2,171),(438,174,-6,169),(480,157,-14,157),(510,123,-32,132),(534,77,-62,92),(549,32,-96,44),(553,1,-98,1)]
def power(x):return math.copysign(abs(x)**.78,x)
face=loft('脸',[[V(350+w*power(cos(t)),y,d+h*power(sin(t))-max(0,-sin(t))**8*(10*math.exp(-((w*power(cos(t)))/13)**2-((y-467)/12)**2)+4*math.exp(-((w*power(cos(t)))/36)**2-((y-496)/19)**2))) for t in [j*pi/48 for j in range(96)]] for y,w,d,h in smooth(profile,7)],skin,2)
for s in [-1,1]:
 ball('耳朵',350+s*172,451,-24,26,38,20,skin)
 ball('耳廓',350+s*180,453,-41,11,21,5,pink)

nodes=skin.node_tree.nodes; link=skin.node_tree.links.new
shader=next(q for q in nodes if q.type=='BSDF_PRINCIPLED')
pos=nodes.new('ShaderNodeNewGeometry').outputs['Position']
fold=nodes.new('ShaderNodeVectorMath');fold.operation='ABSOLUTE';link(pos,fold.inputs[0])
dist=nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE';link(fold.outputs[0],dist.inputs[0]);dist.inputs[1].default_value=(1.03,1.47,1.35)
ramp=nodes.new('ShaderNodeValToRGB');link(dist.outputs['Value'],ramp.inputs[0])
ramp.color_ramp.elements[0].color=C('ff988e');ramp.color_ramp.elements[1].color=C('ffe1d1');ramp.color_ramp.elements[1].position=.45
for k in ['Base Color','Emission Color']:link(ramp.outputs[0],shader.inputs[k])
b.context.view_layer.update()
surf=face.evaluated_get(b.context.evaluated_depsgraph_get())
def front(x,y):
 hit,point,_,_=surf.ray_cast(V(x,y,-300),Vector((0,1,0)))
 return point.y*100 if hit else -120
group('02   表情')
for s in [-1,1]:
 def X(u):return 350+s*u
 def depth(u):return -178+.0032*u*u
 def stroke(P,m,r,off=0):line('线条',[(X(u),y,front(X(u),y)+off*.43-1,w) for u,y,w in P],m,r)
 def eye(name,u,y,z,w,h,t,m):
  o=ball(name,X(u),y,depth(u)+z,w,h,t,m);o.rotation_euler[2]=s*.46
  o.data.transform(o.matrix_basis);
  from mathutils import Matrix
  o.matrix_basis=Matrix.Identity(4)
  for v in o.data.vertices:
   x=350+100*v.co.x;yy=350-100*v.co.z
   v.co.y=(front(x,yy)+.39*(100*v.co.y-depth(abs(x-350)))-1)/100
  return o
 eye('眼白',78,440,-1,57,41,16,white)
 eye('虹膜边缘',74,440,-14,37,40,7,navy)
 eye('虹膜',74,441,-17,35,39,7,blue)
 eye('瞳孔',74,433,-24,10,17,2,navy)
 eye('金瞳',74,435,-26,5,10,2,amber)
 eye('晨光',74,470,-24,16,9,1,amber)
 for u,y,r in [(74-s*12,420,6.6),(74-s*19,432,2.4),(74+s*21,455,3.4),(74+s*15,462,1.6)]:
  eye('高光',u,y,-28,r,r,2,shine)
 for j in range(17):
  a=j*2*pi/17
  u=74+24*cos(a);y=441+29*sin(a)
  stroke([(u-3*cos(a),y-4*sin(a),.02),(u,y,1),(u+4*cos(a),y+5*sin(a),.02)],glint if j%3 else amber,.84,-23)
 stroke([(51,455,.05),(60,449,.85),(74,447,1),(88,449,.85),(97,455,.05)],glint,.82,-24)
 for u,y in [(54,441),(88,415),(83,461)]:
  eye('星芒',u,y,-30,1,3.4,1,shine);eye('星芒',u,y,-30,3,1,1,shine)
 stroke([(49,402,.02),(70,395,1),(97,397,.03)],rose,1.4,-39)
 stroke([(113,466,.05),(120,466,.9),(124,464,.01)],brow,1.25,-7)
 stroke([(112,413,.7),(130,410,.8),(139,404,.01)],ink,2.5,-25)
 stroke([(95,486,.01),(98,485,1),(101,485,.01)],shine,1,-4)
 stroke([(25,432,.03),(41,411,.68),(71,400,1),(100,403,1.24),(124,418,1.16),(144,414,.02)],ink,6.4,-24)
 stroke([(111,411,.7),(126,427,1),(126,446,.65),(117,459,.04)],ink,5,-20)
 for u,y in [(91,403),(110,409)]:stroke([(u,y,1),(u+12,y-12,.02)],ink,3,-27)
 stroke([(37,402,.01),(61,391,1),(91,392,.01)],brow,1.4,-8)
 stroke([(36,356,.03),(75,346,1),(107,355,.02)],brow,2.5,-4)
 stroke([(96,478,.05),(108,474,1),(115,469,.01)],lip,1.4,-8)
 for u in [100,108,116]:stroke([(u+2,484,.1),(u,487,1),(u-2,490,.1)],pink,1.5,-1)
line('微笑',[(x,y,front(x,y)-1,r) for x,y,r in [(329,501,.1),(339,506,1),(350,507,.62),(361,506,1),(371,501,.1)]],lip,1.8)
group('03   后发')
ball('发顶',350,324,16,212,213,199,hair)
ball('后发',350,380,86,210,190,134,under)
def curl(P,m,th):
 rings=[];traces=[[],[],[]]
 path=smooth(P,8)
 for i,(a,y,r,w) in enumerate(path):
  w=max(w,.12);a*=s
  ux,uz=sin(a),cos(a)
  def point(t):
   h=r+th*w*sin(t)*(1+.065*sin(10*t+.05*i))
   return 350+h*ux+w*cos(t)*uz,y,22+h*uz-w*cos(t)*ux
  rings.append([V(*point(-t)) for t in angles])
  for k,t in enumerate([.69,.86,2.25]):
   traces[k].append((*point(t+.1*sin(i*.1)),sin(pi*i/(len(path)-1))**.5))
 loft('卷发',rings,m)
 for k,T in enumerate(traces):line('发丝',T,pearl if k==1 else shade,[.85,1.15,.7][k])
for s in [-1,1]:
 for i in range(7):
  a=.11+i*.24;h=sin(4*i+s)
  curl([(a,124,32,3),(a+.08,190,143,39),(a+.1,320,202,54),(a,450,206,47),(a-.04,525,186+8*h,38),(a+.15,569+15*h,144,23),(a+.34,587+16*h,121,.2)],under,.77 if i<5 else .56)
 for i in range(6):
  a=.17+i*.263;h=cos(i*4+s)
  curl([(a,120,30,2),(a+.14,181,143,34),(a+.18,305,219,52),(a+.12,413+15*h,228,52),(a-.04,492+14*h,215,34),(a-.23,537+20*h,194,17),(a-.38,548+20*h,168,.1)],hair,.48)
  curl([(a,310,215,1),(a+.18,395,251,6),(a+.24,470,251,10),(a+.16,525,225,7),(a-.07,554+18*h,189,.1)],hair,.51)
 for i in range(4):
  a=.12+i*.34
  curl([(a,116,22,1),(a+.09,164,132,31),(a+.15,254,216,48),(a+.13,344,246,47),(a-.02,410,254,31),(a-.26,464-16*i,245,11),(a-.42,472-16*i,233,.1)],hair,.39)
 for j,P in enumerate([
 [(446,165,12,4),(516,241,9,35),(561,375,10,48),(615,488,11,28),(627,541,6,9),(608,576,1,.1)],
 [(458,193,-35,3),(526,296,-46,37),(550,442,-40,52),(560,544,-24,34),(546,585,-20,14),(521,606,-14,.1)],
 [(480,277,-69,3),(529,396,-72,40),(540,494,-74,36),(505,571,-70,26),(453,592,-65,.1)],
 [(487,329,-67,3),(512,435,-91,39),(488,525,-90,29),(441,558,-72,.1)],
 [(493,218,-65,1),(545,328,-60,20),(575,439,-65,32),(579,502,-71,20),(550,550,-75,.1)],
 [(521,270,0,1),(592,364,-12,6),(667,445,-4,4),(638,477,2,.2)],
 [(564,338,20,1),(615,438,5,8),(666,504,-3,6),(647,550,-9,4),(610,557,-13,.1)],
 [(506,396,-72,1),(519,528,-88,10),(506,573,-86,6),(468,610,-82,.1)]
 ]):lock(P,under if j in [1,3,6] else hair,.63,s=s)
group('04   刘海')
for s in [-1,1]:
 for P in [
 [(350,137,-97,2),(408,143,-95,27),(490,219,-107,46),(540,333,-105,42),(549,443,-112,24),(528,508,-111,.1)],
 [(350,147,-109,1),(435,171,-129,28),(489,272,-147,49),(518,386,-147,40),(501,466,-142,24),(453,499,-142,.1)],
 [(353,144,-113,3),(410,161,-141,26),(450,228,-177,43),(466,316,-184,37),(487,395,-169,.1)],
 [(353,154,-137,2),(389,186,-176,31),(418,282,-191,31),(440,348,-188,13),(459,376,-188,.1)],
 [(446,167,-107,.1),(500,226,-113,22),(557,303,-109,18),(602,329,-88,10),(656,322,-58,.1)],
 [(474,235,-141,1),(520,323,-153,16),(533,422,-150,19),(508,489,-147,12),(461,523,-132,.1)]
 ]:lock(P,s=s)
lock([(347,153,-138,2),(378,199,-182,26),(391,287,-205,34),(388,365,-205,16),(368,426,-199,.1)])
lock([(351,147,-137,3),(334,183,-186,31),(325,268,-211,45),(338,356,-217,36),(356,400,-209,16),(381,421,-202,.1)])
lock([(355,154,-147,1),(333,208,-205,11),(314,298,-230,14),(314,368,-219,10),(339,423,-202,.1)])
lock([(352,151,-134,1),(366,201,-201,13),(365,292,-233,17),(378,363,-225,9),(364,418,-212,.1)])
lock([(350,140,-91,1),(368,71,-79,20),(318,31,-60,16),(252,39,-64,10),(216,86,-76,7),(235,108,-84,.1)],hair,.8,'呆毛')
for s in [-1,1]:
 for path in [
 [(361,149,-131,1),(421,188,-169,7),(459,282,-204,9),(447,353,-205,4),(431,381,-190,.1)],
 [(407,165,-155,.1),(478,237,-160,6),(513,328,-168,9),(505,414,-167,6),(476,465,-163,.1)],
 [(524,347,-142,.2),(550,427,-123,12),(536,492,-124,10),(485,535,-127,.1)],
 [(500,434,-121,.1),(506,500,-116,9),(473,540,-108,7),(424,547,-99,.1)],
 [(561,390,-75,.1),(600,458,-72,7),(618,530,-71,6),(596,578,-69,3),(567,582,-61,.1)]]:
  lock(path,hair,.6,s=s)
line('翘发',[(348,145,-92,.1),(386,72,-78,2),(346,31,-68,1.4),(289,27,-65,.05)],pearl,1.25)
group('05   萝卜与齿轮')
lock([(465,266,-217,3),(456,277,-220,20),(449,311,-222,14),(440,340,-221,2)],orange,.84,'萝卜')
line('糖霜',[(445,287,-234,.05),(448,280,-236,1),(454,278,-237,.06)],shine,1.9)
for i in [-1,0,1]:ball('叶子',462+13*i,256-abs(i)*-4,-222,7,19-abs(i)*5,6,green,i*.75)
for x,y in [(464,293),(449,311)]:line('纹路',[(x-5,y,-237,.1),(x,y+2,-238,1),(x+5,y+4,-237,.1)],lip,1.3)
def plate(name,P,d,m,bevel=2):
 n=len(P);o=mesh(name,[V(x,y,z) for z in [d,d+7] for x,y in P],[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
 for p in o.data.polygons:p.use_smooth=False
 mod=o.modifiers.new('圆角','BEVEL');mod.width=bevel/100;mod.segments=3
for i in [0,1]:
 x=517+24*i;y=425-63*i;u=24+32*i
 for w,m,d in [(24,navy,-177),(10,gold,-185)]:
  plate('缎带',[(x-w,269),(x-w+u,y),(x+u,y-11),(x+w+u,y-16),(x+w,269)],d+i*18,m)
def ring(r,t,d,m):
 b.ops.mesh.primitive_torus_add(major_radius=r/100,minor_radius=t/100,major_segments=64,location=V(535,261,d),rotation=(pi/2,0,0));o=b.context.object;sc.collection.objects.unlink(o);col.objects.link(o);o.data.materials.append(m)
ball('珐琅',535,261,-171,51,51,19,navy)
ring(43,4,-187,gold);ring(15,4,-192,gold)
ball('轴心',535,261,-191,6,6,4,gold)
for i in range(10):
 a=i*pi/5+.15
 plate('轮齿',[(535+x*cos(a)-y*sin(a),261+x*sin(a)+y*cos(a)) for x,y in [(40,-7),(40,7),(55,6),(55,-6)]],-189,gold)
 if not i%2:ball('金钉',535+31*cos(a),261+31*sin(a),-190,3,3,3,gold)
ring(37,1,-189,alloy);ring(48,1.5,-181,gold);ring(10,1,-192,alloy)
for i in range(10):
 a=i*pi/5+.15
 line('刻度',[(535+r*cos(a),261+r*sin(a),-191,q) for r,q in [(21,.7),(26,1),(33,.75)]],alloy if i%2 else gold,1.8 if i%2 else 3.1)
for i in range(2):
 x=517+24*i;y=425-63*i;u=24+32*i
 for k in [-1,1]:
  line('金边',[(x+17*k,280,-179+i*18,1),(x+u+17*k,y-15,-179+i*18,1)],alloy,.9)
 for r in [0,8]:
  ball('缎带铆钉',x+u-5-r*.22,y-22-r,-187+i*18,2.1,2.1,1,alloy)
from mathutils import Matrix
b.context.view_layer.update()
pivot=V(535,261,-171)
for o in col.objects:
 if o.name.startswith(('叶子','萝卜','纹路','糖霜')):continue
 o.matrix_world=Matrix.Translation(pivot)@Matrix.Rotation(.39,4,'Z')@Matrix.Translation(-pivot)@o.matrix_world

group('06   摄影棚')
sc.world=b.data.worlds.new('天空');sc.world.color=(.68,.71,.84)
def aim(o):o.rotation_euler=(Vector((0,0,.29))-o.location).to_track_quat('-Z','Y').to_euler()
for xyz,p,size in [((-4,-6,6),740,5),((4,-6,0),370,4),((3,4,5),750,4)]:
 a=b.data.lights.new('柔光','AREA');a.energy=p;a.shape='DISK';a.size=size;o=obj('柔光箱',a);o.location=xyz;aim(o)
cam=obj('相机',b.data.cameras.new('相机'));sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=7.35
sc.render.use_persistent_data=True;sc.render.engine='CYCLES';sc.cycles.samples=int(os.environ.get('SAMPLES',32));sc.cycles.use_adaptive_sampling=False;sc.view_layers[0].cycles.use_denoising=True;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
sc.render.film_transparent=True;sc.view_settings.exposure=.18;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_x=sc.render.resolution_y=int(os.environ.get('SIZE',1200))
for i,a in enumerate([0,.62,1.57,3.14159]):
 cam.location=(12*sin(a),-12*cos(a),.6);aim(cam)
 if i==0:
  b.ops.object.select_all(action='DESELECT')
  for area in b.context.screen.areas:
   if area.type=='VIEW_3D':
    area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False;area.spaces.active.shading.color_type='MATERIAL'
  b.context.preferences.filepaths.save_version=0
  b.ops.wm.save_as_mainfile(filepath=D+'/Susu.blend')
 sc.render.filepath=D+'/'+['正面','斜侧','侧面','背面'][i]+'.png'
 b.ops.render.render(write_still=True)

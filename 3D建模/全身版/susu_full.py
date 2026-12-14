import bpy as b, os, math
from math import sin,cos,pi,sqrt
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__))
b.ops.wm.open_mainfile(filepath=D+'/../精修版/Susu.blend')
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
 # Radial caps avoid expensive subdivision of large n-gons.
 vs=sum(rings,[])
 for offset,step in [(0,1),(len(vs)-1,-1)]:
  center=len(vs)
  vs.append(sum((vs[offset+j*step] for j in range(n)),Vector())/n)
  fs.extend((center,offset+j*step,offset+((j+1)%n)*step) for j in range(n))
 return mesh(name,vs,fs,m,sub)
def line(name,P,m,r=2):
 a=b.data.curves.new(name,'CURVE');a.dimensions='3D';a.bevel_depth=r/100;a.bevel_resolution=1;a.use_fill_caps=True
 s=a.splines.new('POLY');L=P if len(P)>20 else smooth(P);s.points.add(len(L)-1)
 for p,(x,y,d,w) in zip(s.points,L):p.co=(*V(x,y,d),1);p.radius=max(.01,w)
 o=obj(name,a);a.materials.append(m);return o
nav=mat('藏青呢','263158');dark=mat('墨蓝皮革','131d39');mid=mat('靛蓝','394979')
milk=mat('月白','faf8ff');ice=mat('云纹','80baff');trim=mat('金线','ffb434',.39);skin=mat('肤色','ffdfcf',0,.38)
blue=mat('蓝晶','36ceff',.22,.42);rose=mat('粉晶','ff759b',.19,.5)
def pt(x,y,z):return V(x+350,y+530,z)
def dot(n,x,y,z,w,h,t,m,a=0):return ball(n,x+350,y+530,z,w,h,t,m,a)
def cord(P,m,r=2,n='滚边'):
 line(n,[(x+350,y+530,z+0,1) for x,y,z in P],m,r)
def tube(n,P,m,s=1,angle=0,N=64):
 rings=[]
 for x,y,z,w,h in P:
  rings.append([pt(s*(x+w*cos(i*2*pi/N)*cos(angle)),y-w*cos(i*2*pi/N)*sin(angle),z+h*sin(i*2*pi/N)) for i in range(N)][::s])
 return loft(n,rings,m)
def band(n,x,y,z,w,h,t,m,s=1,a=0):
 tube(n,[(x+q*sin(a),y+q*cos(a),z,w*k,h*k) for q,k in [(-t/2,.96),(-t*.47,1),(t*.47,1),(t/2,.96)]],m,s,a)
def panel(n,P,m,th=5,bv=2):
 l=len(P);o=mesh(n,[pt(x,y,z+k) for k in [0,th] for x,y,z in P],[tuple(range(l)),tuple(reversed(range(l,l*2)))]+[(i,(i+1)%l,l+(i+1)%l,l+i) for i in range(l)],m)
 for q in o.data.polygons:q.use_smooth=False
 mod=o.modifiers.new('滚圆','BEVEL');mod.width=bv/100;mod.segments=3
def buckle(x,y,z,w,h):
 cord([(x+w*u,y+h*v,z) for u,v in [(-1,0),(-1,-.9),(-.8,-1),(.8,-1),(1,-.9),(1,.9),(.8,1),(-.8,1),(-1,.9),(-1,0)]],trim,3,'搭扣')
 dot('扣针',x,y,z-2,4,4,3,trim)
def jewel(x,y,z,r):
 p=[pt(x+r*sin(t*pi/4)*(1 if t%2==0 else .74),y-r*cos(t*pi/4)*(1 if t%2==0 else .74),z) for t in range(8)]
 o=mesh('棱镜',p+[pt(x,y,z-r*.58),pt(x,y,z+9)],[(i,(i+1)%8,k) for k in [8,9] for i in range(8)],blue)
 for m in [rose,mat('水晶','99ffff',.2,.4),mat('紫晶','9963ff',.25,.4)]:o.data.materials.append(m)
 for i,q in enumerate(o.data.polygons):q.use_smooth=False;q.material_index=[1,2,0,2,0,3,2,1][i%8]
 for a in [-1,1]:
  for c in [-1,1]:cord([(x+a*r,y,z),(x,y+c*r,z)],trim,3)
group('07  素体 · 颈与腿')
tube('颈',[(0,0,-23,36,38),(0,85,-16,37,35),(0,98,-9,67,53)],skin)
for s in [-1,1]:
 tube('腿',[(69,385,0,56,62),(70,474,0,66,65),(69,553,-4,55,53),(70,614,-8,49,51),(73,640,-8,48,48),(90,684,0,53,51),(100,729,6,54,55),(101,808,7,45,43),(102,880,0,39,39)],skin,s)
 tube('短袜',[(99,738,6,55,56),(100,749,6,56,57),(103,811,6,46,47),(102,889,0,42,42)],milk,s)
 for y,w,m in [(745,56,milk),(763,55,trim),(777,53,ice)]:band('袜口',101,y,6,w,w+1,7,m,s)
group('08  百褶裙')
# Pleats and woven trim share vertices so the gold never clips through the hem.
def skirt(n,rows,m):
 rings=[]
 for y,w,h,k in rows:
  ring=[]
  for i in range(240):
   a=i*pi/120;f=cos(20*a);r=k*(7*f-3*cos(40*a)+4*sin(20*a)+1.5*sin(4*a))
   ring.append(pt((w+r)*sin(a),y+(1-cos(a))*19*k+2*k*f,-(h+r)*cos(a)))
  rings.append(ring)
 o=loft(n,rings,m,0)
 o.data.materials.append(trim);o.data.materials.append(mid)
 for q in o.data.polygons:
  row,i=divmod(q.index,240)
  if row>=len(rows)-1:continue
  if m==nav:
   if rows[row][0] in (444,459):q.material_index=1
   elif i%12 in (1,2,3,4):q.material_index=2
skirt('内衬',[(427,162,120,.7),(496,206,147,1),(508,206,147,1),(510,198,143,1)],milk)
skirt('裙褶',[(275,113,86,.25),(310,117,93,.35)]+[(y,189+.54*(y-432),142+.32*(y-432),.95) for y in (432,439,444,447,454,459,470,476,484,488)]+[(489,214,155,1)],nav)
group('09  短外套与衬衫')
tube('白衬衣',[(0,48,0,56,55),(0,77,0,130,73),(0,128,0,151,91),(0,235,0,111,82),(0,284,0,108,84),(0,316,0,117,86)],milk)
band('腰带',0,282,0,121,94,38,dark)
buckle(0,281,-96,22,16)
for y in [182,212,242]:dot('纽扣',0,y,-88,4,4,4,trim)
for s in [-1,1]:
 def mirror(P):return [(s*x,y,z) for x,y,z in P]
 def patch(n,P,m,t=5):panel(n,mirror(P),m,t)
 def edge(P,m=trim,r=3):cord(mirror(P),m,r)
 rows=[(57,90,73,.68),(83,151,95,.43),(125,163,106,.34),(193,154,108,.38),(263,157,104,.43),(312,179,115,.47),(382,204,137,.51),(390,206,138,.52)]
 def coat(row,f):
  y,w,h,a=row;t=a+f*(pi-a)
  crease=4*sin(13*t+.025*y)*sin(pi*f)*sin(pi*(y-57)/333)
  return ((w+crease)*sin(t),y-65*f*f,-(h+crease)*cos(t))
 rings=[]
 for row in rows:
  R=[coat(row,i/50) for i in range(51)]
  rings.append([pt(s*x,y,z) for x,y,z in R+[(x*.94,y,z*.93) for x,y,z in R[::-1]]][::s])
 loft('燕尾外套',rings,milk)
 edge([coat(q,0) for q in rows],trim,5)
 edge([coat(rows[-1],i/40) for i in range(41)],trim,3)
 patch('翻领',[(36,45,-69),(83,49,-62),(139,112,-80),(50,179,-116),(24,119,-110)],nav,12)
 edge([(82,51,-68),(127,109,-91),(48,176,-119)],trim,3)
 patch('领尖',[(3,71,-99),(47,36,-70),(72,75,-108),(62,127,-128)],milk,10)
 edge([(54,182,-111),(67,258,-100),(88,322,-108),(114,373,-118)],milk,1.5)
 edge([(37,82,-110),(58,100,-122),(61,122,-129)],ice,1.6)
 patch('腰侧襻',[(108,242,-88),(153,256,-58),(174,317,-56),(122,307,-93)],nav)
 edge([(110,247,-91),(122,307,-96)])
 patch('飘带',[(153,314,-53),(176,323,-48),(282,592,-76),(224,619,-91)],nav,9)
 edge([(176,323,-52),(282,592,-79)],trim,5)
 edge([(154,326,-57),(224,617,-95)],trim,3)
 dot('装饰扣',s*246,574,-92,9,11,4,trim)
 dot('装饰扣芯',s*246,574,-97,4,6,2,nav)
 patch('领结',[(0,98,-135),(64,146,-133),(73,173,-144),(42,171,-147)],nav,12)
 patch('领带',[(0,105,-136),(24,132,-145),(51,209,-134),(18,222,-141)],dark,9)
 edge([(15,123,-148),(29,164,-148),(42,206,-143)],mid,2)
 edge([(212,542,-96),(239,539,-90),(264,528,-84)],trim,2.4)
 dot('领章',s*102,117,-103,6,6,4,trim)
 edge([(49,207,-138),(18,219,-145)],trim,3)
jewel(0,110,-138,34)
buckle(110,317,-98,11,13)
for j in range(6):
 x=110+j*2.6;y=331+j*9;z=-105-j*3
 cord([(x+(3 if j%2 else 6)*cos(a*pi/8),y+8*sin(a*pi/8),z+3*cos(a*pi/8)) for a in range(17)],trim,1.8,'挂链')
buckle(124,384,-119,10,9)
jewel(124,437,-132,43)
def waist(a,y,r=0):
 return ((209+r)*sin(a),y,(143+r)*cos(a))
loft('后腰带',[[pt(*waist(a*pi/150,y,r)) for a in range(-66,67)] for y,r in [(283,-5),(283,2),(285,3),(319,3),(321,2),(321,-5)]],milk)
for y in [285,319]:cord([waist(i*pi/150,y,3) for i in range(-66,67)],trim,2)
for s in [-1,1]:
 panel('背扣带',[(s*x,y,z) for x,y,z in [(83,271,139),(104,271,132),(109,346,132),(95,357,138),(82,346,141)]],dark,8)
 buckle(s*95,331,146,13,15)
 dot('铆钉',s*94,292,145,5,5,4,trim)
 cord([(s*154,220,63),(s*112,243,102),(s*52,269,132),(0,290,145)],trim,4)
 for y in [214,257,370]:dot('金扣',s*(70 if y<300 else 100),y,-105 if y<300 else -121,4,5,4,trim)
group('10  宽袖与手')
for s in [-1,1]:
 a=.64
 def arm(t,u=0,z=0,a=.64):return (s*(127+t*sin(a)+u*cos(a)),122+t*cos(a)-u*sin(a),z)
 def sleeve(t,w,h,l,m,n):
  x,y,z=arm(t);band(n,abs(x),y,z,w,h,l,m,s,a)
 rings=[]
 for t,w,h,f in [(-46,9,12,0),(-38,51,58,0),(9,67,76,0),(90,61,67,1),(129,59,66,4),(154,64,70,6),(168,60,65,4),(182,81,88,6),(198,78,85,5),(223,86,94,3),(260,94,100,1),(280,97,103,0),(316,91,96,0),(319,88,94,0)]:
  R=[]
  for j in range(72):
   q=j*pi/36;r=f*(sin(6*q+.019*t)+.38*cos(11*q))
   R.append(pt(*arm(t+f*1.6*sin(3*q),(w+r)*cos(q),(h+r)*sin(q))))
  rings.append(R[::s])
 loft('宽袖',rings,milk)
 sleeve(8,65,73,44,nav,'肩章');sleeve(30,65,72,6,trim,'肩线')
 sleeve(86,69,77,27,nav,'臂带')
 panel('袖饰',[arm(t,u,z) for t,u,z in [(7,18,-74),(9,46,-61),(180,55,-65),(177,21,-78)]],mid)
 cord([arm(t,41,-75) for t in [10,96,174]],trim,3)
 x,y,z=arm(88,30,-80);buckle(x,y,z,11,12)
 sleeve(319,96,100,51,nav,'袖口');sleeve(293,96,102,9,trim,'袖口金边')
 for u in [-44,0,44]:
  P=[]
  for j in range(30):
   t=j*.28;r=(21-j*.64)*(1 if u==0 else .74)
   v=u+r*cos(t);P.append(arm(264+r*sin(t),v,-99*sqrt(1-(v/95)**2)-2))
  cord(P,ice,3.7,'祥云')
 x,y,z=arm(311,57,-84);buckle(x,y,z,11,14)
 for sign in [-1,1]:
  cord([arm(273+6*cos(j*pi/5),sign*(j*5),-103*sqrt(1-(j*5/96)**2)) for j in range(14)],ice,2.2,'云尾')
 cord([arm(337,95*cos(q*pi/24),101*sin(q*pi/24)) for q in range(49)],mid,1.4,'袖口缝线')
 # Palm, four tapered fingers and a separately opposed thumb.
 palm=[(308,25,22),(341,25,19),(357,34,20),(374,36,18),(386,30,12),(390,19,8)]
 loft('手掌',[[pt(*arm(t,w*cos(j*pi/16),-11+h*sin(j*pi/16))) for j in range(32)][::s] for t,w,h in palm],skin)
 for j,(u,l,spread) in enumerate([(-25,31,-10),(-9,42,-6),(8,47,2),(24,42,12),(25,36,29)]):
  thumb=j==4;t0=352 if thumb else 374
  R=[]
  for f,r in [(0,10),(.28,10),(.53,9),(.8,8),(.93,6.8),(1,3),(1.01,.3)]:
   t=t0+l*f;v=u+spread*f
   z=-11-(16*f if thumb else 7*f*f)
   R.append([pt(*arm(t-r*spread/l*cos(q*pi/10),v+r*cos(q*pi/10),z+r*.91*sin(q*pi/10))) for q in range(20)][::s])
  loft('拇指' if thumb else '手指',R,skin)
group('11  高帮鞋')
for s in [-1,1]:
 def boot(n,rows,m):tube(n,[(102,y,z,w,h) for y,z,w,h in rows],m,s)
 boot('鞋底',[(976,-48,73,137),(981,-48,78,144),(1021,-47,80,145),(1033,-47,76,141),(1034,-47,71,137)],dark)
 boot('金色夹层',[(971,-47,75,138),(979,-47,80,146),(1005,-47,81,146),(1009,-47,80,144)],trim)
 boot('鞋身',[(808,3,61,72),(820,3,72,80),(865,3,66,76),(914,-4,58,82),(947,-34,71,114),(978,-44,76,133),(986,-45,74,138)],nav)
 boot('鞋帮',[(806,3,69,78),(811,3,73,81),(849,3,71,82),(856,3,66,76)],mid)
 boot('鞋头',[(915,-94,29,46),(928,-92,62,81),(962,-84,76,109),(986,-77,74,117),(988,-77,72,114)],milk)
 boot('搭带',[(857,2,68,79),(863,2,71,84),(886,2,70,86),(893,2,66,82)],milk)
 buckle(s*102,870,-98,29,11)
 for k in [-1,1]:
  dot('鞋扣',s*(102+64*k),884,-34,11,21,21,trim)
  dot('鞋钉',s*(102+41*k),966,-172,5,7,5,trim)
  dot('鞋扣芯',s*(102+72*k),884,-35,6,13,14,mid)
  eyelets=[(884,-91),(901,-115),(917,-141),(929,-163)]
  for j,(y,z) in enumerate(eyelets):
   dot('鞋眼',s*(102+k*31),y,z,6,6,5,trim)
   if j:
    y0,z0=eyelets[j-1]
    cord([(s*(102+k*31),y0,z0-2),(s*102,(y+y0)/2,(z+z0)/2-9-2*k),(s*(102-k*31),y,z-2)],milk,3,'鞋带')
  cord([(s*(102+k*55),915,-58),(s*(102+k*64),941,-109),(s*(102+k*48),967,-169)],mid,2,'侧拼线')
  for j in range(6):
   z=-142+40*j
   dot('鞋底齿',s*(102+k*55*sqrt(1-((z+47)/145)**2)),1024,z,19,11,16,dark)
 boot('鞋舌',[(868,-68,34,14),(886,-74,42,20),(903,-98,44,22),(921,-134,41,19),(932,-152,38,16),(943,-160,29,12)],nav)
 panel('防撞片',[(s*(102+u),y,-194) for u,y in [(-44,1030),(-24,994),(24,994),(44,1030)]],nav,17)
 cord([(s*76,1027,-197),(s*88,1014,-197),(s*116,1014,-197),(s*128,1027,-197)],trim,4)
 for y in [853,902]:
  cord([(s*(102+66*cos(i*pi/32)),y+5*sin(i*pi/32),2+78*sin(i*pi/32)) for i in range(33)],trim,2)
 buckle(s*102,878,89,22,14)
group('12  后领 · 肩袖 · 内衬')
silk=mat('冰蓝衬布','b0cefa');pale=mat('浅金绣线','ffe590',.28)
# Low yoke follows the back of the cropped jacket.
for s in [-1,1]:
 def back(t,v):
  a=t*1.22
  return s*151*sin(a),82+23*t+v*(75-57*t),116*cos(a)+3
 R=[]
 for v in [0,.05,.46,.95,1]:
  P=[back(j/30,v) for j in range(31)]
  R.append([pt(x,y,z) for x,y,z in P+[(x*.95,y,z*.94) for x,y,z in P[::-1]]][::s])
 loft('后翻领',R,nav)
 for v,m,r in [(1,trim,3),(.83,silk,1.6)]:
  cord([back(j/30,v) for j in range(31)],m,r,'领缘')
 cord([(s*119,128,73),(s*95,175,90),(s*90,210,97),(s*107,246,104)],silk,1.5,'背省')
 # Curved sash with lining, rivets and stitching on its reverse.
 cord([(s*167,325,-46),(s*198,402,-54),(s*246,537,-67),(s*270,590,-71)],trim,2,'飘带背边')
 cord([(s*158,329,-44),(s*188,455,-65),(s*231,607,-82)],mid,2,'飘带内缝')
 dot('飘带尾扣',s*246,574,-77,10,11,3,trim)
 dot('尾扣内芯',s*246,574,-73,5,5,2,nav)
 def surf(t,a,r,h):return arm(t,r*cos(a),h*sin(a))
 for u in [-42,0,42]:
  P=[]
  for j in range(35):
   q=j*.245;r=(20-.53*j)*(1 if u==0 else .71)
   v=u+r*cos(q)
   P.append(arm(264+r*sin(q),v,102*sqrt(1-(v/95)**2)))
  cord(P,ice,3.5,'袖背祥云')
 for a0 in [0,pi]:
  cord([surf(274+5*cos(q*.63),a0+q*.045,96,104) for q in range(-20,21)],ice,2,'云纹接边')
 for q in [0,pi]:
  cord([surf(t,q,r,h) for t,r,h in [(40,64,73),(88,67,72),(145,66,70),(190,83,89),(230,90,98),(285,98,103)]],silk,1.8,'袖侧缝')
 for q in [0,.24,-.24]:
  cord([surf(t,q,98,102) for t in (295,311,328,341)],trim if q else mid,2,'袖侧袢')
 for sign in [-1,1]:
  cord([arm(180,u,sign*sqrt(max(0,84**2-u**2))) for u in [22,32,42,52]],trim,2,'袖章收边')
 panel('背肩带',[arm(t,u,z) for t,u,z in [(10,18,74),(9,46,61),(180,55,65),(177,21,78)]],mid)
 cord([arm(t,41,76) for t in (15,95,174)],trim,2.5)
 x,y,z=arm(88,30,81);buckle(x,y,z,11,12)
 # Dark inset inside the open cuff.
 x,y,z=arm(343)
 band('袖里',abs(x),y,z,87,91,5,dark,s,.64)
 cord([arm(346,85*cos(j*pi/32),90*sin(j*pi/32)) for j in range(65)],mid,2.5,'袖里包边')
group('13  靴后跟与鞋底')
for s in [-1,1]:
 def heel(t,y,r=0):
  return s*(102+(73+r)*sin(t)),y,1+(85+r)*cos(t)
 R=[]
 for v in [0,.04,.4,.96,1]:
  P=[heel(i*.04,924+v*58+13*abs(i/28)*(1-v),4) for i in range(-28,29)]
  R.append([pt(x,y,z) for x,y,z in P+[(x,y,z-8) for x,y,z in P[::-1]]][::s])
 loft('白色后跟护片',R,milk)
 cord([heel(i*.04,925+13*abs(i/28),5) for i in range(-28,29)],trim,2.6,'靴跟包边')
 for side in [-1,1]:
  cord([heel(side*.86,y,5) for y in (942,959,975)],silk,2,'后跟压线')
  for y in [944,957]:
   dot('后跟铆钉',*heel(side*.86,y,6),3,3,3,trim)
 cord([(s*102,850,77),(s*102,805,92),(s*102,789,78),(s*102,807,66),(s*102,835,71)],trim,5,'提环')
 dot('靴后扣',s*102,912,85,6,6,4,trim)
 for j in range(8):
  z=-156+j*31;w=58*sqrt(1-((z+47)/145)**2)
  for sign in [-1,1]:
   cord([(s*(102+sign*w*f),1035,z+12*f) for f in [.12,.52,1]],mid,4.5,'人字底纹')
 for k in [-1,1]:
  dot('外侧搭扣',s*(102+66*k),883,-37,12,22,23,trim)
  dot('外侧珐琅',s*(102+76*k),883,-37,5,15,16,nav)
  dot('旋钮',s*(102+81*k),883,-37,3,6,6,pale)
group('14  发饰背夹与发尾')
for s in [-1,1]:
 for j in range(3):
  a=.3+j*.48
  P=[]
  for i in range(26):
   f=i/25;t=a+.27*sin(f*4+j*.4);r=227+32*sin(pi*f)-65*f**3
   P.append((350+s*r*sin(t),324+230*f+j*9,22+r*cos(t),.03+sin(pi*f)))
  line('后发细卷',P,b.data.materials['雪银 · 冰蓝'],2.3)
line('发卡簧片',[(476,268,-178,.6),(491,252,-177,1),(520,253,-157,1),(553,265,-147,1),(565,278,-132,.42)],trim,4)
ball('发饰托',530,260,-146,38,39,16,nav)
group('15  全身摄影')
for o in sc.objects:
 if o.type=='LIGHT':
  o.location.z-=3;o.data.size+=2;o.data.energy*=1.22
def aim(o):o.rotation_euler=(Vector((0,0,-4.38))-o.location).to_track_quat('-Z','Y').to_euler()
for xyz,p in [((-5,-7,-9),510),((4,4,-8),700)]:
 a=b.data.lights.new('补光','AREA');a.energy=p;a.shape='DISK';a.size=6;o=obj('补光',a);o.location=xyz;aim(o)
cam=sc.camera;cam.data.ortho_scale=16.85
sc.render.resolution_y=int(os.getenv('HEIGHT',1700));sc.render.resolution_x=int(sc.render.resolution_y*.61)
sc.cycles.samples=int(os.getenv('SAMPLES',40))
def camera(a):
 cam.location=(22*sin(a),-22*cos(a),-3.8);aim(cam)
def save(kind):
 camera(0)
 sc.render.filepath='//render/'+kind+'_'
 b.context.preferences.filepaths.save_version=0
 b.ops.object.select_all(action='DESELECT')
 b.ops.wm.save_as_mainfile(filepath=D+'/Susu_'+kind+'.blend',relative_remap=False)
def fast():
 sc.render.resolution_percentage=50
 sc.cycles.samples=8;sc.cycles.preview_samples=4;sc.cycles.max_bounces=2
 sc.render.use_simplify=True
 sc.render.simplify_subdivision=0;sc.render.simplify_subdivision_render=0
 for o in sc.objects:
  if o.type=='CURVE':
   o.data.bevel_resolution=0
   o.data.resolution_u=2
  for mod in o.modifiers:
   if mod.type=='SUBSURF':mod.show_viewport=False
   elif mod.type=='BEVEL':mod.segments=1
  if o.type=='MESH' and len(o.data.polygons)>900 and len(o.data.materials)==1:
   o.select_set(True);b.context.view_layer.objects.active=o
 if b.context.selected_objects:
  b.ops.object.mode_set(mode='EDIT')
  b.ops.mesh.select_all(action='SELECT')
  b.ops.mesh.decimate(ratio=.34)
  b.ops.object.mode_set(mode='OBJECT')
save('full')
fast()
save('fast')
if not os.getenv('NO_RENDER'):
 sc.render.filepath=D+'/正面_fast.png'
 b.ops.render.render(write_still=True)
 b.ops.wm.open_mainfile(filepath=D+'/Susu_full.blend')
 sc=b.context.scene;cam=sc.camera
 for name,a in zip(['正面','斜侧','侧面','背面'],[0,.64,pi/2,pi]):
  camera(a)
  sc.render.filepath=D+'/'+name+'.png'
  b.ops.render.render(write_still=True)

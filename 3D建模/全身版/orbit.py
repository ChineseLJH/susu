import bpy as b, math, os
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__))
b.ops.wm.open_mainfile(filepath=D+'/Susu_full.blend')
s=b.context.scene;c=s.camera
s.render.resolution_x=680;s.render.resolution_y=1120
s.cycles.samples=12
s.render.use_persistent_data=True
for i in range(48):
 a=i*math.pi/24
 c.location=(22*math.sin(a),-22*math.cos(a),-3.8)
 c.rotation_euler=(Vector((0,0,-4.38))-c.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=D+'/orbit/%02d.png'%i
 b.ops.render.render(write_still=True)

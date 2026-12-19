import bpy,os
from mathutils import Vector as V
c=bpy.context.scene;cam=c.camera
c.cycles.samples=16;c.cycles.device='CPU';c.render.resolution_percentage=100
c.render.film_transparent=True;c.render.image_settings.color_mode='RGBA'
for label,target,eye,scale in [('下颌',(0,-.38,-2.03),(7,-16,-5),2.85),('手腕',(3.49,-.1,-5.97),(10,-8,-9),2.57),('手掌',(3.49,-.1,-5.97),(1,-16,-3),2.19),('全身',(0,0,-4.16),(4,-22,0),16.25)]:
 if label!='全身':continue
 cam.location=V(target)+V(eye);cam.rotation_euler=(-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 c.render.resolution_x=760;c.render.resolution_y=1240 if label=='全身' else 610
 c.render.filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),'全身.png')
 bpy.ops.render.render(write_still=True)

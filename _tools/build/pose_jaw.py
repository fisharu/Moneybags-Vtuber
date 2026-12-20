
import bpy, sys, math
from mathutils import Vector
out=sys.argv[sys.argv.index('--')+1]
arm=bpy.data.objects['Armature']; ms=bpy.data.objects['Moneybags']
bpy.context.scene.render.engine='BLENDER_WORKBENCH'
sh=bpy.context.scene.display.shading; sh.light='FLAT'; sh.color_type='TEXTURE'
bpy.context.scene.render.resolution_x=600; bpy.context.scene.render.resolution_y=600
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=0.7
cam.location=(0,-3,1.13); cam.rotation_euler=(math.radians(90),0,0)
for name,ang in (('closed',0),('open',-30)):
    arm.pose.bones['jaw'].rotation_mode='XYZ'; arm.pose.bones['jaw'].rotation_euler=(math.radians(-ang),0,0)
    bpy.context.view_layer.update()
    bpy.context.scene.render.filepath=out+'_'+name+'.png'; bpy.ops.render.render(write_still=True)
cam.location=(-3,0,1.13); cam.rotation_euler=(math.radians(90),0,math.radians(-90))
bpy.context.scene.render.filepath=out+'_side_open.png'; bpy.ops.render.render(write_still=True)

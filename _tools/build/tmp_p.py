
import bpy, sys, math
out=sys.argv[sys.argv.index('--')+1]
arm=bpy.data.objects['Armature']
bpy.context.scene.render.engine='BLENDER_WORKBENCH'
sh=bpy.context.scene.display.shading; sh.light='FLAT'; sh.color_type='TEXTURE'
bpy.context.scene.render.resolution_x=500; bpy.context.scene.render.resolution_y=500
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=0.4
cam.location=(0,-3,1.12); cam.rotation_euler=(math.radians(90),0,0)
pb=arm.pose.bones['jaw']; pb.rotation_mode='XYZ'
for name,ang in (('c0',0),('c32',32)):
    pb.rotation_euler=(math.radians(ang),0,0); bpy.context.view_layer.update()
    bpy.context.scene.render.filepath=out+name+'.png'; bpy.ops.render.render(write_still=True)

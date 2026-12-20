
import bpy, sys, math, bmesh
out=sys.argv[sys.argv.index('--')+1]; rm=set(int(x) for x in sys.argv[sys.argv.index('--')+2].split(','))
# map mesh verts by head index: joined mesh keeps head object first => head verts index 0..216 retained? use position check
ms=bpy.data.objects['Moneybags']
arm=bpy.data.objects['Armature']
bpy.context.scene.render.engine='BLENDER_WORKBENCH'
sh=bpy.context.scene.display.shading; sh.light='FLAT'; sh.color_type='TEXTURE'
bpy.context.scene.render.resolution_x=500; bpy.context.scene.render.resolution_y=500
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=0.25; cam.location=(0,-3,1.07); cam.rotation_euler=(math.radians(90),0,0)
pb=arm.pose.bones['jaw']; pb.rotation_mode='XYZ'; pb.rotation_euler=(math.radians(35),0,0); bpy.context.view_layer.update()
bpy.context.scene.render.filepath=out; bpy.ops.render.render(write_still=True)

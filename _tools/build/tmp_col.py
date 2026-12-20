
import bpy, sys, math, bmesh, json, colorsys
out=sys.argv[sys.argv.index('--')+1]
ms=bpy.data.objects['Moneybags']; me=ms.data
NH=377
mats=[]
for k in range(12):
    m=bpy.data.materials.new('c%d'%k); m.diffuse_color=(*colorsys.hsv_to_rgb(k/12,1,1),1); me.materials.append(m)
sel=[]
for p in me.polygons:
    if p.index>=NH: continue
    c=ms.matrix_world@p.center
    if 1.03<c.z<1.13 and abs(c.x)<0.13 and c.y<0.05: sel.append(p.index)
for j,i in enumerate(sel): me.polygons[i].material_index=12+0 if False else (j%12)
# non-selected -> grey: add one
g=bpy.data.materials.new('g'); g.diffuse_color=(.3,.3,.3,1); me.materials.append(g)
for p in me.polygons:
    if p.index not in sel: p.material_index=12
json.dump({str(i):(j%12) for j,i in enumerate(sel)},open(out+'.json','w'))
bpy.context.scene.render.engine='BLENDER_WORKBENCH'
sh=bpy.context.scene.display.shading; sh.light='FLAT'; sh.color_type='MATERIAL'
bpy.context.scene.render.resolution_x=700; bpy.context.scene.render.resolution_y=700
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=0.25; cam.location=(0,-3,1.07); cam.rotation_euler=(math.radians(90),0,0)
pb=bpy.data.objects['Armature'].pose.bones['jaw']; pb.rotation_mode='XYZ'; pb.rotation_euler=(math.radians(35),0,0); bpy.context.view_layer.update()
bpy.context.scene.render.filepath=out+'.png'; bpy.ops.render.render(write_still=True)

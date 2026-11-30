import bpy, sys, math, numpy as np
from mathutils import Vector, Quaternion, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='Noah.glb')
me=[x for x in bpy.data.objects if x.type=='MESH'][0]; me.name='Noah'
bpy.context.view_layer.objects.active=me; me.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
arm=bpy.data.armatures.new('NoahRig'); ao=bpy.data.objects.new('NoahRig',arm); bpy.context.scene.collection.objects.link(ao)
bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
B={}
def bone(n,h,t,p=None,conn=False):
    b=arm.edit_bones.new(n); b.head=h; b.tail=t
    if p: b.parent=B[p]; b.use_connect=conn
    B[n]=b
S=0.745
bone('hips',(0,0,.47),(0,0,.55)); bone('spine',(0,0,.55),(0,0,.66),'hips',True); bone('chest',(0,0,.66),(0,0,.75),'spine',True)
bone('neck',(0,0,.75),(0,0,.80),'chest',True); bone('head',(0,0,.80),(0,0,1.0),'neck',True)
for s,k in (('L',1),('R',-1)):
    bone('upper'+s,(.11*k,0,S),(.28*k,0,S),'chest'); bone('fore'+s,(.28*k,0,S),(.425*k,0,S),'upper'+s,True); bone('hand'+s,(.425*k,0,S),(.5*k,-.02,S),'fore'+s,True)
    bone('thigh'+s,(.07*k,0,.47),(.07*k,0,.26),'hips'); bone('shin'+s,(.07*k,0,.26),(.075*k,0,.06),'thigh'+s,True); bone('foot'+s,(.075*k,0,.06),(.08*k,-.11,.02),'shin'+s,True)
bpy.ops.object.mode_set(mode='OBJECT')
me.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active=ao
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
vg=me.vertex_groups; un=0
for v in me.data.vertices:
    if not any(g.weight>1e-4 for g in v.groups): un+=1
print('groups',[g.name for g in vg],'unweighted',un,'of',len(me.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath='./noah_rigged.blend')

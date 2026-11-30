import bpy, sys, math, os
from mathutils import Vector, Quaternion, kdtree
args=sys.argv[sys.argv.index('--')+1:]; MODE=args[0]; MOVES=args[1].split(',')
bpy.ops.wm.open_mainfile(filepath='./noah_rigged.blend')
me=bpy.data.objects['Noah']; ao=bpy.data.objects['NoahRig']
# fill unweighted vertices from the nearest weighted one
vs=me.data.vertices; w=[v for v in vs if any(g.weight>1e-4 for g in v.groups)]
kd=kdtree.KDTree(len(w))
for i,v in enumerate(w): kd.insert(v.co,i)
kd.balance()
for v in vs:
    if not any(g.weight>1e-4 for g in v.groups):
        src=w[kd.find(v.co)[1]]
        for g in src.groups: me.vertex_groups[g.group].add([v.index], g.weight, 'REPLACE')
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
sc.render.film_transparent=True
try: sc.eevee.taa_render_samples=12
except Exception: pass
RW,RH=256,320
sc.render.resolution_x=RW; sc.render.resolution_y=RH
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(1,0.97,0.92,1); wd.node_tree.nodes['Background'].inputs[1].default_value=1.2
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(sun); sun.data.energy=3.0; sun.rotation_euler=(math.radians(50),0,math.radians(-30))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=1.34
A=math.radians(20); cam.location=(3*math.sin(A),-3*math.cos(A),0.52); cam.rotation_euler=(math.pi/2,0,A)
pb=ao.pose.bones
for p in pb: p.rotation_mode='QUATERNION'
def rot(name, axis, deg):
    """rotate a bone about an armature-space axis (as it is at rest), carried by its parents"""
    b=ao.data.bones[name]
    ax=(b.matrix_local.to_3x3().inverted() @ Vector(axis)).normalized()
    pb[name].rotation_quaternion = Quaternion(ax, math.radians(deg)) @ pb[name].rotation_quaternion
def elbow(s, deg): rot('fore'+s, (0,0,1), -deg if s=='L' else deg)   # bend the elbow forward
def armUp(s, deg): rot('upper'+s, (0,1,0), -deg if s=='L' else deg)
def reset():
    for p in pb: p.rotation_quaternion=(1,0,0,0); p.location=(0,0,0)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
def pose(move, ph):          # ph: 0..1 around the loop
    reset(); c=math.cos(2*math.pi*ph); s=math.sin(2*math.pi*ph)
    if move=='pump':          # ski poles: both hands push down together, then come back up
        e=(1-c)/2                 # 0 = hands up at the chest, 1 = pushed down past the hips
        for S in 'LR': armUp(S, -35-45*e); rot('upper'+S, X, -35+15*e); elbow(S, -(-70+45*e))
        for S in 'LR': rot('thigh'+S, X, -14*e); rot('shin'+S, X, 26*e); rot('foot'+S, X, -12*e)
        pb['hips'].location.y = -0.025*e
        rot('spine', X, -10*e)
    elif move=='tilt':        # arms out like wings, leaning to steer
        a=24*s
        rot('spine', Y, a*0.5); armUp('L', a); armUp('R', -a); rot('head', Y, -a*0.3)
    elif move=='twist':       # turning the body hard
        a=42*s
        rot('spine', Z, a*0.55); rot('chest', Z, a*0.45); rot('head', Z, -a*0.2)
        for S in 'LR': armUp(S,-55); elbow(S, -(-25))
    elif move=='flap':        # big flaps
        e=(math.sin(2*math.pi*ph)+1)/2
        a=-18+52*e
        armUp('L', a); armUp('R', a)
        for S in 'LR': rot('fore'+S, Y, (-1 if S=='L' else 1)*(-12*(1-e)))
        pb['hips'].location.y = 0.015*e
    elif move=='glide':       # arms out, floating
        armUp('L', -3+3*s); armUp('R', -3+3*s); rot('spine', Y, 5*c)
        pb['hips'].location.y = 0.012*s
    elif move=='dive':        # arms tucked down, dropping
        for S in 'LR': armUp(S, -72); rot('upper'+S, X, 10)
        rot('spine', X, -10); rot('head', X, -8)
        pb['hips'].location.y = 0.015*c
    elif move=='run':         # running on the spot: knees up, arms swinging
        L=max(0,s); R=max(0,-s)
        rot('thighL', X, -55*L); rot('shinL', X, 70*L); rot('thighR', X, -55*R); rot('shinR', X, 70*R)
        for S,k in (('L',1),('R',-1)): armUp(S,-72); rot('upper'+S, X, 38*s*k); elbow(S, -(-70))
        pb['hips'].location.y = 0.02*abs(s)
    elif move=='lean':        # lean / step to the side
        a=16*s
        rot('spine', Y, -a); rot('head', Y, a*0.4)
        for S in 'LR': armUp(S,-62)
        pb['hips'].location.x = -0.035*s
    elif move=='jump':        # crouch, then jump up with arms up
        up=max(0,s); cr=max(0,-s)
        pb['hips'].location.y = 0.11*up - 0.05*cr
        for S in 'LR': rot('thigh'+S, X, -25*up-30*cr); rot('shin'+S, X, 45*up+55*cr); rot('foot'+S, X, -20*cr); armUp(S, -70+120*up)
        rot('spine', X, -12*cr)
    elif move=='duck':        # get low under the branch
        d=(1-c)/2
        pb['hips'].location.y = -0.17*d
        for S in 'LR': rot('thigh'+S, X, -70*d); rot('shin'+S, X, 115*d); rot('foot'+S, X, -45*d); armUp(S,-72); rot('upper'+S, X, -40*d); elbow(S, -(-50*d))
        rot('spine', X, -25*d); rot('head', X, 10*d)
    elif move=='catch':       # reach up and catch
        e=(1-c)/2
        for S in 'LR': armUp(S, 40+45*e); rot('upper'+S, X, -25); elbow(S, -(-30*(1-e)))
        pb['hips'].location.y = 0.015*e
    elif move=='eat':         # bring both hands to the mouth
        e=(1-c)/2
        for S,k in (('L',1),('R',-1)):
            armUp(S, -72+22*e); rot('upper'+S, X, -60*e); rot('upper'+S, Z, -15*k*e); rot('fore'+S, Z, -135*k*e); rot('fore'+S, Y, -30*k*e)
        rot('head', X, 6*e)
    elif move=='squat':       # squat down and pick up from the floor
        d=(1-c)/2
        pb['hips'].location.y = -0.2*d
        for S in 'LR': rot('thigh'+S, X, -80*d); rot('shin'+S, X, 125*d); rot('foot'+S, X, -45*d); armUp(S,-75); rot('upper'+S, X, -45*d)
        rot('spine', X, -35*d)
    elif move=='reach':       # stretch an arm out to an ingredient
        e=(1-c)/2
        armUp('L', -72+62*e); rot('spine', Y, -12*e); armUp('R', -72)
    elif move=='grab':        # arm out, squeezing a fist
        e=(1-c)/2
        armUp('L', -10); rot('spine', Y, -12); armUp('R', -72); rot('foreL', Z, 10*e); rot('handL', Y, -25*e)
    elif move=='carry':       # bring it round to the pot in front
        e=(1-c)/2
        armUp('L', -10-25*e); rot('upperL', Z, -75*e); rot('foreL', Z, -35*e); rot('spine', Y, -12*(1-e)); armUp('R', -72)
    elif move=='copy':        # strike a few poses
        k=int(ph*3)
        if k==0: armUp('L', 80); armUp('R', 80)
        elif k==1: armUp('L', 80); armUp('R', 0)
        else: armUp('L', 0); armUp('R', 0); rot('thighL', Y, -18); rot('shinL', Y, 0)
    bpy.context.view_layer.update()
N=12
os.makedirs('frames',exist_ok=True)
for m in MOVES:
    phases=[0.25,0.75] if MODE=='test' else [0,0.5] if MODE=='ext' else [i/N for i in range(N)]
    for i,ph in enumerate(phases):
        pose(m, ph); sc.render.filepath=f'./frames/{MODE}_{m}_{i:02d}.png'; bpy.ops.render.render(write_still=True)

import bpy, math, sys
from mathutils import Vector
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=40
    sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=640; sc.render.resolution_y=640
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    try: sc.cycles.use_denoising=True
    except: pass
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[1].default_value=0.45
    w.node_tree.nodes['Background'].inputs[0].default_value=(0.85,0.9,1,1)
def mat(name,col,rough=0.45,metal=0.0,emit=None):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit:
        b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=2.0
    return m
def sph(loc,sc,m,seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc,segments=seg,ring_count=seg//2)
    o=bpy.context.object;o.scale=sc;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def box(loc,sc,m,bev=0.06):
    bpy.ops.mesh.primitive_cube_add(location=loc);o=bpy.context.object;o.scale=sc;o.data.materials.append(m)
    b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=5
    bpy.ops.object.shade_smooth();return o
def cyl(loc,r,d,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(location=loc,radius=r,depth=d,rotation=rot);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def cone(loc,r1,r2,d,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(location=loc,radius1=r1,radius2=r2,depth=d,rotation=rot);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def eyes(y,x,z,r,mb,mw):
    for s in (-1,1):
        sph((s*x,y,z),(r,r*0.55,r*1.15),mw)
        sph((s*x,y-r*0.35,z),(r*0.55,r*0.35,r*0.65),mb)
        sph((s*x+r*0.18,y-r*0.6,z+r*0.25),(r*0.18,r*0.1,r*0.18),mw)
def scene(cam_loc,target,fn,lens=55):
    sc=bpy.context.scene
    bpy.ops.object.light_add(type='AREA',location=(3,-4,5));l=bpy.context.object;l.data.energy=700;l.data.size=4
    bpy.ops.object.light_add(type='AREA',location=(-4,-2,2));l=bpy.context.object;l.data.energy=250;l.data.size=4;l.data.color=(0.7,0.8,1)
    bpy.ops.object.light_add(type='AREA',location=(0,3,3));l=bpy.context.object;l.data.energy=300;l.data.size=4
    bpy.ops.object.camera_add(location=cam_loc);c=bpy.context.object;c.data.lens=lens
    d=Vector(target)-Vector(cam_loc);c.rotation_euler=d.to_track_quat('-Z','Y').to_euler();sc.camera=c
    sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
def robo(fn):
    reset();mb=mat('b',(0.02,0.02,0.03),0.2);mw=mat('w',(1,1,1),0.2)
    body=mat('body',(0.05,0.55,0.9),0.3);dark=mat('d',(0.05,0.1,0.2),0.4);org=mat('o',(1,0.35,0.1),0.35,emit=(1,0.3,0.05));face=mat('f',(0.03,0.05,0.1),0.15)
    box((0,0,0.55),(0.62,0.5,0.55),body,0.18)          # torso
    box((0,-0.02,1.55),(0.78,0.62,0.6),body,0.26)      # head
    box((0,-0.60,1.55),(0.60,0.05,0.42),face,0.1)       # face plate
    eyes(-0.66,0.24,1.6,0.14,mb,mat('ew',(0.4,0.95,1),0.1,emit=(0.3,0.9,1)))
    # smile
    for i in range(-3,4):
        x=i*0.065;z=1.34-0.04*(1-(i/3)**2)*-1
        sph((x,-0.66,1.32+0.08*(i/3)**2),(0.03,0.02,0.03),mat('s',(0.4,0.95,1),0.1,emit=(0.3,0.9,1)))
    cyl((0,0,2.3),0.04,0.4,dark);sph((0,0,2.55),(0.12,0.12,0.12),org)
    for s in (-1,1):
        cyl((s*0.86,0,1.55),0.13,0.16,dark,(0,math.pi/2,0))
        sph((s*0.78,-0.1,0.7),(0.16,0.16,0.16),dark);cyl((s*0.78,-0.1,0.45),0.1,0.5,dark)
        sph((s*0.78,-0.1,0.2),(0.17,0.17,0.17),body)
        box((s*0.3,0,-0.25),(0.22,0.28,0.2),dark,0.07)
    box((0,-0.5,0.7),(0.3,0.05,0.2),org,0.04)
    scene((3.2,-6,2.2),(0,0,1.15),fn)
def kutu(fn):
    reset();mb=mat('b',(0.02,0.02,0.03),0.2);mw=mat('w',(1,1,1),0.2)
    card=mat('c',(0.78,0.52,0.28),0.7);card2=mat('c2',(0.62,0.4,0.2),0.75);tape=mat('t',(0.9,0.75,0.45),0.4)
    box((0,0,0.8),(0.85,0.8,0.8),card,0.1)
    # flaps
    for s in (-1,1):
        o=box((s*0.45,0,1.68),(0.42,0.78,0.03),card2,0.02);o.rotation_euler=(0,s*0.55,0)
    box((0,0,1.64),(0.12,0.8,0.03),tape,0.01)
    eyes(-0.82,0.28,1.0,0.15,mb,mw)
    # mouth smile
    for i in range(-4,5):
        sph((i*0.06,-0.83,0.58+0.08*((i/4)**2)),(0.03,0.02,0.03),mb)
    for s in (-1,1):
        sph((s*0.5,-0.8,0.72),(0.12,0.05,0.07),mat('bl',(1,0.5,0.5),0.5))
        sph((s*0.98,-0.1,0.9),(0.12,0.12,0.12),card2);cyl((s*0.98,-0.1,0.65),0.07,0.45,card2)
        cyl((s*0.4,0,-0.15),0.12,0.25,card2);sph((s*0.4,-0.1,-0.3),(0.2,0.28,0.12),card2)
    box((0,-0.82,1.35),(0.25,0.02,0.12),mat('lab',(1,1,1),0.6),0.01)
    scene((3.4,-6,2.4),(0,0,0.9),fn)
def kus(fn):
    reset();mb=mat('b',(0.02,0.02,0.03),0.2);mw=mat('w',(1,1,1),0.2)
    yel=mat('y',(1,0.78,0.12),0.55);org=mat('o',(1,0.42,0.05),0.4);red=mat('r',(0.9,0.12,0.12),0.5)
    sph((0,0,0.9),(0.95,0.85,0.95),yel,64)
    sph((0,-0.05,1.0),(0.97,0.86,0.97),yel,64)
    eyes(-0.76,0.32,1.12,0.16,mb,mw)
    cone((0,-0.88,0.9),0.16,0.0,0.34,org,(math.pi/2,0,0))
    for s in (-1,1):
        sph((s*0.92,0,0.85),(0.2,0.5,0.5),yel);sph((s*0.5,-0.8,0.8),(0.14,0.05,0.09),mat('bl',(1,0.5,0.5),0.5))
        cyl((s*0.3,0,-0.05),0.04,0.35,org);box((s*0.3,-0.12,-0.25),(0.18,0.26,0.03),org,0.02)
    for a in (-0.25,0,0.25):
        cone((a,0.0,1.95),0.06,0.0,0.3,yel,(0,0,0))
    # hat (Noel feel but generic beanie)
    sph((0,0,1.98),(0.4,0.4,0.2),red);sph((0,0,2.2),(0.1,0.1,0.1),mat('wt',(1,1,1),0.8))
    scene((3.2,-6,2.0),(0,0,0.95),fn)
which=sys.argv[sys.argv.index('--')+1:]
for w in which:{'robo':robo,'kutu':kutu,'kus':kus}[w](f'/home/claude/work/v2/blend/{w}.png')

import bpy, math, os

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def mat(name, color, rough=0.95):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for s in bsdf.inputs:
        if s.identifier == 'Base Color': s.default_value = (*color, 1)
        if s.identifier == 'Roughness': s.default_value = rough
    # fuzzy bump
    nt = m.node_tree
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 60
    noise.inputs['Detail'].default_value = 6; noise.inputs['Roughness'].default_value = 0.9
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.02
    nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return m

CREAM = mat('CreamPlush', (0.52, 0.40, 0.26))
CREAM_L = mat('CreamLight', (0.62, 0.50, 0.34))
BROWN = mat('BrownEar', (0.20, 0.07, 0.02))
NOSE = mat('NoseBrown', (0.07, 0.02, 0.01), 0.8)
DARK = mat('Eyes', (0.03, 0.03, 0.03), 0.4)
BLANKET = mat('Blanket', (0.30, 0.42, 0.42))

def ell(name, loc, scale, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = scale; o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    return o

# Body: long flat pillow shape, head at front
ell('Body', (0, 0.35, 0.60), (0.95, 1.45, 0.62), CREAM)
ell('Belly', (0, 0.30, 0.45), (0.88, 1.35, 0.50), CREAM_L)
ell('Head', (0, -1.05, 0.66), (1.05, 0.75, 0.66), CREAM)
ell('Muzzle', (0, -1.55, 0.52), (1.02, 0.48, 0.52), CREAM_L)
ell('Nose', (0, -1.80, 0.70), (0.52, 0.22, 0.38), NOSE, rot=(math.radians(-25),0,0))
ell('EyeL', (-0.38, -1.58, 0.98), (0.055, 0.04, 0.09), DARK)
ell('EyeR', (0.38, -1.58, 0.98), (0.055, 0.04, 0.09), DARK)
ell('EarL', (-1.12, -0.95, 0.75), (0.20, 0.62, 0.16), BROWN, rot=(0, math.radians(15), math.radians(-35)))
ell('EarR', (1.12, -0.95, 0.75), (0.20, 0.62, 0.16), BROWN, rot=(0, math.radians(-15), math.radians(35)))
for name, x, y, rz in [('LegFL',-0.85,-0.55,40),('LegFR',0.85,-0.55,-40),('LegBL',-0.85,1.35,140),('LegBR',0.85,1.35,-140)]:
    ell(name, (x, y, 0.36), (0.26, 0.42, 0.34), CREAM, rot=(0,0,math.radians(rz)))
ell('Tail', (0.25, 1.78, 0.88), (0.16, 0.34, 0.14), BROWN, rot=(math.radians(35),0,math.radians(-20)))

# Blanket ground
bpy.ops.mesh.primitive_plane_add(size=14, location=(0,0,0))
g = bpy.context.active_object; g.name='Blanket'; g.data.materials.append(BLANKET)

# Camera front-top
bpy.ops.object.camera_add(location=(0, -5.6, 3.4))
cam = bpy.context.active_object
cam.rotation_euler = (math.radians(62), 0, 0)
bpy.context.scene.camera = cam
cam.data.lens = 42

# Lights
bpy.ops.object.light_add(type='SUN', location=(3,-2,6))
sun = bpy.context.active_object; sun.data.energy = 3.2; sun.rotation_euler = (math.radians(50), math.radians(15), math.radians(30))
bpy.ops.object.light_add(type='AREA', location=(-3,-4,4))
area = bpy.context.active_object; area.data.energy = 250; area.data.size = 4
area.rotation_euler = (math.radians(60), 0, math.radians(-25))

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x = 1000; scene.render.resolution_y = 1000
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new('World'); scene.world.use_nodes = True
bg = next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value = (0.92,0.93,0.94,1); bg.inputs[1].default_value = 0.7

out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd(), 'output')
os.makedirs(out_dir, exist_ok=True)
scene.render.filepath = os.path.join(out_dir, 'plush_dog.png')
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, 'plush_dog.blend'))
print('DONE', scene.render.filepath)

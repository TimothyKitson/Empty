import bpy
import bmesh
import importlib
import math
import os
import sys
from mathutils import Vector

MOD = "bl_ext.user_default.mpfb"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

bpy.ops.preferences.addon_enable(module=MOD)
HS = importlib.import_module(MOD + ".services.humanservice").HumanService
MS = importlib.import_module(MOD + ".services.materialservice").MaterialService
NS = importlib.import_module(MOD + ".services.nodeservice").NodeService


def srgb(r, g, b):
    def f(u):
        u /= 255.0
        return u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), 1.0)


def col(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def put(obj, name):
    c = col(name)
    for cc in list(obj.users_collection):
        cc.objects.unlink(obj)
    c.objects.link(obj)


def mat(name, rgb, rough=0.5, metal=0.0, sss=0.0, sss_rad=(0.1, 0.05, 0.03), sheen=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss and "Subsurface Weight" in b.inputs:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_rad
        if "Subsurface Scale" in b.inputs:
            b.inputs["Subsurface Scale"].default_value = 0.1
    if sheen and "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = sheen
    return m


def set_mat(obj, m):
    obj.data.materials.clear()
    obj.data.materials.append(m)


def bone_head(arm, name):
    return arm.matrix_world @ arm.data.bones[name].head_local


def bone_tail(arm, name):
    return arm.matrix_world @ arm.data.bones[name].tail_local


def group_centroids(obj, gname):
    gi = obj.vertex_groups[gname].index
    acc = {}
    for v in obj.data.vertices:
        for g in v.groups:
            if g.group == gi and g.weight > 0.3:
                side = "L" if (obj.matrix_world @ v.co).x > 0 else "R"
                acc.setdefault(side, []).append(obj.matrix_world @ v.co)
    return {k: (sum(vs, Vector()) / len(vs)) for k, vs in acc.items()}


# --------------------------------------------------------------- skin material
def make_skin():
    m = bpy.data.materials.new("MAT_Skin")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(233, 190, 170)   # fair / white skin
    b.inputs["Roughness"].default_value = 0.46
    if "Subsurface Weight" in b.inputs:
        b.inputs["Subsurface Weight"].default_value = 0.22
        b.inputs["Subsurface Radius"].default_value = (0.42, 0.18, 0.11)
        if "Subsurface Scale" in b.inputs:
            b.inputs["Subsurface Scale"].default_value = 0.09
    # subtle warm variation + roughness break-up via noise
    tex = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 18.0
    nz.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = srgb(233, 190, 170)
    ramp.color_ramp.elements[1].color = srgb(214, 142, 128)   # reddish mottling
    nt.links.new(tex.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.inputs["Fac"].default_value = 0.35
    mix.inputs["Color1"].default_value = srgb(233, 190, 170)
    nt.links.new(ramp.outputs["Color"], mix.inputs["Color2"])
    nt.links.new(mix.outputs["Color"], b.inputs["Base Color"])
    # roughness break-up so skin is not a uniform plastic
    rr = nt.nodes.new("ShaderNodeTexNoise")
    rr.inputs["Scale"].default_value = 45.0
    rr.inputs["Detail"].default_value = 4.0
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = 0.38
    rmap.inputs["To Max"].default_value = 0.6
    nt.links.new(tex.outputs["Object"], rr.inputs["Vector"])
    nt.links.new(rr.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], b.inputs["Roughness"])
    # bump for pores + fine wrinkles
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 240.0
    nz2.inputs["Detail"].default_value = 3.0
    nt.links.new(tex.outputs["Object"], nz2.inputs["Vector"])
    nt.links.new(nz2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def apply_mpfb_skin(body):
    MS.create_v2_skin_material("MAT_Skin", body)
    m = body.data.materials[0]
    nt = m.node_tree
    master = None
    for n in nt.nodes:
        if n.type == 'GROUP' and n.node_tree and "SkinColor" in [s.name for s in n.inputs]:
            master = n
            break
    if master is None:
        print("SKIN master not found")
        return m

    def put_in(name, val):
        if name in master.inputs:
            master.inputs[name].default_value = val
            return True
        return False

    put_in("SkinColor", srgb(237, 202, 185))
    put_in("SkinOverride", 1.0)
    put_in("LipsColor", srgb(201, 118, 110))
    put_in("LipsOverride", 1.0)
    put_in("EyelidColor", srgb(206, 149, 138))
    put_in("EyelidOverride", 0.55)
    put_in("SpotColor", srgb(166, 114, 90))
    put_in("SpotOverride", 0.30)
    imgs = [n.image.name for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image]
    print("SKIN imgs", imgs)
    print("SKIN inputs", [s.name for s in master.inputs])
    return m


def make_suit_mat():
    m = bpy.data.materials.new("MAT_Jumpsuit")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(146, 7, 11)
    b.inputs["Roughness"].default_value = 0.52
    if "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = 0.1
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.3
    if "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = srgb(150, 7, 9)
        b.inputs["Emission Strength"].default_value = 1.15
    return m


def make_iris_mat():
    m = bpy.data.materials.new("MAT_Iris")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.12
    for cn in ("Coat Weight", "Clearcoat Weight", "Clearcoat"):
        if cn in b.inputs:
            b.inputs[cn].default_value = 1.0
    for cn in ("Coat Roughness", "Clearcoat Roughness"):
        if cn in b.inputs:
            b.inputs[cn].default_value = 0.03
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs["Generated"], gr.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    cr = rp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = srgb(34, 20, 11)
    cr.elements[1].position = 1.0
    cr.elements[1].color = srgb(140, 100, 65)
    e = cr.elements.new(0.42)
    e.color = srgb(103, 69, 44)
    e = cr.elements.new(0.80)
    e.color = srgb(122, 85, 55)
    nt.links.new(gr.outputs["Color"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    return m


# --------------------------------------------------------------- jumpsuit
def build_jumpsuit(body, arm):
    neck_z = bone_head(arm, "neck_01").z
    # deform groups to drop (hands, fingers, feet, toes)
    drop_prefix = ("hand_", "index_", "middle_", "pinky_", "ring_", "thumb_", "ball_", "foot_")
    drop_idx = {g.index for g in body.vertex_groups if g.name.startswith(drop_prefix)}

    # bake the final shaped, helper-masked body surface into a new mesh
    deps = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(deps)
    me = bpy.data.meshes.new_from_object(ev)
    me.name = "SM_Jumpsuit_mesh"
    dup = bpy.data.objects.new("SM_Jumpsuit", me)
    dup.matrix_world = body.matrix_world.copy()
    # recreate vertex groups so deform-layer indices resolve to the same names
    for g in body.vertex_groups:
        dup.vertex_groups.new(name=g.name)
    bpy.context.scene.collection.objects.link(dup)
    bpy.context.view_layer.objects.active = dup
    bpy.ops.object.select_all(action='DESELECT')
    dup.select_set(True)

    bm = bmesh.new()
    bm.from_mesh(dup.data)
    bm.verts.ensure_lookup_table()
    dl = bm.verts.layers.deform.active
    mw = dup.matrix_world
    kill = []
    for v in bm.verts:
        co = mw @ v.co
        drop = co.z > neck_z - 0.012
        if not drop and dl is not None:
            for gi, w in v[dl].items():
                if gi in drop_idx and w > 0.4:
                    drop = True
                    break
        if drop:
            kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(dup.data)
    bm.free()
    bpy.ops.object.shade_smooth()

    sol = dup.modifiers.new("solid", 'SOLIDIFY')
    sol.thickness = 0.009
    sol.offset = 1.0
    bpy.ops.object.modifier_apply(modifier="solid")
    bpy.ops.object.shade_smooth()

    sub = dup.modifiers.new("subsurf", 'SUBSURF')
    sub.levels = 1
    sub.render_levels = 1

    set_mat(dup, make_suit_mat())
    # rig the suit to the body armature
    am = dup.modifiers.new("Armature", 'ARMATURE')
    am.object = arm
    dup.parent = arm
    return dup


# --------------------------------------------------------------- hair
def build_hair(arm, body, eval_me, M):
    # scalp cap taken from the rendered (posed) head mesh, then extruded into length
    me = bpy.data.meshes.new("SM_Hair_mesh")
    o = bpy.data.objects.new("SM_Hair", me)
    bpy.context.scene.collection.objects.link(o)

    V = eval_me.vertices
    crown = max((M @ v.co).z for v in V)
    cap_lo = crown - 0.11
    face_lo = crown - 0.02

    bm = bmesh.new()
    vmap = {}
    for p in eval_me.polygons:
        c = M @ p.center
        on_cap = c.z > cap_lo and not (c.y < -0.02 and c.z < face_lo)
        if not on_cap:
            continue
        for vi in p.vertices:
            if vi not in vmap:
                vmap[vi] = bm.verts.new(M @ V[vi].co)
        try:
            bm.faces.new([vmap[vi] for vi in p.vertices])
        except ValueError:
            pass
    bm.verts.ensure_lookup_table()
    bm.normal_update()
    shoulder = crown - 0.44
    part_x = 0.03
    # lift the cap off the scalp: fuller crown, a side part, swept to one side
    for v in bm.verts:
        up = max(0.0, (v.co.z - cap_lo) / 0.12)
        v.co = v.co + v.normal * 0.017 + Vector((0, 0, 0.012 * up))
        # pile a little more volume on the +x side so the part reads off-centre
        v.co.z += 0.009 * up * (0.5 + 0.5 * math.tanh((v.co.x - part_x) * 28))
        # sweep the top mass across toward -x (side-swept fringe)
        v.co.x -= 0.024 * up
        t = (crown - v.co.z)
        v.co.x += 0.007 * math.sin(t * 26 + v.co.x * 38)
        v.co.y += 0.004 * math.sin(t * 22)

    # extrude the back/side rim downward into wavy, shoulder-length hair
    def rim_edges():
        out = []
        for e in bm.edges:
            if len(e.link_faces) == 1:
                mid = (e.verts[0].co + e.verts[1].co) / 2
                if mid.y > -0.03:                 # back + sides only, not the face opening
                    out.append(e)
        return out

    cur = rim_edges()
    steps = 8
    for i in range(steps):
        res = bmesh.ops.extrude_edge_only(bm, edges=cur)
        nv = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
        for v in nv:
            w = v.co
            depth = (i + 1)
            w.z -= 0.058
            if w.z < shoulder:
                w.z = shoulder + (w.z - shoulder) * 0.2
            w.x += (0.022 * math.sin(depth * 1.4 + w.x * 22) + 0.011 * math.sin(depth * 2.7)) * (0.7 + abs(w.x) * 2)
            w.x += math.copysign(0.004, w.x)       # flare the sides out for body
            w.y += 0.013 * math.sin(depth * 1.0 + w.x * 16) + 0.004
            if w.y > -0.03:
                w.y += 0.007                       # keep a little back volume
        cur = [g for g in res["geom"] if isinstance(g, bmesh.types.BMEdge) and len(g.link_faces) == 1
               and ((g.verts[0].co + g.verts[1].co) / 2).y > -0.05]
        if not cur:
            break
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o.modifiers.new("s", 'SOLIDIFY').thickness = 0.018
    sub = o.modifiers.new("sub", 'SUBSURF')
    sub.levels = 1
    sub.render_levels = 2
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.shade_smooth()
    set_mat(o, mat("MAT_Hair", srgb(64, 42, 28), rough=0.46))   # warm chocolate brunette
    return o


# --------------------------------------------------------------- eyes
def build_eyes(body, eval_me, M):
    from mathutils import kdtree
    objs = []
    scler = mat("MAT_Sclera", srgb(230, 227, 223), rough=0.22)
    iris = make_iris_mat()
    pup = mat("MAT_Pupil", (0.01, 0.01, 0.01, 1), rough=0.1)
    # kd-tree of the evaluated (posed) surface, to seat eyes where the body renders
    kd = kdtree.KDTree(len(eval_me.vertices))
    for i, v in enumerate(eval_me.vertices):
        kd.insert(M @ v.co, i)
    kd.balance()
    # the rig collapses the body ~uniformly; map base landmarks into that space
    base_zmax = max((body.matrix_world @ v.co).z for v in body.data.vertices)
    eval_zmax = max((M @ v.co).z for v in eval_me.vertices)
    k = eval_zmax / base_zmax
    for side, g in (("L", "helper-l-eye"), ("R", "helper-r-eye")):
        if g not in [vg.name for vg in body.vertex_groups]:
            continue
        gi = body.vertex_groups[g].index
        pts = [body.matrix_world @ v.co for v in body.data.vertices
               if any(gr.group == gi for gr in v.groups)]
        if not pts:
            continue
        c0 = sum(pts, Vector()) / len(pts)
        c0 = Vector((c0.x * k, c0.y * k, c0.z * k))   # into collapsed space
        surf, _, _ = kd.find(c0)               # nearest point on the rendered head
        c = surf + Vector((0, 0.006, 0.004))   # seat eyeball into socket, a touch up
        r = 0.0126
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=20, radius=r, location=c)
        e = bpy.context.active_object
        e.name = "SM_Eye_%s" % side
        bpy.ops.object.shade_smooth()
        set_mat(e, scler)
        put(e, "COL_Eyes")
        objs.append(e)
        # iris + pupil, seated at the front surface of the eyeball
        fwd = Vector((0, -1, 0))
        ic = c + fwd * (r * 0.985)
        bpy.ops.mesh.primitive_circle_add(vertices=48, radius=r * 0.56, fill_type='NGON', location=ic)
        ir = bpy.context.active_object
        ir.name = "SM_Iris_%s" % side
        ir.rotation_euler = (math.radians(90), 0, 0)
        set_mat(ir, iris)
        put(ir, "COL_Eyes")
        bpy.ops.mesh.primitive_circle_add(vertices=32, radius=r * 0.3, fill_type='NGON',
                                          location=ic + fwd * 0.0008)
        pp = bpy.context.active_object
        pp.name = "SM_Pupil_%s" % side
        pp.rotation_euler = (math.radians(90), 0, 0)
        set_mat(pp, pup)
        put(pp, "COL_Eyes")
        objs += [ir, pp]
        # eyebrow: a long thin arc just above the eye
        bc = surf + Vector((0, -0.005, 0.013))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=10, radius=1.0, location=bc)
        br = bpy.context.active_object
        br.name = "SM_Brow_%s" % side
        br.scale = (0.026, 0.0072, 0.0023)
        br.rotation_euler = (0, math.radians(-8 if side == "L" else 8), 0)
        bpy.ops.object.shade_smooth()
        set_mat(br, mat("MAT_Brow", srgb(74, 50, 34), rough=0.7))
        put(br, "COL_Eyes")
        objs.append(br)
        # thin upper eyelash line, capping the top lid edge
        lc = surf + Vector((0, -0.0092, 0.0108))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=8, radius=1.0, location=lc)
        la = bpy.context.active_object
        la.name = "SM_Lash_%s" % side
        la.scale = (0.0165, 0.0033, 0.0010)
        la.rotation_euler = (math.radians(-24), 0, 0)
        bpy.ops.object.shade_smooth()
        set_mat(la, mat("MAT_Lash", srgb(44, 32, 26), rough=0.5))
        put(la, "COL_Eyes")
        objs.append(la)
    return objs


def build_lips(body):
    lipmat = mat("MAT_Lips", srgb(196, 110, 103), rough=0.30, sss=0.12,
                 sss_rad=(0.36, 0.12, 0.09))
    body.data.materials.append(lipmat)
    idx = len(body.data.materials) - 1
    lipg = [g.index for g in body.vertex_groups if g.name.lower() == "lips"]
    if not lipg:
        return
    V = body.data.vertices
    n = 0
    for p in body.data.polygons:
        hit = sum(1 for vi in p.vertices if any(gr.group in lipg for gr in V[vi].groups))
        if hit >= len(p.vertices) * 0.5:
            p.material_index = idx
            n += 1
    print("LIP faces", n)


# --------------------------------------------------------------- physics nodes
def add_phys_nodes(arm, body):
    nip = group_centroids(body, "nipple")
    pts = []
    pts.append(("PHYS_Head", bone_tail(arm, "head"), "head", Vector((0, 0, 0.07))))
    pts.append(("PHYS_Hand_L", bone_head(arm, "hand_l"), "hand_l", Vector((0.05, 0, 0))))
    pts.append(("PHYS_Hand_R", bone_head(arm, "hand_r"), "hand_r", Vector((-0.05, 0, 0))))
    pts.append(("PHYS_Foot_L", bone_head(arm, "foot_l"), "foot_l", Vector((0, -0.05, 0))))
    pts.append(("PHYS_Foot_R", bone_head(arm, "foot_r"), "foot_r", Vector((0, -0.05, 0))))
    if "L" in nip:
        pts.append(("PHYS_Breast_L", nip["L"], "spine_03", Vector((0, -0.05, 0))))
    if "R" in nip:
        pts.append(("PHYS_Breast_R", nip["R"], "spine_03", Vector((0, -0.05, 0))))

    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    Mi = arm.matrix_world.inverted()
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones
    for name, head_w, parent, dvec in pts:
        b = eb.new(name)
        h = Mi @ head_w
        b.head = h
        b.tail = h + dvec
        if parent in eb:
            b.parent = eb[parent]
        b.use_deform = False
    bpy.ops.object.mode_set(mode='OBJECT')
    # tag them for clarity
    for name, *_ in pts:
        pb = arm.pose.bones.get(name)
        if pb:
            pb.custom_shape_scale_xyz = (1, 1, 1)
    return [p[0] for p in pts]


# --------------------------------------------------------------- scene
def add_camera(name, loc, look, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    o = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    put(o, "COL_Cameras")
    return o


def add_lights():
    defs = [
        ("LGT_Key", (-1.7, -2.0, 2.0), 420, 1.5, (1.0, 0.96, 0.90)),
        ("LGT_Fill", (2.0, -1.4, 1.4), 200, 1.8, (0.92, 0.95, 1.0)),
        ("LGT_Rim", (0.9, 2.2, 2.3), 430, 1.0, (1.0, 1.0, 1.0)),
    ]
    for name, loc, power, size, color in defs:
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = power
        ld.color = color
        ld.size = size
        o = bpy.data.objects.new(name, ld)
        o.location = loc
        o.rotation_euler = (Vector((0, 0, 1.1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        put(o, "COL_Lights")


def backdrop():
    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 1.8, 0))
    f = bpy.context.active_object
    f.name = "SM_Backdrop"
    f.rotation_euler = (math.radians(90), 0, 0)
    set_mat(f, mat("MAT_Backdrop", srgb(132, 136, 143), rough=0.95))
    put(f, "COL_Set")
    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
    g = bpy.context.active_object
    g.name = "SM_Floor"
    set_mat(g, mat("MAT_Floor", srgb(120, 123, 130), rough=0.95))
    put(g, "COL_Set")


def world():
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.5, 0.52, 0.55, 1)
    bg.inputs["Strength"].default_value = 0.6


def export_glb(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    keep = {"COL_Body", "COL_Suit", "COL_Eyes", "COL_Hair", "COL_Rig"}
    bpy.ops.object.select_all(action='DESELECT')
    n = 0
    for cname in keep:
        c = bpy.data.collections.get(cname)
        if not c:
            continue
        for o in c.objects:
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            n += 1
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True)
    print("GLB exported", n, "objects ->", path)


def render(path, cam, res=(900, 1300), samples=96):
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = res
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    world()

    macro = {"gender": 0.0, "age": 0.48, "muscle": 0.42, "weight": 0.46,
             "proportions": 0.5, "height": 0.40, "cupsize": 0.80, "firmness": 0.62,
             "race": {"asian": 0.0, "caucasian": 1.0, "african": 0.0}}
    body = HS.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True,
                           feet_on_ground=True, scale=0.1, macro_detail_dict=macro)
    body.name = "SM_Body"
    put(body, "COL_Body")
    apply_mpfb_skin(body)
    build_lips(body)

    arm = HS.add_builtin_rig(body, "game_engine")
    arm.name = "ARM_Woman"
    put(arm, "COL_Rig")

    deps = bpy.context.evaluated_depsgraph_get()
    eval_me = bpy.data.meshes.new_from_object(body.evaluated_get(deps))
    Mbody = body.matrix_world.copy()

    eyes = build_eyes(body, eval_me, Mbody)

    suit = build_jumpsuit(body, arm)
    put(suit, "COL_Suit")

    hair = build_hair(arm, body, eval_me, Mbody)
    put(hair, "COL_Hair")

    phys = add_phys_nodes(arm, body)

    backdrop()
    add_lights()
    cam_full = add_camera("CAM_Full", (0.0, -3.2, 1.0), (0, 0, 0.95), 50)
    cam_34 = add_camera("CAM_ThreeQ", (-1.5, -2.6, 1.1), (0, 0, 0.98), 60)
    cam_face = add_camera("CAM_Face", (0.0, -0.60, 1.44), (0, -0.05, 1.40), 78)

    os.makedirs(os.path.join(ROOT, "renders"), exist_ok=True)
    tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
    print("PHYS", phys)
    print("TRIS body", tri(body), "suit", tri(suit), "hair", tri(hair))
    zs = [(body.matrix_world @ v.co).z for v in body.data.vertices]
    print("HEIGHT", round(max(zs) - min(zs), 3))

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", "woman.blend"))

    if "glb" in ARGV:
        export_glb(os.path.join(ROOT, "site", "woman.glb"))

    if "render" in ARGV:
        render(os.path.join(ROOT, "renders", "woman-front.png"), cam_full, samples=64)
        render(os.path.join(ROOT, "renders", "woman-face.png"), cam_face, res=(820, 950), samples=64)
    if "render34" in ARGV:
        render(os.path.join(ROOT, "renders", "woman-34.png"), cam_34, samples=72)


main()

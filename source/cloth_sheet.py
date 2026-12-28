"""Builds the Cloth sheet node group: strips of cloth sewn into a flat sheet. Imported by the other scripts."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi = g, 0, None; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = v
        else: self.L(v, s)
    def m(self, op, *a):
        n = self.N('ShaderNodeMath', operation=op)
        for i, v in enumerate(a): self.put(v, n.inputs[i])
        return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        n = self.N('ShaderNodeCombineXYZ'); [self.put(v, n.inputs[i]) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def sep(self, v): n = self.N('ShaderNodeSeparateXYZ'); self.L(v, n.inputs[0]); return n.outputs[:3]
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v




def curve_in(q):   # the curve this modifier sits on, if there is one
    d = q.N('GeometryNodeAttributeDomainSize', component='CURVE'); q.L(q.gi['Geometry'], d.inputs[0]); return q.gt(d.outputs['Point Count'], 1.)


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]



def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]

def build():
    g, I, S = group('Cloth sheet')
    p = I.new_panel('Size'); S(p, 'Width', 'Float', 3.1, .05, 30, 'DISTANCE', 'Across the strips, along X'); S(p, 'Length', 'Float', 3.05, .05, 30, 'DISTANCE', 'Along the strips, along Y'); S(p, 'Thickness', 'Float', .0009, .0002, .02, 'DISTANCE')
    p = I.new_panel('Sewing'); S(p, 'Strip width', 'Float', .78, .05, 10, 'DISTANCE', 'The nearest width that fits is used'); S(p, 'Seam', 'Float', .013, .004, .1, 'DISTANCE', 'Width of the seams'); S(p, 'Hem', 'Float', .04, .005, .3, 'DISTANCE', 'Width of the hem'); S(p, 'Stitch', 'Float', .009, .003, .05, 'DISTANCE', 'From one stitch to the next')
    p = I.new_panel('Holes'); S(p, 'Holes', 'Bool', True, tip='Stitched holes for ropes, round the edge. None at Background'); S(p, 'Hole spacing', 'Float', .77, .05, 10, 'DISTANCE', 'The nearest spacing that fits is used'); S(p, 'Hole size', 'Float', .014, .004, .1, 'DISTANCE')
    p = I.new_panel('Wear'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different sheet for each number'); S(p, 'Patches', 'Int', 2, 0, 30); S(p, 'Patch size', 'Float', .16, .02, 2, 'DISTANCE'); S(p, 'Creases', 'Float', .5, 0, 1, 'FACTOR', 'Soft unevenness'); S(p, 'Dirt', 'Float', .5, 0, 1, 'FACTOR')
    p = I.new_panel('Blanket'); S(p, 'Hemmed', 'Bool', True, tip='Off leaves the edges raw, like a thick wool blanket'); S(p, 'Stripe', 'Float', 0., 0, 1, 'DISTANCE', 'Width of the stripe at each end. 0 has none'); S(p, 'Stripe place', 'Float', .14, 0, 5, 'DISTANCE', 'From the end to the stripe'); S(p, 'Points', 'Int', 0, 0, 12, tip='Short lines at one corner that show the size'); S(p, 'Rounded corners', 'Float', 0., 0, 1, 'DISTANCE'); S(p, 'Wavy edges', 'Float', 0., 0, 1, 'FACTOR', 'Worn, uneven edges')
    p = I.new_panel('Materials'); S(p, 'Cloth', 'Material'); S(p, 'Thread', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, pick, ease, noise = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.pick, q.ease, q.noise
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); W, Ln, t = gi['Width'], gi['Length'], gi['Thickness']; tau = 6.283185; close = q.lt(lvl, 1.5); hero = q.lt(lvl, .5); lined = q.gt(gi['Stripe'], 0.); cell = q.sw(lined, pick(lvl, .006, .03, .11), pick(lvl, .004, .014, .045)); hemmed = gi['Hemmed']; pos = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); strips = mx(m('ROUND', div(W, gi['Strip width'])), 1.); sw = div(W, strips); inset = mul(gi['Hem'], .5)
    def slab(lx, ly, thick, cx, cy, edge):   # a closed box with thin, uneven edges
        c = q.N('GeometryNodeMeshCube'); q.L(q.xyz(1., 1., 1.), c.inputs[0]); q.L(add(1., mx(m('ROUND', div(lx, cx)), 2.)), c.inputs[1]); q.L(add(1., mx(m('ROUND', div(ly, cy)), 2.)), c.inputs[2]); c.inputs[3].default_value = 2; near = mn(mul(sub(.5, q.ab(pos[0])), lx), mul(sub(.5, q.ab(pos[1])), ly)); return q.move(c.outputs[0], q.xyz(mul(pos[0], lx), mul(pos[1], ly), mul(pos[2], thick, add(edge, mul(1. - edge, ease(near, 0., .0025))))))
    def place(geo, x, y, r=None):
        n = q.N('GeometryNodeTransform'); q.L(geo, n.inputs[0]); q.L(q.xyz(x, y, 0.), n.inputs['Translation']); return n.outputs[0]
    def real(geo): n = q.N('GeometryNodeRealizeInstances'); q.L(geo, n.inputs[0]); return n.outputs[0]
    def row(count, start, step):   # points in a line
        n = q.N('GeometryNodeMeshLine', mode='OFFSET'); q.L(count, n.inputs['Count']); q.L(start, n.inputs['Start Location']); q.L(step, n.inputs['Offset']); return n.outputs[0]
    def put(points, thing, rot=None, scale=None):
        n = q.N('GeometryNodeInstanceOnPoints'); q.L(points, n.inputs['Points']); q.L(thing, n.inputs['Instance'])
        if rot is not None: q.L(rot, n.inputs['Rotation'])
        if scale is not None: q.L(scale, n.inputs['Scale'])
        return n.outputs[0]
    wide = pick(lvl, .0025, .02, .1); long = pick(lvl, .006, .03, .11); fat = lambda k: mul(t, k)
    sheet = slab(W, Ln, t, cell, cell, .9); lines = row(sub(strips, 1.), q.xyz(add(mul(W, -.5), sw), 0., 0.), q.xyz(sw, 0., 0.)); seams = real(put(lines, slab(gi['Seam'], sub(Ln, .004), fat(2.9), wide, long, .55)))
    ox, oy = sub(mul(W, .5), sub(inset, .0015)), sub(mul(Ln, .5), sub(inset, .0015)); hy = slab(gi['Hem'], add(Ln, .003), fat(2.5), wide, long, .6); hx = slab(add(W, .003), gi['Hem'], fat(2.7), long, wide, .6); side = join(q, place(hy, ox, 0.), place(hy, mul(ox, -1.), 0.)); ends = join(q, place(hx, 0., oy), place(hx, 0., mul(oy, -1.)))
    # holes: on both ends including the corners, then down the sides
    hxn, hyn = mx(m('ROUND', div(sub(W, gi['Hem']), gi['Hole spacing'])), 1.), mx(m('ROUND', div(sub(Ln, gi['Hem']), gi['Hole spacing'])), 1.); ex, ey = sub(mul(W, .5), inset), sub(mul(Ln, .5), inset); dx, dy = div(mul(ex, 2.), hxn), div(mul(ey, 2.), hyn); on = mul(gi['Holes'], close)
    spots = join(q, *[row(mul(on, add(hxn, 1.)), q.xyz(mul(ex, -1.), mul(ey, k), 0.), q.xyz(dx, 0., 0.)) for k in (-1., 1.)], *[row(mul(on, sub(hyn, 1.)), q.xyz(mul(ex, k), add(mul(ey, -1.), dy), 0.), q.xyz(0., dy, 0.)) for k in (-1., 1.)])
    cy = q.N('GeometryNodeMeshCylinder'); q.L(pick(lvl, 40., 12., 6.), cy.inputs['Vertices']); q.L(mul(gi['Hole size'], .5), cy.inputs['Radius']); q.L(fat(20.), cy.inputs['Depth']); pegs = real(put(spots, cy.outputs[0]))
    def cut(geo):
        b = q.N('GeometryNodeMeshBoolean', operation='DIFFERENCE', solver='MANIFOLD'); q.L(geo, b.inputs[0]); q.L(pegs, b.inputs[1]); return swap(q, on, geo, b.outputs[0])
    side, ends = swap(q, hemmed, None, side), swap(q, hemmed, None, ends)
    sheet, seams, side, ends = (cut(v) for v in (sheet, seams, side, ends))
    # patches, square to the weave, away from the edges
    pt = row(mul(gi['Patches'], close), q.xyz(0., 0., 0.), q.xyz(0., 0., 0.)); ix = q.N('GeometryNodeInputIndex').outputs[0]
    def each(i, a, b, seed=0.):
        n = q.N('FunctionNodeRandomValue', data_type='FLOAT'); w = [v for v in n.inputs if v.type == 'VALUE']; w[0].default_value, w[1].default_value = a, b; q.L(ix, n.inputs['ID']); q.L(add(mul(gi['Seed'], 31.), i), n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    pt = q.move(pt, q.xyz(mul(each(1., -.36, .36), W), mul(each(2., -.38, .38), Ln), 0.)); eu = q.N('FunctionNodeEulerToRotation'); q.L(q.xyz(0., 0., each(3., -.09, .09)), eu.inputs[0]); P = gi['Patch size']; ps = q.xyz(each(4., .7, 1.2), each(5., .6, 1.1), 1.); patches = real(put(pt, slab(P, P, fat(3.6), pick(lvl, .004, .02, .1), pick(lvl, .004, .02, .1), .5), eu.outputs[0], ps))
    # stitches: small slivers right through the cloth, so they show on both sides
    def line(a, b): n = q.N('GeometryNodeCurvePrimitiveLine'); q.L(a, n.inputs['Start']); q.L(b, n.inputs['End']); return n.outputs[0]
    def rect(w, h): n = q.N('GeometryNodeCurvePrimitiveQuadrilateral'); q.L(w, n.inputs['Width']); q.L(h, n.inputs['Height']); return n.outputs[0]
    half = mul(gi['Seam'], .3); y1 = sub(mul(Ln, .5), .006); pair = join(q, *[line(q.xyz(mul(half, k), mul(y1, -1.), 0.), q.xyz(mul(half, k), y1, 0.)) for k in (-1., 1.)]); hem2 = mul(sub(gi['Hem'], .004), 2.)
    paths = [(real(put(lines, pair)), 3.3), (rect(sub(W, hem2), sub(Ln, hem2)), 3.2), (real(put(pt, rect(sub(P, .012), sub(P, .012)), eu.outputs[0], ps)), 4.4)]; made = []
    for i, (path, high) in enumerate(paths):
        cp = q.N('GeometryNodeCurveToPoints', mode='LENGTH'); q.L(path, cp.inputs[0]); q.L(gi['Stitch'], cp.inputs['Length']); al = q.N('FunctionNodeAlignRotationToVector', axis='X'); q.L(cp.outputs['Tangent'], al.inputs['Vector']); al2 = q.N('FunctionNodeRotateRotation', rotation_space='LOCAL'); q.L(al.outputs[0], al2.inputs[0]); e2 = q.N('FunctionNodeEulerToRotation'); q.L(q.xyz(0., 0., each(11. + i, .02, .22)), e2.inputs[0]); q.L(e2.outputs[0], al2.inputs[1])
        c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); q.L(pick(lvl, 6., 2., 2.), c.inputs[1]); q.L(pick(lvl, 4., 2., 2.), c.inputs[2]); q.L(pick(lvl, 3., 2., 2.), c.inputs[3]); rx = sub(1., mul(pos[0], pos[0], 3.2)); rr = m('SQRT', mx(sub(1., mul(pos[1], pos[1], 2.4)), .1)); shape = q.move(c.outputs[0], q.xyz(pos[0], mul(pos[1], add(.4, mul(rx, .6))), mul(pos[2], rx, rr) if False else mul(pos[2], add(.55, mul(rx, .45)), rr)))
        st = put(cp.outputs[0], shape, al2.outputs[0], q.xyz(mul(gi['Stitch'], each(15. + i, .55, .74)), .0013, add(fat(high), .0005))); made.append(swap(q, mul(close, hemmed) if i == 1 else close, None, real(st)))
    # the bound edge of each hole: a ring of stitches side by side
    ci = q.N('GeometryNodeCurvePrimitiveCircle'); q.L(pick(lvl, 132., 14., 6.), ci.inputs['Resolution']); q.L(add(mul(gi['Hole size'], .5), .0016), ci.inputs['Radius']); ca, C = q.keep(ci.outputs[0], dict(f=q.N('GeometryNodeSplineParameter').outputs['Factor'])); pc = q.N('GeometryNodeCurvePrimitiveCircle'); q.L(pick(lvl, 14., 6., 4.), pc.inputs['Resolution']); pc.inputs['Radius'].default_value = 1.; ow = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); pr = q.move(pc.outputs[0], q.xyz(mul(ow[0], .0028), mul(ow[1], add(fat(1.35), .0011)), 0.))
    cm = q.N('GeometryNodeCurveToMesh'); q.L(ca, cm.inputs['Curve']); q.L(pr, cm.inputs['Profile Curve']); bump = mul(hero, q.ab(m('SINE', mul(C['f'], 22., tau, .5)))); n = q.N('GeometryNodeSetPosition'); q.L(cm.outputs[0], n.inputs['Geometry']); sc = q.N('ShaderNodeVectorMath', operation='SCALE'); q.L(q.N('GeometryNodeInputNormal').outputs[0], sc.inputs[0]); q.L(mul(sub(q.pw(bump, .5), 1.), hero, .0006), sc.inputs['Scale']); q.L(sc.outputs[0], n.inputs['Offset']); rings = real(put(spots, n.outputs[0]))
    # finish: unevenness moves everything together, so the sewing stays on the cloth
    rel = (pos[0], pos[1], 0.); cloth, thread = join(q, sheet, seams, side, ends, patches), join(q, *made, rings); tone = m('FRACT', mul(m('SINE', mul(add(m('FLOOR', div(add(pos[0], mul(W, .5)), sw)), 1., gi['Seed']), 12.9898)), 43758.5)); byseam = mul(q.ab(sub(m('FRACT', add(div(add(pos[0], mul(W, .5)), sw), .5)), .5)), sw); near = mn(sub(mul(W, .5), q.ab(pos[0])), sub(mul(Ln, .5), q.ab(pos[1]))); blot = add(.5, mul(noise(rel, 1.7, 5., 61.), .5))
    # woven stripes: above 0.5 is inside one. The edge stays crisp because the value slopes evenly across it
    band = lambda d, wide: cl(add(.5, div(sub(mul(wide, .5), d), .06))); fromend = sub(mul(Ln, .5), q.ab(pos[1])); stripe = mul(lined, band(q.ab(sub(fromend, add(gi['Stripe place'], mul(gi['Stripe'], .5)))), gi['Stripe']))
    first = add(gi['Stripe place'], gi['Stripe'], .045); up_ = sub(sub(mul(Ln, .5), mul(pos[1], -1.)), first); nth = q.cl(m('ROUND', div(up_, .042)), 0., mx(sub(gi['Points'], 1.), 0.)); short = q.ab(sub(sub(mul(W, .5), pos[0]), .062)); points = mul(q.gt(gi['Points'], .5), mn(band(q.ab(sub(up_, mul(nth, .042))), .013), band(short, .1))); stripe = mx(stripe, points)
    def dress(geo, mat):
        geo = q.store(geo, 'UVMap', q.xyz(pos[1], pos[0], 0.), 'FLOAT2', 'CORNER')
        for name, v in dict(tone=tone, grime=mul(gi['Dirt'], cl(add(mul(ease(blot, .35, .8), .6), mul(sub(1., ease(near, 0., .3)), .55), mul(q.gauss(div(byseam, .011)), .35)))), cavity=mul(pos[0], 0.), stripe=stripe).items(): geo = q.store(geo, name, v)
        return q.paint(geo, mat)
    geo = join(q, dress(cloth, 'Cloth'), dress(thread, 'Thread')); up = mul(gi['Creases'], add(mul(noise(rel, 3.1, 3., 71.), .006), mul(noise(rel, 16., 3., 73.), .0011, close), mul(noise((mul(pos[0], .35), pos[1], 0.), 55., 2., 79.), .0022, close, q.gauss(div(byseam, .022))))); geo = q.move(geo, q.xyz(pos[0], pos[1], add(pos[2], up)))
    # rounded corners and wavy edges, last, so that everything follows
    R = mx(gi['Rounded corners'], 1e-5); a, b = (mx(div(sub(q.ab(pos[i]), sub(mul(s_, .5), R)), R), 0.) for i, s_ in enumerate((W, Ln))); a1, b1 = mn(a, 1.), mn(b, 1.); sg = lambda v: m('SIGN', v); on_ = q.gt(gi['Rounded corners'], 0.)
    ax = mul(a1, sub(1., m('SQRT', sub(1., mul(b1, b1, .5)))), R, on_); by = mul(b1, sub(1., m('SQRT', sub(1., mul(a1, a1, .5)))), R, on_); wx = mul(gi['Wavy edges'], add(mul(noise((pos[1], 0., 0.), 2.3, 3., 91.), .011), mul(noise((pos[1], 3., 0.), 19., 3., 93.), .0022)), ease(q.ab(pos[0]), mul(W, .2), mul(W, .5))); wy = mul(gi['Wavy edges'], add(mul(noise((pos[0], 0., 5.), 2.9, 3., 95.), .010), mul(noise((pos[0], 7., 0.), 19., 3., 97.), .0022)), ease(q.ab(pos[1]), mul(Ln, .3), mul(Ln, .5)))
    geo = q.move(geo, q.xyz(add(sub(pos[0], mul(sg(pos[0]), ax)), wx), add(sub(pos[1], mul(sg(pos[1]), by)), wy), pos[2]))
    q.finish(geo, q.gt(t, 0.), .9); menu.default_value = 'Hero'; return g

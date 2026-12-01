#!/usr/bin/env python3
"""NeX-IOGas gas chamber: screw-lid cylinder with O-ring seal, 2x PC8-02 fittings (+ MQ-136 port).

Run: ~/.local/share/3d-print-skill/venv/bin/python gas_chamber.py [mq100|mini55]
  mq100  (default) OD100 with MQ-136 port   -> gas_chamber_*.stl
  mini55           OD55, inlet + outlet only -> gas_chamber55_*.stl
Writes body/lid/neck-ring STLs (print pose, Z min = 0) and an assembly STEP next to this file.

Section (Z up, assembled). Every wall is 2 mm (normal) except the 2.4 mm neck under the thread.

        outlet PC8-02 (R1/4)      MQ-136 (PCB on the lid top, steel can in a 9 mm sleeve)
        ┌────╫──────────────────────╫────┐  lid ceiling 2.4 (3.6 over the O-ring), skirt 2.4
        │▓  ╫ [O-ring 110x3 in lid]  ╫  ▓│  rim top (bevelled 45 deg to 6 mm wide) presses O-ring
        │▓ boss                         ▓│  thread P4, 45 deg flanks (no support)
        ╞═╗ neck wall 2.4               ╔═╡
        │  ╲ 45 deg conical shoulder, 2 mm ╱│
        │                                  │  body OD130, wall 2, floor 2
        ═│ inlet PC8-02 (R1/4) on flat boss │
        └──────────────────────────────────┘  boss reaches the bed
"""
import math
import sys
from pathlib import Path

import cadquery as cq

# === CONSTRAINTS ===
# [Fixed] PC8-02: R 1/4 male, ISO 7: major 13.157, minor 11.445, P 1.337, taper 1:16, ~10 mm long,
# hex 14 AF / 16.2 AC. Printed 19 TPI threads leak, so the brass taper cuts its own thread in a
# tapered pilot. 11.2 straight was tested too small (FDM holes print ~0.2-0.3 under): the pilot now
# matches the 1:16 taper, mouth 12.4 -> 11.8 at 10 mm, ~0.4-0.5 mm thread bite per side after shrink.
fit_d_mouth, fit_d_deep, fit_len_min, fit_hex_ac = 12.4, 11.8, 10.0, 16.2
# [Fixed, MEASURE] MQ-136 steel can (ring) OD; hole = +0.4. The can hangs ~5 mm under the PCB on its
# pins, so the PCB rests on the lid top and the hole is a sleeve: pin gap + 4 mm gripping the can,
# sealed with an RTV fillet from inside. MQ module PCB ~32 x 22 must clear the outlet fitting hex.
mq_d, mq_pcb_half = 20.0, 16.0
mq_pin_gap, mq_engage, mq_wall = 5.0, 4.0, 2.4
# [Fixed] O-ring NBR 110 x 3 (ID x CS), face seal, internal pressure -> groove OD = O-ring OD
oring_id, oring_cs = 80.0, 3.0
groove_w, groove_depth = 4.0, 2.3  # 23% squeeze
# [Minimum] walls: 2 kPa hoop stress = P r / t = 2e3*0.063/0.002 = 63 kPa << PETG 50 MPa.
# Gas-tightness, not strength, sets it: 2.0 mm = 5 solid perimeters of 0.42.
wall, floor_t = 2.0, 2.0
neck_wall = 2.4
# [Free] envelope, OD 100 (user), ~0.6 L
body_od, z_s = 100.0, 70.0          # z_s = top of straight wall, conical shoulder starts here
# thread: P4, 45 deg flanks. O-ring squeeze ~500 N over ~1100 mm2 of shear -> <0.5 MPa.
pitch, t_depth, tip_hw = 4.0, 1.5, 0.3
r_core = 44.5                       # thread root radius; major = 46.0
thread_len = 12.0                   # 3 turns
clr = 0.35                          # [Fixed] radial print clearance lid/body
rim_w = 6.0                         # rim top width (O-ring land)
# lid
skirt_t, ceil_t = 2.4, 3.6
ceil_mid = 2.4                      # ceiling inside the seal: 2 kPa over r52 -> ~0.1 mm deflection
mq_xy, out_xy = (-12.0, 0.0), (16.0, 0.0)
out_boss_d = 20.0
# inlet
inlet_z, inlet_boss_w, inlet_proud = 11.0, 18.0, 8.0
n_ribs, prefix = 30, "gas_chamber"

VARIANTS = {
    "mq100": {},
    # OD55, ~0.1 L, no MQ port; O-ring NBR 36 x 3; outlet in the lid centre
    "mini55": dict(body_od=55.0, z_s=50.0, r_core=22.0, oring_id=36.0, mq_d=None, out_xy=(0.0, 0.0),
                   n_ribs=20, prefix="gas_chamber55"),
}
variant = sys.argv[1] if len(sys.argv) > 1 else "mq100"
globals().update(VARIANTS[variant])

R = body_od / 2
r_in = R - wall
r_maj = r_core + t_depth
neck_in = r_core - neck_wall
rim_in = r_core - rim_w
groove_ro = (oring_id + 2 * oring_cs) / 2
groove_ri = groove_ro - groove_w
z_cone_top = z_s + (R - r_core)                       # outer shoulder top
z_i0 = z_s - (wall * math.sqrt(2) - wall)             # inner cone start (2 mm normal thickness)
z_i1 = z_i0 + (r_in - neck_in)                        # inner cone top
skirt_z0 = z_cone_top + 0.5
thread_z0 = skirt_z0
H = thread_z0 + thread_len + (tip_hw + t_depth) + 1.0  # top tooth ends 1 mm under the rim
bevel_h = neck_in - rim_in                            # 45 deg inner bevel up to the rim
lid_r = r_maj + clr + skirt_t
H_top = H + ceil_t
inlet_face_x = -(R + inlet_proud)

# === CONSTRAINT VALIDATION ===
assert tip_hw + t_depth < pitch / 2, "teeth overlap"
assert tip_hw + t_depth - clr + clr * math.sqrt(2) < pitch / 2, "cutter teeth overlap"
assert rim_in + 0.5 <= groove_ri and groove_ro <= r_core - 1.0, "O-ring groove must sit on the rim"
assert H - bevel_h > z_i1 + 3, "neck too short for the bevel"
assert lid_r < R, "lid wider than body"
assert groove_depth <= ceil_t - 1.2, "ceiling too thin over groove"
ports = [(out_xy, out_boss_d)] + ([(mq_xy, mq_d + 0.4 + 2 * mq_wall)] if mq_d else [])
for (x, y), d in ports:
    assert math.hypot(x, y) + d / 2 < rim_in - 3, "lid port outside the seal / hits neck"
if mq_d:
    assert math.dist(mq_xy, out_xy) > mq_pcb_half + fit_hex_ac / 2 + 2, "MQ PCB hits outlet fitting"
assert inlet_proud + wall >= fit_len_min
assert inlet_z - fit_d_mouth / 2 > floor_t + 1
assert inlet_boss_w > fit_hex_ac


# === MODEL ===
def cyl(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


def thread(z0, length, r_root, hw_root, r_tip, hw_tip, root_in=0.6):
    """Helical tooth swept along a helix of radius r_root, profile in the XZ plane at angle 0."""
    helix = cq.Wire.makeHelix(pitch, length, r_root, center=cq.Vector(0, 0, z0))
    pts = [(r_root - root_in, z0 - hw_root), (r_root, z0 - hw_root), (r_tip, z0 - hw_tip),
           (r_tip, z0 + hw_tip), (r_root, z0 + hw_root), (r_root - root_in, z0 + hw_root)]
    return cq.Workplane("XZ").polyline(pts).close().sweep(cq.Workplane().add(helix), isFrenet=True)


def fit_hole(p, d, through):
    """Tapered PC8-02 pilot: mouth at p, axis d (unit), runs `through` mm past the mouth."""
    p, v = cq.Vector(*p), cq.Vector(*d)
    cone = cq.Solid.makeCone(fit_d_mouth / 2, fit_d_deep / 2, fit_len_min, p, v)
    tail = cq.Solid.makeCylinder(fit_d_deep / 2, through, p, v)
    lead = cq.Solid.makeCylinder(fit_d_mouth / 2, 2, p - v * 2, v)
    return cq.Workplane().add(cone.fuse(tail, lead))


def revolve(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


# body: one revolved wall section. Neck outer 0.05 under the thread root so OCC fuse
# never sees the tooth's root vertices lying on the cylinder face.
rn = r_core - 0.05
body_sec = [(0, 0), (R, 0), (R, z_s), (rn, z_cone_top), (rn, H), (rim_in, H), (neck_in, H - bevel_h),
            (neck_in, z_i1), (r_in, z_i0), (r_in, floor_t), (0, floor_t)]
body = revolve(body_sec).union(thread(thread_z0, thread_len, r_core, tip_hw + t_depth, r_maj, tip_hw))
inlet_boss = (cq.Workplane("XY").box(abs(inlet_face_x) - (r_in + 1), inlet_boss_w, inlet_z + 9, centered=False)
              .translate((inlet_face_x, -inlet_boss_w / 2, 0)))
body = body.union(inlet_boss).cut(cyl(r_in - 0.01, floor_t, z_s - 5))  # keep the boss out of the cavity
body = body.cut(fit_hole((inlet_face_x, 0, inlet_z), (1, 0, 0), abs(inlet_face_x) - r_in + 3))

# lid: blank + grip ribs - bore - thread cutter - O-ring groove - ports
ribs = None
for i in range(n_ribs):
    a = 2 * math.pi * i / n_ribs
    rib = cyl(1.5, skirt_z0, H_top, lid_r * math.cos(a), lid_r * math.sin(a))
    ribs = rib if ribs is None else ribs.union(rib)
lid = cyl(lid_r, skirt_z0, H_top).union(ribs)
s2 = clr * math.sqrt(2)
# same helix phase as the body thread, ends where it ends (no boolean trim: OCC mis-cuts trimmed sweeps)
cutter = thread(thread_z0 - pitch, thread_len + pitch, r_core + clr, tip_hw + t_depth - clr + s2, r_maj + clr, tip_hw + s2 - clr)
lid = lid.cut(cyl(r_core + clr + 0.05, skirt_z0 - 1, H)).cut(cutter)
lid = lid.cut(cyl(groove_ro, H - 1, H + groove_depth).cut(cyl(groove_ri, H - 2, H + 3)))
z_ceil = H + ceil_t - ceil_mid  # underside of the thin centre ceiling
lid = lid.cut(cyl(rim_in - 1.5, H - 1, z_ceil))  # thin centre, recess faces up when printed
# bosses run 0.5 into the ceiling: ending at H left them floating under the recess (printed boss snapped off)
lid = lid.union(cyl(out_boss_d / 2, H - (fit_len_min - ceil_t + 0.5), z_ceil + 0.5, *out_xy))
if mq_d:
    mq_z0 = H_top - mq_pin_gap - mq_engage
    lid = lid.union(cyl((mq_d + 0.4) / 2 + mq_wall, mq_z0, z_ceil + 0.5, *mq_xy))
    lid = lid.cut(cyl((mq_d + 0.4) / 2, mq_z0 - 1, H_top + 1, *mq_xy))
lid = lid.cut(fit_hole((*out_xy, H_top), (0, 0, -1), fit_len_min + 3))

B, L = body.val(), lid.val()

# === CUT VERIFICATION ===
def inside(s, x, y, z):
    return s.isInside(cq.Vector(x, y, z))


def ray_clear(s, p0, p1, step=0.5):
    n = int(math.dist(p0, p1) / step) + 1
    return all(not inside(s, *[a + (b - a) * i / n for a, b in zip(p0, p1)]) for i in range(n + 1))


mid_groove = (groove_ri + groove_ro) / 2
checks = {
    "body valid": B.isValid(),
    "lid valid": L.isValid(),
    "body is one solid": len(body.solids().vals()) == 1,
    "lid is one solid (no floating boss)": len(lid.solids().vals()) == 1,
    "outlet boss joined to ceiling": inside(L, out_xy[0] + fit_d_mouth / 2 + 2, out_xy[1], z_ceil - 0.2),
    "inlet hole clear (outside -> cavity)": ray_clear(B, (inlet_face_x - 2, 0, inlet_z), (-r_in + 2, 0, inlet_z)),
    "inlet boss wall solid": inside(B, inlet_face_x + 2, fit_d_mouth / 2 + 1.5, inlet_z),
    "inlet pilot = taper": not inside(B, inlet_face_x + 0.3, fit_d_mouth / 2 - 0.1, inlet_z)
                          and inside(B, inlet_face_x + fit_len_min - 0.3, fit_d_mouth / 2 - 0.1, inlet_z),
    "floor solid": inside(B, 0, 0, floor_t / 2),
    "body wall solid": inside(B, R - wall / 2, 0, 40),
    "shoulder wall solid": inside(B, (R + r_core) / 2 - 1.0, 0, (z_s + z_cone_top) / 2),
    "neck wall solid": inside(B, (r_core + neck_in) / 2, 0, (z_i1 + H - bevel_h) / 2),
    "cavity empty": not inside(B, 0, 0, 40),
    "rim solid under O-ring": inside(B, mid_groove, 0, H - 0.5),
    "body thread present": inside(B, r_maj - 0.3, 0, thread_z0),
    "outlet hole clear": ray_clear(L, (*out_xy, H - fit_len_min - 2), (*out_xy, H_top + 2)),
    "outlet boss wall solid": inside(L, out_xy[0] + fit_d_mouth / 2 + 2, 0, H - 4),
    "O-ring groove empty": not inside(L, 0, mid_groove, H + 1),
    "ceiling solid above groove": inside(L, 0, mid_groove, H + groove_depth + 0.6),
    "centre ceiling solid": inside(L, 0, rim_in - 3, H_top - ceil_mid / 2),
    "centre recess empty": not inside(L, 0, rim_in - 3, H + 0.5),
    "lid thread present": inside(L, r_core + clr + 0.3, 0, thread_z0 + pitch / 2),
}
if mq_d:
    checks["MQ hole clear"] = ray_clear(L, (*mq_xy, mq_z0 - 2), (*mq_xy, H_top + 2))
    checks["MQ sleeve wall solid"] = inside(L, mq_xy[0] - (mq_d + 0.4) / 2 - mq_wall / 2, 0, mq_z0 + 1)
interf = B.intersect(L).Volume()
checks[f"lid/body interference {interf:.3f} mm3 < 1"] = interf < 1.0
bad = [k for k, v in checks.items() if not v]
for k, v in checks.items():
    print(("PASS " if v else "FAIL ") + k)
assert not bad, f"failed: {bad}"

closed = revolve([(0, floor_t), (r_in, floor_t), (r_in, z_i0), (neck_in, z_i1), (neck_in, H - bevel_h),
                  (rim_in, H), (0, H)]).val()
bb_b, bb_l = B.BoundingBox(), L.BoundingBox()
print(f"[{variant}] inner volume {closed.Volume() / 1e6:.2f} L | solid: body {B.Volume() / 1e3:.0f} cm3, lid {L.Volume() / 1e3:.0f} cm3"
      f" (~{1.27 * (B.Volume() + L.Volume()) / 1e3:.0f} g PETG if 100% solid)")
print(f"body {bb_b.xlen:.1f} x {bb_b.ylen:.1f} x {bb_b.zlen:.1f} | lid {bb_l.xlen:.1f} x {bb_l.ylen:.1f} x {bb_l.zlen:.1f} mm")
print(f"O-ring NBR {oring_id:.0f} x {oring_cs:.0f} | groove d{2*groove_ri:.0f}-{2*groove_ro:.0f} x {groove_depth} on rim "
      f"d{2*rim_in:.0f}-{2*r_core:.0f} | fitting pilot {fit_d_mouth}->{fit_d_deep} x {fit_len_min}")
if mq_d:
    print(f"MQ hole {mq_d+0.4:.1f} | MQ sleeve {mq_pin_gap + mq_engage:.0f} mm long (can gripped {mq_engage:.0f} mm), sleeve edge r="
          f"{math.hypot(*mq_xy) + mq_d / 2 + 0.2 + mq_wall:.1f} < rim r{rim_in:.1f}; PCB edge to fitting hex "
          f"{math.dist(mq_xy, out_xy) - mq_pcb_half - fit_hex_ac / 2:.1f} mm")
for bb in (bb_b, bb_l):
    assert max(bb.xlen, bb.ylen, bb.zlen) <= 180, "exceeds A1 mini bed"

# === EXPORT (print pose, Z min = 0) ===
out = Path(__file__).parent
lid_print = L.rotate(cq.Vector(), cq.Vector(1, 0, 0), 180)
lid_print = lid_print.translate(cq.Vector(0, 0, -lid_print.BoundingBox().zmin))
neck_ring = B.intersect(cyl(body_od, z_s - 2, H + 1).val())
neck_ring = neck_ring.translate(cq.Vector(0, 0, -neck_ring.BoundingBox().zmin))
for name, shape in (("body", B), ("lid", lid_print), ("neck_test_ring", neck_ring)):
    cq.exporters.export(shape, str(out / f"{prefix}_{name}.stl"), tolerance=0.03, angularTolerance=0.1)
cq.exporters.export(cq.Workplane().add(B).add(L), str(out / f"{prefix}_assembly.step"))
print("exported to", out)

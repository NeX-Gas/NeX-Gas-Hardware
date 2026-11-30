#!/usr/bin/env python3
"""NeX-IOGas gas chamber: screw-lid cylinder with O-ring seal, MQ-136 port, 2x PC8-02 fittings.

Run: ~/.local/share/3d-print-skill/venv/bin/python gas_chamber.py
Writes body/lid/neck-ring STLs (print pose, Z min = 0) and an assembly STEP next to this file.

Section (Z up, assembled):

        outlet PC8-02 (R1/4)      MQ-136 head
   z130 ┌────╫──────────────────────╫────┐  lid ceiling 5, grip ribs outside
   z125 │▓▓ ╫  [O-ring 100x3 in lid] ╫ ▓▓│  rim top presses O-ring (face seal)
        │▓▓ boss                      ▓▓│  thread P6, 45 deg flanks (prints w/o support)
   z107 ╞═══╗ neck: core d115, ID 98 ╔═══╡  lid skirt ends z108
        │    ╲ 45 deg cone (no overhang) ╱│
        │                                 │  body OD130, wall 4, floor 4
   z15 ═│ inlet PC8-02 (R1/4) on flat boss│
    z0  └─────────────────────────────────┘  boss reaches the bed
"""
import math
from pathlib import Path

import cadquery as cq

# === CONSTRAINTS ===
# [Fixed] PC8-02 fitting thread R 1/4 (ISO 7, major 13.16): tapered fitting self-cuts into a tap-drill hole
fit_d = 11.2
fit_len_min = 10.0  # [Minimum] thread engagement
# [Fixed, MEASURE] MQ-136 metal head diameter; hole = +0.4 clearance, sealed with RTV silicone
mq_d = 17.0
# [Fixed] O-ring NBR 100 x 3 (ID x CS), face seal, internal pressure -> groove OD = O-ring OD
oring_id, oring_cs = 100.0, 3.0
groove_w, groove_depth = 4.0, 2.3  # 23% squeeze
# [Free] envelope: ~1.3 L, fits A1 mini 180^3
body_od, wall, floor_t, H = 130.0, 4.0, 4.0, 125.0
# neck / thread
neck_id = 98.0
pitch, t_depth, tip_hw = 6.0, 2.4, 0.4     # 45 deg flanks
r_core = 57.6                               # thread root radius; major = 60.0
z_s = 107.0                                 # shoulder (outer step to neck)
thread_z0, thread_len = 108.0, 14.0         # body thread helix start / length
clr = 0.35                                  # [Fixed] radial print clearance lid/body
# lid
lid_od, ceil_t, skirt_z0 = 136.0, 5.0, 108.0
mq_xy, out_xy = (-22.0, 0.0), (22.0, 0.0)
out_boss_d, out_boss_h = 22.0, 8.0
# inlet
inlet_z, inlet_boss_w = 15.0, 22.0
inlet_face_x = -(body_od / 2 + 6)           # flat face 6 mm proud of the wall

r_maj = r_core + t_depth
r_in, r_neck = body_od / 2 - wall, neck_id / 2
groove_ro = (oring_id + 2 * oring_cs) / 2
groove_ri = groove_ro - groove_w
cone_h = r_in - r_neck                      # 45 deg

# === CONSTRAINT VALIDATION ===
assert tip_hw + t_depth < pitch / 2, "teeth overlap"
assert tip_hw + t_depth - clr + clr * math.sqrt(2) < pitch / 2, "cutter teeth overlap"
assert groove_ri >= r_neck - 0.01 and groove_ro < r_core, "O-ring groove must sit on the rim"
assert r_core - r_neck >= 7.5, "rim too narrow"
assert z_s - cone_h > floor_t + 20
assert lid_od / 2 - (r_maj + clr) >= 3, "lid skirt too thin"
for (x, y), d in ((mq_xy, mq_d + 0.4), (out_xy, out_boss_d)):
    assert math.hypot(x, y) + d / 2 < r_neck - 3, "lid port outside the seal / hits neck"
assert abs(inlet_face_x) - r_in >= fit_len_min
assert inlet_z - fit_d / 2 > floor_t + 2


# === MODEL ===
def cyl(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


def thread(z0, length, r_root, hw_root, r_tip, hw_tip, root_in=0.6):
    """Helical tooth swept along a helix of radius r_root, profile in the XZ plane at angle 0."""
    helix = cq.Wire.makeHelix(pitch, length, r_root, center=cq.Vector(0, 0, z0))
    pts = [(r_root - root_in, z0 - hw_root), (r_root, z0 - hw_root), (r_tip, z0 - hw_tip),
           (r_tip, z0 + hw_tip), (r_root, z0 + hw_root), (r_root - root_in, z0 + hw_root)]
    return cq.Workplane("XZ").polyline(pts).close().sweep(cq.Workplane().add(helix), isFrenet=True)


# body: outer envelope minus revolved cavity
# core 0.05 under the thread root so the tooth's root vertices are not on the cylinder face (OCC fuse fails)
outer = cyl(body_od / 2, 0, z_s).union(cyl(r_core - 0.05, z_s - 1, H))
cavity_pts = [(0, floor_t), (r_in, floor_t), (r_in, z_s - cone_h), (r_neck, z_s), (r_neck, H + 1), (0, H + 1)]
cavity = cq.Workplane("XZ").polyline(cavity_pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
body_thread = thread(thread_z0, thread_len, r_core, tip_hw + t_depth, r_maj, tip_hw)
inlet_boss = (cq.Workplane("XY").box(abs(inlet_face_x) - (r_in + 1), inlet_boss_w, inlet_z + 11, centered=False)
              .translate((inlet_face_x, -inlet_boss_w / 2, 0)))
body = outer.union(body_thread).union(inlet_boss).cut(cavity).cut(cyl(r_maj + 5, H, H + 10))
inlet_hole = (cq.Workplane("YZ").workplane(offset=inlet_face_x - 1).center(0, inlet_z)
              .circle(fit_d / 2).extrude(abs(inlet_face_x) - r_in + 4))
body = body.cut(inlet_hole)

# lid: blank + grip ribs - bore - thread cutter - O-ring groove - ports
H_top = H + ceil_t
ribs = None
for i in range(30):
    a = 2 * math.pi * i / 30
    rib = cyl(2.0, skirt_z0, H_top, lid_od / 2 * math.cos(a), lid_od / 2 * math.sin(a))
    ribs = rib if ribs is None else ribs.union(rib)
lid = cyl(lid_od / 2, skirt_z0, H_top).union(ribs)
s2 = clr * math.sqrt(2)
# same helix phase as the body thread, ends where it ends (no boolean trim: OCC mis-cuts trimmed sweeps)
cutter = thread(thread_z0 - pitch, thread_len + pitch, r_core + clr, tip_hw + t_depth - clr + s2, r_maj + clr, tip_hw + s2 - clr)
lid = lid.cut(cyl(r_core + clr + 0.05, skirt_z0 - 1, H)).cut(cutter)
lid = lid.cut(cyl(groove_ro, H - 1, H + groove_depth).cut(cyl(groove_ri, H - 2, H + 3)))
lid = lid.union(cyl(out_boss_d / 2, H - out_boss_h, H + 0.5, *out_xy))
lid = lid.cut(cyl((mq_d + 0.4) / 2, H - 1, H_top + 1, *mq_xy))
lid = lid.cut(cyl(fit_d / 2, H - out_boss_h - 1, H_top + 1, *out_xy))

B, L = body.val(), lid.val()

# === CUT VERIFICATION ===
def inside(s, x, y, z):
    return s.isInside(cq.Vector(x, y, z))


def ray_clear(s, p0, p1, step=0.5):
    n = int(math.dist(p0, p1) / step) + 1
    return all(not inside(s, *[a + (b - a) * i / n for a, b in zip(p0, p1)]) for i in range(n + 1))


checks = {
    "body valid": B.isValid(),
    "lid valid": L.isValid(),
    "inlet hole clear (outside -> cavity)": ray_clear(B, (inlet_face_x - 2, 0, inlet_z), (-r_in + 2, 0, inlet_z)),
    "inlet boss wall solid": inside(B, inlet_face_x + 2, fit_d / 2 + 2, inlet_z),
    "floor solid": inside(B, 0, 0, floor_t / 2),
    "body wall solid": inside(B, body_od / 2 - wall / 2, 0, 50),
    "cavity empty": not inside(B, 0, 0, 60),
    "rim solid (O-ring face)": inside(B, (groove_ri + groove_ro) / 2, 0, H - 0.5),
    "body thread present": inside(B, r_maj - 0.3, 0, thread_z0),
    "MQ hole clear": ray_clear(L, (*mq_xy, H - 2), (*mq_xy, H_top + 2)),
    "outlet hole clear": ray_clear(L, (*out_xy, H - out_boss_h - 2), (*out_xy, H_top + 2)),
    "outlet boss wall solid": inside(L, out_xy[0] + fit_d / 2 + 2, 0, H - 4),
    "O-ring groove empty": not inside(L, 0, (groove_ri + groove_ro) / 2, H + 1),
    "ceiling solid above groove": inside(L, 0, (groove_ri + groove_ro) / 2, H + groove_depth + 1),
    "lid thread present": inside(L, r_core + clr + 0.3, 0, thread_z0 + pitch / 2),
}
interf = B.intersect(L).Volume()
checks[f"lid/body interference {interf:.3f} mm3 < 1"] = interf < 1.0
bad = [k for k, v in checks.items() if not v]
for k, v in checks.items():
    print(("PASS " if v else "FAIL ") + k)
assert not bad, f"failed: {bad}"

vol_l = cavity.intersect(cyl(r_in + 1, floor_t, H)).val().Volume() / 1e6
bb_b, bb_l = B.BoundingBox(), L.BoundingBox()
print(f"inner volume {vol_l:.2f} L | body {bb_b.xlen:.1f} x {bb_b.ylen:.1f} x {bb_b.zlen:.1f} | "
      f"lid {bb_l.xlen:.1f} x {bb_l.ylen:.1f} x {bb_l.zlen:.1f} mm")
print(f"O-ring NBR {oring_id:.0f} x {oring_cs:.0f} | groove {2*groove_ri:.0f}-{2*groove_ro:.0f} x {groove_depth} deep "
      f"| squeeze {100*(oring_cs-groove_depth)/oring_cs:.0f}% | MQ hole {mq_d+0.4:.1f} | fitting pilot {fit_d}")
for bb in (bb_b, bb_l):
    assert max(bb.xlen, bb.ylen, bb.zlen) <= 180, "exceeds A1 mini bed"

# === EXPORT (print pose, Z min = 0) ===
out = Path(__file__).parent
lid_print = L.rotate(cq.Vector(), cq.Vector(1, 0, 0), 180)
lid_print = lid_print.translate(cq.Vector(0, 0, -lid_print.BoundingBox().zmin))
neck_ring = B.intersect(cyl(body_od, z_s - 2, H + 1).val())
neck_ring = neck_ring.translate(cq.Vector(0, 0, -neck_ring.BoundingBox().zmin))
for name, shape in (("body", B), ("lid", lid_print), ("neck_test_ring", neck_ring)):
    cq.exporters.export(shape, str(out / f"gas_chamber_{name}.stl"), tolerance=0.03, angularTolerance=0.1)
cq.exporters.export(cq.Workplane().add(B).add(L), str(out / "gas_chamber_assembly.step"))
print("exported to", out)

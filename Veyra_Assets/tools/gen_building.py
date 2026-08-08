"""Generates the modular hardlight building system (brief section 5).

Grid contract - everything below depends on it:
  * Cell size is 4m x 4m x 4m (400 UU in Unreal).
  * Every piece's origin sits at the CENTRE of its grid cell footprint, on the
    floor plane, so a piece placed at a grid coordinate snaps with no offset.
  * Frame thickness is 0.12m and panels inset 0.02m, so adjacent pieces meet
    without z-fighting.

Pieces are built once as geometry and then re-emitted per material tier
(Lumenwood / Stoneweave / Starsteel), which is what keeps the three tiers
mesh-identical for gameplay while reading differently on screen.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import veyra_lib as V

P = V.PALETTE

CELL = 4.0
FRAME = 0.12
PANEL_T = 0.06

# tier -> (frame colour, glow colour, roughness, metallic, emissive strength)
TIERS = {
    "Lumenwood": (P["wood_warm"], P["crystal_amber"], 0.62, 0.05, 4.0),
    "Stoneweave": (P["stone_grey"], P["crystal_cyan"], 0.55, 0.10, 4.5),
    "Starsteel": (P["starsteel"], P["crystal_violet"], 0.28, 0.75, 6.0),
}


def _tier_mats(tier):
    frame_col, glow_col, rough, metal, strength = TIERS[tier]
    return (
        V.make_material("MI_Build_%s_Frame" % tier, frame_col,
                        roughness=rough, metallic=metal),
        V.make_material("MI_Build_%s_Panel" % tier, glow_col,
                        roughness=0.18, metallic=0.0,
                        emissive=glow_col, emissive_strength=strength,
                        alpha=0.55),
        V.make_material("MI_Build_%s_Node" % tier, glow_col,
                        roughness=0.10, metallic=0.0,
                        emissive=glow_col, emissive_strength=strength * 1.6),
    )


def _frame_rect(width, height, thickness=FRAME, depth=FRAME):
    """Four bars forming a rectangle in the XZ plane, centred on origin."""
    half_w, half_h = width / 2, height / 2
    return [
        V.add_box("f_bot", size=(width, depth, thickness),
                  loc=(0, 0, -half_h + thickness / 2)),
        V.add_box("f_top", size=(width, depth, thickness),
                  loc=(0, 0, half_h - thickness / 2)),
        V.add_box("f_left", size=(thickness, depth, height - thickness * 2),
                  loc=(-half_w + thickness / 2, 0, 0)),
        V.add_box("f_right", size=(thickness, depth, height - thickness * 2),
                  loc=(half_w - thickness / 2, 0, 0)),
    ]


def _nodes(points, radius=0.075):
    """Glowing connection points - the visual language for snap edges."""
    return [
        V.add_icosphere("node_%d" % i, radius=radius, subdivisions=1, loc=p)
        for i, p in enumerate(points)
    ]


def _grid_ribs(width, height, cols=3, rows=3, thickness=0.035, depth=0.05):
    """Thin energy-grid ribs across a panel."""
    ribs = []
    for c in range(1, cols):
        x = -width / 2 + width * c / cols
        ribs.append(V.add_box("rib_v%d" % c, size=(thickness, depth, height),
                              loc=(x, 0, 0)))
    for r in range(1, rows):
        z = -height / 2 + height * r / rows
        ribs.append(V.add_box("rib_h%d" % r, size=(width, depth, thickness),
                              loc=(0, 0, z)))
    return ribs


# --------------------------------------------------------------------------
# WALL family - vertical plane in XZ, origin at floor centre
# --------------------------------------------------------------------------


def wall_solid():
    frame = _frame_rect(CELL, CELL)
    panel = [V.add_box("panel", size=(CELL - FRAME * 2, PANEL_T,
                                      CELL - FRAME * 2))]
    ribs = _grid_ribs(CELL - FRAME * 2, CELL - FRAME * 2, 3, 3)
    nodes = _nodes([(-CELL / 2 + 0.1, 0, -CELL / 2 + 0.1),
                    (CELL / 2 - 0.1, 0, -CELL / 2 + 0.1),
                    (-CELL / 2 + 0.1, 0, CELL / 2 - 0.1),
                    (CELL / 2 - 0.1, 0, CELL / 2 - 0.1)])
    return frame + ribs, panel, nodes, (0, 0, CELL / 2)


def wall_door():
    """Doorway 1.6m wide x 2.4m tall, centred on the cell."""
    dw, dh = 1.6, 2.4
    side_w = (CELL - dw) / 2
    frame = _frame_rect(CELL, CELL)
    frame += [
        V.add_box("jamb_l", size=(FRAME, FRAME, dh),
                  loc=(-dw / 2 - FRAME / 2, 0, -CELL / 2 + dh / 2)),
        V.add_box("jamb_r", size=(FRAME, FRAME, dh),
                  loc=(dw / 2 + FRAME / 2, 0, -CELL / 2 + dh / 2)),
        V.add_box("lintel", size=(dw + FRAME * 2, FRAME, FRAME),
                  loc=(0, 0, -CELL / 2 + dh + FRAME / 2)),
    ]
    panel = [
        V.add_box("panel_l", size=(side_w - FRAME, PANEL_T, CELL - FRAME * 2),
                  loc=(-(dw + side_w) / 2 - FRAME / 2, 0, 0)),
        V.add_box("panel_r", size=(side_w - FRAME, PANEL_T, CELL - FRAME * 2),
                  loc=((dw + side_w) / 2 + FRAME / 2, 0, 0)),
        V.add_box("panel_over", size=(dw, PANEL_T,
                                      CELL - dh - FRAME * 2),
                  loc=(0, 0, (dh - FRAME) / 2 + 0.06)),
    ]
    nodes = _nodes([(-CELL / 2 + 0.1, 0, -CELL / 2 + 0.1),
                    (CELL / 2 - 0.1, 0, -CELL / 2 + 0.1),
                    (0, 0, -CELL / 2 + dh + FRAME)])
    return frame, panel, nodes, (0, 0, CELL / 2)


def wall_window():
    """Window aperture 2.0m x 1.6m, sill at 1.2m."""
    ww, wh, sill = 2.0, 1.6, 1.2
    frame = _frame_rect(CELL, CELL)
    frame += [
        V.add_box("sill", size=(ww + FRAME * 2, FRAME, FRAME),
                  loc=(0, 0, -CELL / 2 + sill)),
        V.add_box("head", size=(ww + FRAME * 2, FRAME, FRAME),
                  loc=(0, 0, -CELL / 2 + sill + wh)),
        V.add_box("mull_l", size=(FRAME, FRAME, wh),
                  loc=(-ww / 2 - FRAME / 2, 0, -CELL / 2 + sill + wh / 2)),
        V.add_box("mull_r", size=(FRAME, FRAME, wh),
                  loc=(ww / 2 + FRAME / 2, 0, -CELL / 2 + sill + wh / 2)),
    ]
    side_w = (CELL - ww) / 2 - FRAME
    panel = [
        V.add_box("panel_low", size=(CELL - FRAME * 2, PANEL_T, sill - FRAME),
                  loc=(0, 0, -CELL / 2 + (sill - FRAME) / 2 + FRAME / 2)),
        V.add_box("panel_high", size=(CELL - FRAME * 2, PANEL_T,
                                      CELL - sill - wh - FRAME),
                  loc=(0, 0, CELL / 2 - (CELL - sill - wh - FRAME) / 2 - FRAME / 2)),
        V.add_box("panel_side_l", size=(side_w, PANEL_T, wh),
                  loc=(-(ww + side_w) / 2 - FRAME, 0, -CELL / 2 + sill + wh / 2)),
        V.add_box("panel_side_r", size=(side_w, PANEL_T, wh),
                  loc=((ww + side_w) / 2 + FRAME, 0, -CELL / 2 + sill + wh / 2)),
    ]
    nodes = _nodes([(-ww / 2 - FRAME, 0, -CELL / 2 + sill),
                    (ww / 2 + FRAME, 0, -CELL / 2 + sill)])
    return frame, panel, nodes, (0, 0, CELL / 2)


def wall_half():
    """Half-height wall - cover piece."""
    h = CELL / 2
    frame = _frame_rect(CELL, h)
    for f in frame:
        f.location.z += -CELL / 2 + h / 2
    panel = [V.add_box("panel", size=(CELL - FRAME * 2, PANEL_T, h - FRAME * 2),
                       loc=(0, 0, -CELL / 2 + h / 2))]
    ribs = _grid_ribs(CELL - FRAME * 2, h - FRAME * 2, 3, 2)
    for r in ribs:
        r.location.z += -CELL / 2 + h / 2
    nodes = _nodes([(-CELL / 2 + 0.1, 0, -CELL / 2 + 0.1),
                    (CELL / 2 - 0.1, 0, -CELL / 2 + 0.1)])
    return frame + ribs, panel, nodes, (0, 0, h)


def wall_staircut():
    """Wall with a diagonal cut matching the ramp slope - stair transitions."""
    frame = _frame_rect(CELL, CELL)
    panel = [V.add_box("panel", size=(CELL - FRAME * 2, PANEL_T,
                                      CELL - FRAME * 2))]
    nodes = _nodes([(-CELL / 2 + 0.1, 0, -CELL / 2 + 0.1),
                    (CELL / 2 - 0.1, 0, CELL / 2 - 0.1)])
    cutter = V.add_box("cut", size=(CELL * 1.6, 1.0, CELL * 1.6),
                       loc=(CELL * 0.86, 0, -CELL * 0.86), rot=(0, 45, 0))
    return frame, panel, nodes, (0, 0, CELL / 2), cutter


# --------------------------------------------------------------------------
# FLOOR family - horizontal plane in XY
# --------------------------------------------------------------------------


def floor_solid():
    half = CELL / 2
    frame = [
        V.add_box("f_n", size=(CELL, FRAME, FRAME), loc=(0, half - FRAME / 2, 0)),
        V.add_box("f_s", size=(CELL, FRAME, FRAME), loc=(0, -half + FRAME / 2, 0)),
        V.add_box("f_e", size=(FRAME, CELL - FRAME * 2, FRAME),
                  loc=(half - FRAME / 2, 0, 0)),
        V.add_box("f_w", size=(FRAME, CELL - FRAME * 2, FRAME),
                  loc=(-half + FRAME / 2, 0, 0)),
    ]
    for c in range(1, 3):
        x = -half + CELL * c / 3
        frame.append(V.add_box("joist_%d" % c,
                               size=(0.05, CELL - FRAME * 2, 0.05), loc=(x, 0, 0)))
    panel = [V.add_box("panel", size=(CELL - FRAME * 2, CELL - FRAME * 2,
                                      PANEL_T))]
    nodes = _nodes([(-half + 0.1, -half + 0.1, 0), (half - 0.1, -half + 0.1, 0),
                    (-half + 0.1, half - 0.1, 0), (half - 0.1, half - 0.1, 0)])
    return frame, panel, nodes, (0, 0, 0)


def floor_trapdoor():
    half = CELL / 2
    hole = 1.6
    frame, panel, nodes, pivot = floor_solid()
    panel = []
    # ring of four panels around a central aperture
    band = (CELL - FRAME * 2 - hole) / 2
    offset = hole / 2 + band / 2
    panel += [
        V.add_box("p_n", size=(CELL - FRAME * 2, band, PANEL_T),
                  loc=(0, offset, 0)),
        V.add_box("p_s", size=(CELL - FRAME * 2, band, PANEL_T),
                  loc=(0, -offset, 0)),
        V.add_box("p_e", size=(band, hole, PANEL_T), loc=(offset, 0, 0)),
        V.add_box("p_w", size=(band, hole, PANEL_T), loc=(-offset, 0, 0)),
    ]
    frame.append(V.add_box("hatch_ring_n", size=(hole + 0.1, 0.06, 0.10),
                           loc=(0, hole / 2, 0.02)))
    frame.append(V.add_box("hatch_ring_s", size=(hole + 0.1, 0.06, 0.10),
                           loc=(0, -hole / 2, 0.02)))
    return frame, panel, nodes, pivot


def floor_half():
    half = CELL / 2
    frame = [
        V.add_box("f_n", size=(CELL, FRAME, FRAME), loc=(0, half - FRAME / 2, 0)),
        V.add_box("f_mid", size=(CELL, FRAME, FRAME), loc=(0, FRAME / 2, 0)),
        V.add_box("f_e", size=(FRAME, CELL / 2 - FRAME * 2, FRAME),
                  loc=(half - FRAME / 2, CELL / 4, 0)),
        V.add_box("f_w", size=(FRAME, CELL / 2 - FRAME * 2, FRAME),
                  loc=(-half + FRAME / 2, CELL / 4, 0)),
    ]
    panel = [V.add_box("panel", size=(CELL - FRAME * 2, CELL / 2 - FRAME * 2,
                                      PANEL_T), loc=(0, CELL / 4, 0))]
    nodes = _nodes([(-half + 0.1, half - 0.1, 0), (half - 0.1, half - 0.1, 0)])
    return frame, panel, nodes, (0, 0, 0)


def floor_angled():
    """Triangular connector for diagonal builds."""
    half = CELL / 2
    frame = [
        V.add_box("f_s", size=(CELL, FRAME, FRAME), loc=(0, -half + FRAME / 2, 0)),
        V.add_box("f_w", size=(FRAME, CELL, FRAME), loc=(-half + FRAME / 2, 0, 0)),
        V.add_box("f_diag", size=(CELL * 1.35, FRAME, FRAME), loc=(0, 0, 0),
                  rot=(0, 0, -45)),
    ]
    panel = [V.add_box("panel", size=(CELL - FRAME * 2, CELL - FRAME * 2,
                                      PANEL_T))]
    nodes = _nodes([(-half + 0.1, -half + 0.1, 0)])
    cutter = V.add_box("cut", size=(CELL * 1.6, CELL * 1.6, 1.0),
                       loc=(CELL * 0.85, CELL * 0.85, 0), rot=(0, 0, -45))
    return frame, panel, nodes, (0, 0, 0), cutter


# --------------------------------------------------------------------------
# RAMP family - 45 degree slope rising along +Y
# --------------------------------------------------------------------------


def ramp_standard():
    half = CELL / 2
    slope_len = CELL * (2 ** 0.5)
    frame = [
        V.add_box("stringer_l", size=(FRAME, slope_len, FRAME),
                  loc=(-half + FRAME / 2, 0, 0), rot=(45, 0, 0)),
        V.add_box("stringer_r", size=(FRAME, slope_len, FRAME),
                  loc=(half - FRAME / 2, 0, 0), rot=(45, 0, 0)),
        V.add_box("kick", size=(CELL, FRAME, FRAME),
                  loc=(0, -half + FRAME / 2, -half + FRAME / 2)),
        V.add_box("head", size=(CELL, FRAME, FRAME),
                  loc=(0, half - FRAME / 2, half - FRAME / 2)),
    ]
    panel = [V.add_box("tread", size=(CELL - FRAME * 2, slope_len, PANEL_T),
                       rot=(45, 0, 0))]
    for i in range(1, 5):
        t = i / 5.0
        frame.append(V.add_box("step_%d" % i, size=(CELL - FRAME * 2, 0.05, 0.05),
                               loc=(0, -half + CELL * t, -half + CELL * t)))
    nodes = _nodes([(-half + 0.1, -half + 0.1, -half + 0.1),
                    (half - 0.1, -half + 0.1, -half + 0.1),
                    (0, half - 0.1, half - 0.1)])
    return frame, panel, nodes, (0, 0, half)


def ramp_split():
    """Two half-width ramps side by side with a central gap."""
    half = CELL / 2
    slope_len = CELL * (2 ** 0.5)
    frame, panel, nodes = [], [], []
    for sign in (-1, 1):
        x = sign * CELL * 0.26
        frame.append(V.add_box("stringer_%d" % sign, size=(FRAME, slope_len, FRAME),
                               loc=(x + sign * 0.42, 0, 0), rot=(45, 0, 0)))
        frame.append(V.add_box("stringer_i%d" % sign, size=(FRAME, slope_len, FRAME),
                               loc=(x - sign * 0.42, 0, 0), rot=(45, 0, 0)))
        panel.append(V.add_box("tread_%d" % sign, size=(0.84, slope_len, PANEL_T),
                               loc=(x, 0, 0), rot=(45, 0, 0)))
    frame.append(V.add_box("kick", size=(CELL, FRAME, FRAME),
                           loc=(0, -half + FRAME / 2, -half + FRAME / 2)))
    nodes = _nodes([(-half + 0.1, -half + 0.1, -half + 0.1),
                    (half - 0.1, -half + 0.1, -half + 0.1)])
    return frame, panel, nodes, (0, 0, half)


def ramp_corner():
    """Quarter-turn ramp: rises while turning 90 degrees."""
    half = CELL / 2
    frame, panel = [], []
    steps = 6
    for i in range(steps):
        t = (i + 0.5) / steps
        z = -half + CELL * t
        width = CELL / steps
        panel.append(V.add_box("tread_%d" % i,
                               size=(CELL - FRAME * 2, width, PANEL_T),
                               loc=(0, -half + CELL * t, z)))
        frame.append(V.add_box("riser_%d" % i, size=(CELL - FRAME * 2, 0.05,
                                                     CELL / steps),
                               loc=(0, -half + CELL * t - width / 2,
                                    z - CELL / (steps * 2))))
    frame.append(V.add_box("rail_l", size=(FRAME, CELL * 1.42, FRAME),
                           loc=(-half + FRAME / 2, 0, 0), rot=(45, 0, 0)))
    nodes = _nodes([(-half + 0.1, -half + 0.1, -half + 0.1),
                    (0, half - 0.1, half - 0.1)])
    return frame, panel, nodes, (0, 0, half)


# --------------------------------------------------------------------------
# ROOF family
# --------------------------------------------------------------------------


def roof_pyramid():
    half = CELL / 2
    apex = 2.0
    panel = [V.add_cone("cap", radius_bottom=half * 1.414, radius_top=0.0,
                        height=apex, segments=4, loc=(0, 0, apex / 2),
                        rot=(0, 0, 45))]
    frame = [
        V.add_box("eave_n", size=(CELL, FRAME, FRAME), loc=(0, half, 0)),
        V.add_box("eave_s", size=(CELL, FRAME, FRAME), loc=(0, -half, 0)),
        V.add_box("eave_e", size=(FRAME, CELL, FRAME), loc=(half, 0, 0)),
        V.add_box("eave_w", size=(FRAME, CELL, FRAME), loc=(-half, 0, 0)),
    ]
    nodes = _nodes([(0, 0, apex + 0.1)])
    return frame, panel, nodes, (0, 0, 0)


def roof_sloped():
    half = CELL / 2
    slope_len = CELL * 1.118
    panel = [V.add_box("slope", size=(CELL, slope_len, PANEL_T),
                       loc=(0, 0, 1.0), rot=(26.57, 0, 0))]
    frame = [
        V.add_box("rafter_l", size=(FRAME, slope_len, FRAME),
                  loc=(-half + FRAME / 2, 0, 1.0), rot=(26.57, 0, 0)),
        V.add_box("rafter_r", size=(FRAME, slope_len, FRAME),
                  loc=(half - FRAME / 2, 0, 1.0), rot=(26.57, 0, 0)),
        V.add_box("eave", size=(CELL, FRAME, FRAME), loc=(0, -half, 0.0)),
        V.add_box("ridge", size=(CELL, FRAME, FRAME), loc=(0, half, 2.0)),
    ]
    nodes = _nodes([(-half + 0.1, half, 2.0), (half - 0.1, half, 2.0)])
    return frame, panel, nodes, (0, 0, 0)


def roof_flat():
    half = CELL / 2
    panel = [V.add_box("deck", size=(CELL - FRAME * 2, CELL - FRAME * 2,
                                     PANEL_T), loc=(0, 0, 0.1))]
    frame = [
        V.add_box("parapet_n", size=(CELL, FRAME, 0.5), loc=(0, half, 0.25)),
        V.add_box("parapet_s", size=(CELL, FRAME, 0.5), loc=(0, -half, 0.25)),
        V.add_box("parapet_e", size=(FRAME, CELL, 0.5), loc=(half, 0, 0.25)),
        V.add_box("parapet_w", size=(FRAME, CELL, 0.5), loc=(-half, 0, 0.25)),
    ]
    nodes = _nodes([(-half + 0.1, -half + 0.1, 0.5), (half - 0.1, half - 0.1, 0.5)])
    return frame, panel, nodes, (0, 0, 0)


def roof_corner():
    half = CELL / 2
    panel = [V.add_box("slope_a", size=(CELL, CELL * 1.118, PANEL_T),
                       loc=(0, 0, 1.0), rot=(26.57, 0, 0)),
             V.add_box("slope_b", size=(CELL * 1.118, CELL, PANEL_T),
                       loc=(0, 0, 1.0), rot=(0, 26.57, 0))]
    frame = [
        V.add_box("hip", size=(FRAME, CELL * 1.5, FRAME), loc=(0, 0, 1.0),
                  rot=(26.57, 0, 45)),
        V.add_box("eave_s", size=(CELL, FRAME, FRAME), loc=(0, -half, 0)),
        V.add_box("eave_w", size=(FRAME, CELL, FRAME), loc=(-half, 0, 0)),
    ]
    nodes = _nodes([(half - 0.1, half - 0.1, 2.0)])
    return frame, panel, nodes, (0, 0, 0)


# --------------------------------------------------------------------------
# ARCH family - open frames, no fill panel
# --------------------------------------------------------------------------


def arch_open():
    frame = _frame_rect(CELL, CELL, thickness=0.22, depth=0.30)
    frame.append(V.add_box("key", size=(0.5, 0.34, 0.26), loc=(0, 0, CELL / 2 - 0.28)))
    for sign in (-1, 1):
        frame.append(V.add_box("brace_%d" % sign, size=(1.1, 0.28, 0.20),
                               loc=(sign * (CELL / 2 - 0.6), 0, CELL / 2 - 0.58),
                               rot=(0, sign * 38, 0)))
    nodes = _nodes([(-CELL / 2 + 0.15, 0, -CELL / 2 + 0.15),
                    (CELL / 2 - 0.15, 0, -CELL / 2 + 0.15),
                    (0, 0, CELL / 2 - 0.15)], radius=0.09)
    return frame, [], nodes, (0, 0, CELL / 2)


def arch_window():
    frame = _frame_rect(CELL, CELL, thickness=0.20, depth=0.28)
    frame += [
        V.add_box("mull_v", size=(0.12, 0.24, CELL - 0.4), loc=(0, 0, 0)),
        V.add_box("mull_h", size=(CELL - 0.4, 0.24, 0.12), loc=(0, 0, 0)),
    ]
    panel = [V.add_box("glaze", size=(CELL - 0.4, 0.05, CELL - 0.4))]
    nodes = _nodes([(0, 0, 0)], radius=0.10)
    return frame, panel, nodes, (0, 0, CELL / 2)


def arch_half():
    """Half-width arch for narrow spans."""
    w = CELL / 2
    frame = _frame_rect(w, CELL, thickness=0.20, depth=0.28)
    for f in frame:
        f.location.x += -CELL / 4
    frame.append(V.add_box("key", size=(0.4, 0.30, 0.22),
                           loc=(-CELL / 4, 0, CELL / 2 - 0.26)))
    nodes = _nodes([(-CELL / 2 + 0.15, 0, -CELL / 2 + 0.15),
                    (-0.15, 0, -CELL / 2 + 0.15)], radius=0.09)
    return frame, [], nodes, (0, 0, CELL / 2)


def arch_reinforced():
    frame = _frame_rect(CELL, CELL, thickness=0.30, depth=0.42)
    for sign in (-1, 1):
        frame.append(V.add_box("buttress_%d" % sign, size=(0.34, 0.34, CELL * 0.7),
                               loc=(sign * (CELL / 2 - 0.17), 0.30,
                                    -CELL / 2 + CELL * 0.35)))
        frame.append(V.add_box("strut_%d" % sign, size=(1.4, 0.30, 0.24),
                               loc=(sign * (CELL / 2 - 0.75), 0, CELL / 2 - 0.7),
                               rot=(0, sign * 42, 0)))
    frame.append(V.add_box("lintel", size=(CELL + 0.3, 0.46, 0.34),
                           loc=(0, 0, CELL / 2 - 0.17)))
    nodes = _nodes([(-CELL / 2 + 0.2, 0, -CELL / 2 + 0.2),
                    (CELL / 2 - 0.2, 0, -CELL / 2 + 0.2),
                    (0, 0, CELL / 2 - 0.4)], radius=0.10)
    return frame, [], nodes, (0, 0, CELL / 2)


PIECES = [
    ("Wall", "Solid", wall_solid, "box"),
    ("Wall", "Door", wall_door, "parts"),
    ("Wall", "Window", wall_window, "parts"),
    ("Wall", "Half", wall_half, "box"),
    ("Wall", "StairCut", wall_staircut, "hull"),
    ("Floor", "Solid", floor_solid, "box"),
    ("Floor", "TrapDoor", floor_trapdoor, "parts"),
    ("Floor", "Half", floor_half, "box"),
    ("Floor", "Angled", floor_angled, "hull"),
    ("Ramp", "Standard", ramp_standard, "hull"),
    ("Ramp", "Split", ramp_split, "hull"),
    ("Ramp", "Corner", ramp_corner, "hull"),
    ("Roof", "Pyramid", roof_pyramid, "hull"),
    ("Roof", "Sloped", roof_sloped, "hull"),
    ("Roof", "Flat", roof_flat, "box"),
    ("Roof", "Corner", roof_corner, "hull"),
    ("Arch", "Open", arch_open, "parts"),
    ("Arch", "Window", arch_window, "parts"),
    ("Arch", "Half", arch_half, "parts"),
    ("Arch", "Reinforced", arch_reinforced, "parts"),
]


def build(out_root, manifest):
    print("\n=== BUILDING SYSTEM (%d pieces x %d tiers) ==="
          % (len(PIECES), len(TIERS)))

    for family, variant, builder, collision in PIECES:
        for tier in TIERS:
            V.reset_scene()
            V.set_detail(1.0)
            frame_mat, panel_mat, node_mat = _tier_mats(tier)

            result = builder()
            cutter = result[4] if len(result) > 4 else None
            frame_parts, panel_parts, node_parts, pivot = result[:4]

            name = "SM_Build_%s_%s_%s" % (family, variant, tier)

            # Build per-part collision BEFORE joining: once the parts are
            # merged into one mesh the aperture is no longer recoverable from
            # bounds, and a single box would wall off every doorway.
            precomputed = None
            if collision == "parts":
                solids = [p for p in frame_parts + panel_parts
                          if max(V.bounds(p)[1] - V.bounds(p)[0]) > 0.15]
                precomputed = [
                    V.make_ucx_box(p, "UCX_tmp_%02d" % i) for i, p in
                    enumerate(solids)
                ]

            groups = []
            if frame_parts:
                fo = V.join(frame_parts, "frame")
                V.assign_material(fo, frame_mat)
                groups.append(fo)
            if panel_parts:
                po = V.join(panel_parts, "panel")
                V.assign_material(po, panel_mat)
                groups.append(po)
            if node_parts:
                no = V.join(node_parts, "nodes")
                V.assign_material(no, node_mat)
                groups.append(no)

            piece = V.join(groups, name)
            if cutter is not None:
                V.boolean(piece, cutter, "DIFFERENCE")

            V.finalize_asset(
                piece, name, os.path.join(out_root, "Building", family),
                manifest,
                category="Building/%s" % family,
                lod_ratios=(0.6, 0.35),
                collision="precomputed" if precomputed else collision,
                collision_parts=precomputed,
                texture_res=1024,
                origin_to_base=False,
                smooth_angle=30.0,
                notes="4m grid module, %s tier. Origin at cell centre on floor "
                      "plane. Edit variant: %s." % (tier, variant),
            )


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    m = V.Manifest()
    m.merge_csv(os.path.join(root, "Documentation", "AssetManifest.csv"))
    build(root, m)
    m.write_csv(os.path.join(root, "Documentation", "AssetManifest.csv"))

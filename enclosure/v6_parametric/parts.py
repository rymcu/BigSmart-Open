"""Parametric build123d geometry builders for all six printable RodakOS enclosure parts."""

from __future__ import annotations

import math

from build123d import (
    Align,
    Axis,
    Box,
    BuildPart,
    BuildSketch,
    Cone,
    Cylinder,
    Location,
    Locations,
    Mode,
    Plane,
    Pos,
    Rectangle,
    RectangleRounded,
    Rot,
    SlotOverall,
    Solid,
    chamfer,
    extrude,
    fillet,
)

from params import EnclosureParams


def _single_solid(shape, name: str) -> Solid:
    sols = shape.solids()
    assert len(sols) == 1, f"{name}: expected 1 solid, got {len(sols)}"
    sol = sols[0]
    assert sol.is_valid, f"{name}: invalid B-rep solid"
    sol.label = name
    return sol


def _rounded_box(w: float, h: float, d: float, r: float, cx: float, cy: float, z0: float) -> Solid:
    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(z0)):
            with Locations((cx, cy)):
                RectangleRounded(w, h, r)
        extrude(amount=d)
    return bp.part.solids()[0]


def _stadium_slot(w: float, h: float, d: float, plane: Plane, radius: float | None = None) -> Solid:
    """Create a rounded-rectangle / stadium cutout solid extruded along plane normal."""
    r = min(w, h) / 2.0 - 0.05 if radius is None else min(radius, min(w, h) / 2.0 - 0.05)
    with BuildPart() as bp:
        with BuildSketch(plane):
            if radius is None and w >= h:
                SlotOverall(w, h)
            else:
                RectangleRounded(w, h, r)
        extrude(amount=d)
    return bp.part.solids()[0]


def build_front_shell(p: EnclosureParams) -> Solid:
    """Front housing (Z=[z_split, total_depth]) holding LCD, mics-keys, left ports, and mid_frame bosses."""
    cy = p.body_h / 2.0
    shell_h = p.total_depth - p.z_split
    in_w = p.body_w - 2.0 * p.wall_t
    in_h = p.body_h - 2.0 * p.wall_t
    in_r = max(1.0, p.corner_r - p.wall_t)

    # 1. Outer rounded shell with front edge fillet before internal cuts
    outer = _rounded_box(p.body_w, p.body_h, shell_h, p.corner_r, 0.0, cy, p.z_split)
    front_edges = [e for e in outer.edges() if abs(e.bounding_box().max.Z - p.total_depth) < 0.05 and abs(e.bounding_box().min.Z - p.total_depth) < 0.05]
    outer = fillet(front_edges, radius=p.outer_edge_fillet)

    # 2. Main interior cavity up to z_front_inner
    cavity = _rounded_box(in_w, in_h, p.z_front_inner - p.z_split + 0.1, in_r, 0.0, cy, p.z_split - 0.1)
    part = outer - cavity

    # 3. Female mating lip recess along perimeter at z_split .. z_split + lip_h + 0.25
    lip_rec_w = in_w + 2.0 * (p.lip_w + p.lip_gap)
    lip_rec_h = in_h + 2.0 * (p.lip_w + p.lip_gap)
    lip_rec_r = in_r + p.lip_w + p.lip_gap
    lip_recess = _rounded_box(lip_rec_w, lip_rec_h, p.lip_h + 0.35, lip_rec_r, 0.0, cy, p.z_split - 0.1)
    part = part - lip_recess

    # 4. Screen perimeter locating frame (Z=[z_mid_front, z_front_inner]) with right-side FPC notch
    scr_frame_wall = 1.6
    scr_in_w = p.screen_w + 2.0 * p.screen_xy_gap
    scr_in_h = p.screen_h + 2.0 * p.screen_xy_gap
    scr_cx = (p.screen_x0 + p.screen_x1) / 2.0
    scr_cy = (p.screen_y0 + p.screen_y1) / 2.0
    scr_outer_box = Pos(scr_cx, scr_cy, p.z_mid_front) * Box(
        scr_in_w + 2.0 * scr_frame_wall,
        scr_in_h + 2.0 * scr_frame_wall,
        p.screen_pocket_depth,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    scr_inner_box = Pos(scr_cx, scr_cy, p.z_mid_front - 0.1) * Box(
        scr_in_w, scr_in_h, p.screen_pocket_depth + 0.2,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    # Right-side FPC exit opening on the screen locating frame (keeps corners intact for support)
    fpc_notch = Pos(scr_cx + scr_in_w / 2.0 + scr_frame_wall / 2.0, scr_cy, p.z_mid_front - 0.1) * Box(
        scr_frame_wall + 1.0, 34.0, p.screen_pocket_depth + 0.2,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    scr_frame = (scr_outer_box - scr_inner_box) - fpc_notch
    # Trim any frame part that exceeds interior wall (e.g. nothing here, screen_x1=35.72 < 50.6)
    part = part + scr_frame

    # 5. Active display viewing window through front wall + 45 deg touch chamfer
    win_w = p.screen_active_w + p.screen_window_extra
    win_h = p.screen_active_h + p.screen_window_extra
    with BuildPart() as win_bp:
        with BuildSketch(Plane.XY.offset(p.z_front_inner - 0.1)):
            with Locations((p.screen_active_center_x, p.screen_active_center_y)):
                RectangleRounded(win_w, win_h, 0.8)
        extrude(amount=p.front_wall_t + 0.2)
    part = part - win_bp.part
    # Chamfer front display opening edges for finger comfort
    win_front_edges = [
        e for e in part.edges()
        if abs(e.bounding_box().max.Z - p.total_depth) < 0.05
        and abs(e.bounding_box().min.Z - p.total_depth) < 0.05
        and abs(e.bounding_box().center().X - p.screen_active_center_x) < win_w / 2.0 + 1.0
        and p.screen_active_center_y - win_h / 2.0 - 1.0 < e.bounding_box().center().Y < p.screen_active_center_y + win_h / 2.0 + 1.0
        and e.bounding_box().size.X < win_w + 2.0
    ]
    if win_front_edges:
        part = chamfer(win_front_edges, length=p.screen_window_chamfer)

    # 6. mics-keys bosses (3x M2, OD <= 4.0mm due to 2.3mm clearance to FPC2),
    #    trimmed dual-mic acoustic sound-duct bosses (stopping at Z=28.70: 1.09mm above MIC top for a single
    #    1.2~1.5mm thin foam seal, and strictly trimmed at X<=34.45 + 0.43mm above LED1 so LED1 is never touched),
    #    and upper acoustic baffle ribs sealing the Z=[27.6, 31.2] corridor between mics-keys and main cavity.
    boss_z0 = p.mk_z_back + p.mk_pcb_t
    boss_h = p.z_front_inner - boss_z0
    for sx in p.mk_hole_xs:
        bx = p.mk_center_x + sx
        boss = Pos(bx, p.mk_center_y, boss_z0) * Cylinder(
            p.mk_boss_od / 2.0, boss_h, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        part = part + boss

    mic_duct_z0 = boss_z0 + 0.91 + p.mk_mic_duct_gap  # 28.70mm (1.09mm above MIC top, 0.43mm above LED1 top)
    mic_duct_h = p.z_front_inner - mic_duct_z0
    # MIC1 (-33.0): symmetric 3.40x5.60mm; MIC2 (+33.0): trimmed at X<=34.45 (X=[31.30, 34.45]) to clear LED1 (34.50)
    mic_duct_specs = [
        (p.mk_center_x + p.mk_mic_xs[0], 3.40, 5.60),
        (p.mk_center_x + (31.30 + 34.45) / 2.0, 34.45 - 31.30, 5.60),
    ]
    for dcx, dw, dh in mic_duct_specs:
        with BuildPart() as duct_bp:
            with BuildSketch(Plane.XY.offset(mic_duct_z0)):
                with Locations((dcx, p.mk_center_y)):
                    RectangleRounded(dw, dh, 0.7)
            extrude(amount=mic_duct_h + 0.1)
        part = part + duct_bp.part

    # Upper acoustic baffle ribs (Z=[z_mid_front, z_front_inner], Y=[17.4, 19.0]) flanking the FPC7 corridor
    baffle_h = p.z_front_inner - p.z_mid_front
    for x0_b, x1_b in ((-in_w / 2.0 - 0.1, -17.0), (27.5, in_w / 2.0 + 0.1)):
        baffle = Pos((x0_b + x1_b) / 2.0, 18.2, p.z_mid_front) * Box(
            x1_b - x0_b, 1.6, baffle_h + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        part = part + baffle

    # 7. mid_frame M2 bosses (4x) & corner M3 bosses (4x)
    mid_boss_h = p.z_front_inner - p.z_mid_front
    for mx, my in p.mid_screw_pts:
        boss = Pos(mx, my, p.z_mid_front) * Cylinder(
            p.m2.boss_od / 2.0, mid_boss_h, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        part = part + boss

    corner_boss_h = p.z_front_inner - p.z_split
    for sx, sy in p.shell_screw_pts:
        boss = Pos(sx, sy, p.z_split) * Cylinder(
            p.shell_front_boss_od / 2.0, corner_boss_h, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        part = part + boss

    # 8. Subtract all front face cutouts (buttons + front chamfer, vertical mic slots, square RGB window) & pilot holes
    for sw_x in p.mk_switch_xs:
        bx = p.mk_center_x + sw_x
        b_cut = Pos(bx, p.mk_center_y, p.z_front_inner - 0.1) * Cylinder(
            p.mk_button_hole_d / 2.0, p.front_wall_t + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        # 45-deg front outer chamfer prevents FDM first-layer elephant-foot binding on switch stems
        ch = p.mk_button_chamfer
        b_chamfer = Pos(bx, p.mk_center_y, p.total_depth - ch) * Cone(
            bottom_radius=p.mk_button_hole_d / 2.0,
            top_radius=p.mk_button_hole_d / 2.0 + ch + 0.05,
            height=ch + 0.05,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        part = part - b_cut - b_chamfer

    # Vertical rounded sound-duct bores through front wall AND downward mic duct bosses (Z=[mic_duct_z0, total_depth])
    for mx in p.mk_mic_xs:
        cx_m = p.mk_center_x + mx
        with BuildPart() as mic_bp:
            with BuildSketch(Plane.XY.offset(mic_duct_z0 - 0.1)):
                with Locations((cx_m, p.mk_center_y)):
                    RectangleRounded(p.mk_mic_slot_w, p.mk_mic_slot_h, p.mk_mic_slot_w / 2.0 - 0.05)
            extrude(amount=(p.total_depth - mic_duct_z0) + 0.2)
        part = part - mic_bp.part

    # Blind interior thin-wall diffuser pocket for 5050 RGB LED1 (NO through-hole -> prevents eye glare!)
    # Leaves a smooth closed outer membrane of thickness mk_led_diffuser_t (default 0.60mm = 3 FDM layers)
    led_pocket_depth = p.front_wall_t - p.mk_led_diffuser_t
    with BuildPart() as led_bp:
        with BuildSketch(Plane.XY.offset(p.z_front_inner - 0.1)):
            with Locations((p.mk_center_x + p.mk_led_x, p.mk_center_y)):
                RectangleRounded(p.mk_led_win_w, p.mk_led_win_h, p.mk_led_win_r)
        extrude(amount=led_pocket_depth + 0.1)
    part = part - led_bp.part

    # Pilot holes: mics-keys M2, mid_frame M2, corner M3
    for sx in p.mk_hole_xs:
        hole = Pos(p.mk_center_x + sx, p.mk_center_y, boss_z0 - 0.1) * Cylinder(
            p.m2.pilot_d / 2.0, p.mk_pilot_depth + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        part = part - hole

    for mx, my in p.mid_screw_pts:
        hole = Pos(mx, my, p.z_mid_front - 0.1) * Cylinder(
            p.m2.pilot_d / 2.0, p.mid_pilot_depth + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        part = part - hole

    for sx, sy in p.shell_screw_pts:
        hole = Pos(sx, sy, p.z_split - 0.1) * Cylinder(
            p.m3.pilot_d / 2.0, p.shell_pilot_depth + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        part = part - hole

    # 9. Left-wall interface cutouts (-X = -body_w/2)
    x_left_out = -p.body_w / 2.0
    left_plane_in = Plane(origin=(x_left_out - 0.2, 0.0, 0.0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    # USB-C through cutout + outer cable overmold recess (R=1.4 matches USB-C rounded corners without corner pinching)
    usbc_through = Pos(0.0, p.usbc_y, p.usbc_z) * _stadium_slot(
        p.usbc_cut_w, p.usbc_cut_h, p.wall_t + 0.5, left_plane_in, radius=1.4
    )
    usbc_recess = Pos(0.0, p.usbc_y, p.usbc_z) * _stadium_slot(
        p.usbc_recess_w, p.usbc_recess_h, p.usbc_recess_depth + 0.2, left_plane_in, radius=2.2
    )
    part = part - usbc_through - usbc_recess

    # TF card slot through cutout + outer finger relief recess (R=0.7 matches rectangular MicroSD card corners)
    tf_through = Pos(0.0, p.tf_y, p.tf_z) * _stadium_slot(
        p.tf_cut_w, p.tf_cut_h, p.wall_t + 0.5, left_plane_in, radius=0.7
    )
    tf_recess = Pos(0.0, p.tf_y, p.tf_z) * _stadium_slot(
        p.tf_recess_w, p.tf_recess_h, p.tf_recess_depth + 0.2, left_plane_in, radius=1.6
    )
    part = part - tf_through - tf_recess

    # Charge LED D1 pinhole on left wall
    d1_hole = Pos(x_left_out - 0.1, p.chg_led_y, p.chg_led_z) * Rot(0, 90, 0) * Cylinder(
        p.chg_led_d / 2.0, p.wall_t + 0.3, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    part = part - d1_hole

    return _single_solid(part, "front_shell")


def build_mid_frame(p: EnclosureParams, screen_pin_pts: tuple[tuple[float, float], ...]) -> Solid:
    """Mid structural carrier (Z=[z_mid_back, z_mid_front]) isolating LCD and carrying MainBoard standoffs."""
    x_min = -p.body_w / 2.0 + p.wall_t + 0.4
    x_max = p.body_w / 2.0 - p.wall_t - 0.4
    y_min = p.mk_center_y + p.mk_h / 2.0 + 0.8   # 17.29mm, clears mics-keys PCB
    y_max = p.body_h - p.wall_t - 0.4           # 83.20mm
    w = x_max - x_min
    h = y_max - y_min
    cx = (x_min + x_max) / 2.0
    cy = (y_min + y_max) / 2.0

    plate = _rounded_box(w, h, p.mid_frame_t, max(1.0, p.corner_r - p.wall_t), cx, cy, p.z_mid_back)

    # Notch out four corners so corner M3 shell bosses (radius 3.6 + 0.4 = 4.0) pass cleanly
    for sx, sy in p.shell_screw_pts:
        if sy > y_min - 5.0:
            c_cut = Pos(sx, sy, p.z_mid_back - 0.1) * Cylinder(
                p.shell_front_boss_od / 2.0 + 0.5, p.mid_frame_t + 0.2,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
            plate = plate - c_cut

    # Cut bottom FPC2->FPC7 routing corridor: X=[-16.0, +27.0], Y=[y_min-0.1, 22.0]
    # Stops at Y=22.0 so bottom-right MainBoard standoff (Y=22.3..28.7) sits on full solid plate
    fpc_bot_cut = Pos(5.5, (y_min - 0.1 + 22.0) / 2.0, p.z_mid_back - 0.1) * Box(
        43.0, 22.0 - (y_min - 0.1), p.mid_frame_t + 0.2,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    plate = plate - fpc_bot_cut

    # Cut right-side open display/touch FPC channel: X=[34.5, x_max+0.2], Y=[28.0, 67.0]
    # Leaves screen pins at (+35.04, 24.28) and (+35.04, 70.72) and M2 ears at (+38, 19.5/76) intact
    fpc_right_cut = Pos((34.5 + x_max + 0.2) / 2.0, (28.0 + 67.0) / 2.0, p.z_mid_back - 0.1) * Box(
        (x_max + 0.2) - 34.5, 39.0, p.mid_frame_t + 0.2,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    plate = plate - fpc_right_cut

    # Add 4x MainBoard M3 standoffs extending toward -Z (Z=[z_mb_back, z_mid_back])
    for mx, my in p.mb_hole_world_pts:
        standoff = Pos(mx, my, p.z_mb_back) * Cylinder(
            p.mb_standoff_od / 2.0, p.mb_standoff_h, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        plate = plate + standoff

    # Subtract 4x MainBoard M3 blind pilot holes (leaving >=1.2mm solid floor below screen)
    for mx, my in p.mb_hole_world_pts:
        hole = Pos(mx, my, p.z_mb_back - 0.1) * Cylinder(
            p.m3.pilot_d / 2.0, p.mb_pilot_depth + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        plate = plate - hole

    # Subtract 4x M2 mid_frame mounting clearance holes + counterbores on -Z side
    for mx, my in p.mid_screw_pts:
        thru = Pos(mx, my, p.z_mid_back - 0.1) * Cylinder(
            p.m2.clearance_d / 2.0, p.mid_frame_t + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        cb = Pos(mx, my, p.z_mid_back - 0.1) * Cylinder(
            p.m2.counterbore_d / 2.0, p.mid_counterbore_depth + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        plate = plate - thru - cb

    # Subtract 4x blind alignment holes for screen rear pins (Z=[z_mid_front - 0.9, z_mid_front])
    for px, py in screen_pin_pts:
        phole = Pos(px, py, p.z_mid_front - p.screen_pin_hole_depth) * Cylinder(
            p.screen_pin_hole_d / 2.0, p.screen_pin_hole_depth + 0.1,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        plate = plate - phole

    return _single_solid(plate, "mid_frame")


def build_rear_shell(p: EnclosureParams) -> Solid:
    """Rear housing (Z=[0, z_split]) with battery/speaker/camera bays and support-free M3 counterbores."""
    cy = p.body_h / 2.0
    in_w = p.body_w - 2.0 * p.wall_t
    in_h = p.body_h - 2.0 * p.wall_t
    in_r = max(1.0, p.corner_r - p.wall_t)

    # 1. Outer shell Z=[0, z_split] with back edge fillet
    outer = _rounded_box(p.body_w, p.body_h, p.z_split, p.corner_r, 0.0, cy, 0.0)
    rear_edges = [e for e in outer.edges() if abs(e.bounding_box().min.Z) < 0.05 and abs(e.bounding_box().max.Z) < 0.05]
    outer = fillet(rear_edges, radius=p.outer_edge_fillet)

    # Male alignment lip along perimeter Z=[z_split, z_split + lip_h]
    lip_outer = _rounded_box(in_w + 2.0 * p.lip_w, in_h + 2.0 * p.lip_w, p.lip_h, in_r + p.lip_w, 0.0, cy, p.z_split)
    part = outer + lip_outer

    # Interior cavity starting at z_rear_inner
    cavity = _rounded_box(in_w, in_h, p.z_split + p.lip_h - p.z_rear_inner + 0.2, in_r, 0.0, cy, p.z_rear_inner)
    part = part - cavity

    # 2. Corner M3 screw bosses (Z=[0, z_split], notched lip clears front boss)
    # Trim male lip at corners so front_shell bosses sit cleanly
    for sx, sy in p.shell_screw_pts:
        lip_cut = Pos(sx, sy, p.z_split - 0.1) * Cylinder(
            p.shell_front_boss_od / 2.0 + 0.4, p.lip_h + 0.3,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        part = part - lip_cut
        boss = Pos(sx, sy, p.z_rear_inner - 0.1) * Cylinder(
            p.shell_rear_boss_od / 2.0, p.z_split - p.z_rear_inner + 0.1,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        part = part + boss

    # 3. 104050 Battery compartment locating ribs (height 7.0mm -> Z=[2.2, 9.2], wire notch on -X top)
    rib_h = 7.0
    rib_t = 2.0
    bx0 = p.bat_x0 - p.bat_gap
    bx1 = p.bat_x1 + p.bat_gap
    by0 = p.bat_y0 - p.bat_gap
    by1 = p.bat_y1 + p.bat_gap
    bcx = (bx0 + bx1) / 2.0
    bcy = (by0 + by1) / 2.0
    bw = bx1 - bx0
    bh = by1 - by0
    bat_wall_out = Pos(bcx, bcy, p.z_rear_inner - 0.1) * Box(
        bw + 2.0 * rib_t, bh + 2.0 * rib_t, rib_h + 0.1,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    bat_wall_in = Pos(bcx, bcy, p.z_rear_inner - 0.2) * Box(
        bw, bh, rib_h + 0.4,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    # Wire exit slot on -X side near top (Y=[54, 62])
    bat_wire_notch = Pos(bx0 - rib_t / 2.0, 58.0, p.z_rear_inner + 1.5) * Box(
        rib_t + 1.0, 9.0, rib_h,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    part = part + ((bat_wall_out - bat_wall_in) - bat_wire_notch)

    # 4. 3525 Speaker acoustic isolation chamber (Z=[2.2, 11.8], tight bottom-center wire slot)
    sx0 = p.spk_x0 - p.spk_gap
    sx1 = p.spk_x1 + p.spk_gap
    sy0 = p.spk_y0 - p.spk_gap
    sy1 = p.spk_y1 + p.spk_gap
    scx = (sx0 + sx1) / 2.0
    scy = (sy0 + sy1) / 2.0
    sw = sx1 - sx0
    sh = sy1 - sy0
    spk_wall_out = Pos(scx, scy, p.z_rear_inner - 0.1) * Box(
        sw + 2.0 * rib_t, sh + 2.0 * rib_t, p.spk_wall_h + 0.1,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    spk_wall_in = Pos(scx, scy, p.z_rear_inner - 0.2) * Box(
        sw, sh, p.spk_wall_h + 0.4,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    # Centered bottom wire exit slot (4.0mm wide x 4.5mm tall, matches centered red/black leads on 3525 box)
    spk_wire_notch = Pos(scx, sy0 - rib_t / 2.0, p.z_rear_inner + p.spk_wall_h - 4.5) * Box(
        4.0, rib_t + 1.0, 5.0,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    part = part + ((spk_wall_out - spk_wall_in) - spk_wire_notch)

    # 5. GC0308 Camera pocket (cam_cx=7.0, cam_cy=77.5) + 2x M2 clamp bosses
    cam_in = p.cam_size_xy + 2.0 * p.cam_gap
    cam_wall_h = p.cam_floor_t + p.cam_t
    # Solid pad around camera to bring floor down to cam_floor_t=1.2 while walls rise to Z=6.14
    cam_block = Pos(p.cam_cx, p.cam_cy, p.z_rear_inner - 0.1) * Box(
        cam_in + 4.0, cam_in + 4.0, cam_wall_h - p.z_rear_inner + 0.1,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    cam_pocket = Pos(p.cam_cx, p.cam_cy, p.cam_floor_t) * Box(
        cam_in, cam_in, cam_wall_h,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    cam_fpc_slot = Pos(p.cam_cx, p.cam_cy - cam_in / 2.0 - 1.0, p.cam_floor_t + 0.8) * Box(
        8.4, 3.0, cam_wall_h,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    part = part + cam_block - cam_pocket - cam_fpc_slot

    for dx in (-p.cam_screw_dx, p.cam_screw_dx):
        cboss = Pos(p.cam_cx + dx, p.cam_cy, p.z_rear_inner - 0.1) * Cylinder(
            p.m2.boss_od / 2.0, cam_wall_h - p.z_rear_inner + 0.1,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        part = part + cboss

    # 6. Rear retainer M2 bosses (Z=[z_rear_inner, z_rear_inner + bat_t - retainer_t])
    retainer_boss_top = p.z_rear_inner + p.bat_t - p.retainer_t
    for rx, ry in p.retainer_screw_pts:
        rboss = Pos(rx, ry, p.z_rear_inner - 0.1) * Cylinder(
            p.m2.boss_od / 2.0, retainer_boss_top - p.z_rear_inner + 0.1,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        part = part + rboss

    # 7. Subtract corner M3 deep counterbores with FDM support-free 2-layer staggered bridge
    cb_top = p.z_split - p.shell_flange_t  # 11.50 (screw head seats flat here!)
    layer_h = 0.24
    for sx, sy in p.shell_screw_pts:
        # Deep counterbore Z=[0, 11.50]
        cb = Pos(sx, sy, -0.1) * Cylinder(
            p.m3.counterbore_d / 2.0, cb_top + 0.1,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        # Layer 1 bridge Z=[11.50, 11.74]: slot clearance_d x counterbore_d
        br1 = Pos(sx, sy, cb_top - 0.01) * Box(
            p.m3.clearance_d, p.m3.counterbore_d, layer_h + 0.02,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        # Layer 2 bridge Z=[11.74, 11.98]: square clearance_d x clearance_d
        br2 = Pos(sx, sy, cb_top + layer_h - 0.01) * Box(
            p.m3.clearance_d, p.m3.clearance_d, layer_h + 0.02,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        # Round clearance through remaining flange Z=[11.98, 13.50]
        thru = Pos(sx, sy, cb_top + 2.0 * layer_h - 0.05) * Cylinder(
            p.m3.clearance_d / 2.0, p.shell_flange_t - 2.0 * layer_h + 0.2,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        part = part - cb - br1 - br2 - thru

    # 8. Subtract high-open-area (~80%) oval acoustic window exposing 3525 diaphragm, with 4 slim finger-guard ribs
    #    flush at Z=[0, 1.2] (leaving 1.0mm cone excursion gap below Z=2.2) and a 3.7x4.3mm perimeter flange for
    #    the speaker's factory peel-and-stick foam sealing gasket.
    with BuildPart() as spk_win_bp:
        with BuildSketch(Plane.XY.offset(-0.1)):
            with Locations((scx, scy)):
                RectangleRounded(p.spk_win_w, p.spk_win_h, p.spk_win_r)
        extrude(amount=p.z_rear_inner + 0.3)
    spk_cut = spk_win_bp.part.solids()[0]
    # Keep 4 horizontal finger-guard ribs (1.2mm wide x 1.2mm thick at Z=[0, 1.2], 5 uniform 4.4mm slots)
    rib_pitch = (p.spk_win_h + p.spk_rib_w) / 5.0  # 5.60mm
    for k in (-1.5, -0.5, 0.5, 1.5):
        guard_rib = Pos(scx, scy + k * rib_pitch, -0.1) * Box(
            p.spk_win_w + 1.0, p.spk_rib_w, p.spk_rib_t + 0.1,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        spk_cut = spk_cut - guard_rib
    part = part - spk_cut

    # 9. Subtract camera lens opening + outer chamfer, and M2 pilot holes
    cam_lens_cut = Pos(p.cam_cx, p.cam_cy, -0.1) * Cylinder(
        p.cam_lens_hole_d / 2.0, p.cam_floor_t + 0.2,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    part = part - cam_lens_cut
    cam_outer_edges = [
        e for e in part.edges()
        if abs(e.bounding_box().min.Z) < 0.05
        and abs(e.bounding_box().max.Z) < 0.05
        and math.hypot(e.bounding_box().center().X - p.cam_cx, e.bounding_box().center().Y - p.cam_cy) < p.cam_lens_hole_d
    ]
    if cam_outer_edges:
        part = chamfer(cam_outer_edges, length=p.cam_lens_chamfer)

    for dx in (-p.cam_screw_dx, p.cam_screw_dx):
        chole = Pos(p.cam_cx + dx, p.cam_cy, cam_wall_h - 4.4) * Cylinder(
            p.m2.pilot_d / 2.0, 4.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        part = part - chole

    for rx, ry in p.retainer_screw_pts:
        rhole = Pos(rx, ry, retainer_boss_top - 4.4) * Cylinder(
            p.m2.pilot_d / 2.0, 4.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        part = part - rhole

    return _single_solid(part, "rear_shell")


def build_camera_clamp(p: EnclosureParams) -> Solid:
    """M2-fastened retention bar securing GC0308 camera module from inside."""
    z0 = p.cam_floor_t + p.cam_t
    bar_w = 2.0 * p.cam_screw_dx + 6.0
    bar_h = 8.0
    bar_t = 1.6
    bar = _rounded_box(bar_w, bar_h, bar_t, 2.5, p.cam_cx, p.cam_cy, z0)
    for dx in (-p.cam_screw_dx, p.cam_screw_dx):
        hole = Pos(p.cam_cx + dx, p.cam_cy, z0 - 0.1) * Cylinder(
            p.m2.clearance_d / 2.0, bar_t + 0.2,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        bar = bar - hole
    return _single_solid(bar, "camera_clamp")


def build_rear_retainer(p: EnclosureParams) -> Solid:
    """Internal M2-fastened retention bridge clamping 104050 battery & 3525 speaker."""
    # Screw ears sit at Z=[12.1, 13.7] (top at z_rear_inner + bat_t = 13.70)
    # Bridge span rises to Z=[13.9, 15.3] (leaving 0.2-0.4mm pad gap over battery Z_top=13.70)
    # Speaker pressure foot drops down to Z=[9.3, 14.1] (0.4mm pad gap over speaker Z_top=8.90)
    (x0, y0), (x1, y1) = p.retainer_screw_pts
    z_ear = p.z_rear_inner + p.bat_t - p.retainer_t  # 12.1
    z_bridge = p.z_rear_inner + p.bat_t + 0.4        # 14.1 (0.4mm pad gap above battery)
    bridge_t = 1.4

    # Diagonal main beam from (x0, y0) to (x1, y1)
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx))
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0

    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(z_bridge)):
            with Locations(Pos(cx, cy) * Rot(0, 0, ang)):
                RectangleRounded(length + 6.0, 6.4, 2.8)
        extrude(amount=bridge_t)

        # Arm reaching speaker center
        spk_cx = (p.spk_x0 + p.spk_x1) / 2.0
        spk_cy = (p.spk_y0 + p.spk_y1) / 2.0
        arm_target_x, arm_target_y = spk_cx - 3.0, spk_cy - 5.0
        ax0, ay0 = 6.0, 26.0   # Junction on diagonal beam
        adx, ady = arm_target_x - ax0, arm_target_y - ay0
        alen = math.hypot(adx, ady)
        aang = math.degrees(math.atan2(ady, adx))
        with BuildSketch(Plane.XY.offset(z_bridge)):
            with Locations(Pos((ax0 + arm_target_x) / 2.0, (ay0 + arm_target_y) / 2.0) * Rot(0, 0, aang)):
                RectangleRounded(alen + 6.0, 5.6, 2.5)
        extrude(amount=bridge_t)

        # Speaker pressure foot dropping from z_bridge down to 9.3 (0.4mm above speaker 8.9)
        foot_z0 = p.z_rear_inner + p.spk_t + 0.4
        with Locations((arm_target_x, arm_target_y, foot_z0)):
            Cylinder(4.0, z_bridge - foot_z0 + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))

        # Two stepped screw ears dropping from z_bridge down to z_ear=12.1
        for rx, ry in p.retainer_screw_pts:
            with Locations((rx, ry, z_ear)):
                Cylinder(3.2, z_bridge + bridge_t - z_ear, align=(Align.CENTER, Align.CENTER, Align.MIN))

        # Clear space above ear top so M2 pan head seats cleanly at z_ear + retainer_t = 13.7
        for rx, ry in p.retainer_screw_pts:
            with Locations((rx, ry, z_ear + p.retainer_t)):
                Cylinder(p.m2.counterbore_d / 2.0, 5.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
            with Locations((rx, ry, z_ear - 0.1)):
                Cylinder(p.m2.clearance_d / 2.0, p.retainer_t + 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    return _single_solid(bp.part, "rear_retainer")


def get_cradle_phone_transform(p: EnclosureParams) -> Location:
    """Transform phone coords (X=right, Y=top, Z=front) into desk coords (Z=0 desk, user at -Y)."""
    # Tilt phone so screen normal (+Z_phone) points toward (0, -cos15, +sin15) -> Rot(90 - tilt, 0, 0)
    ang = 90.0 - p.cradle_tilt_deg
    return Location(Pos(0.0, 0.0, p.cradle_base_t) * Rot(ang, 0, 0))


def build_desktop_cradle_desk(p: EnclosureParams) -> Solid:
    """Detachable 15-deg desktop stand (desk Z=0, user sits at -Y looking toward +Y)."""
    phone_loc = get_cradle_phone_transform(p)
    ang = 90.0 - p.cradle_tilt_deg
    sin_a = math.sin(math.radians(ang))
    cos_a = math.cos(math.radians(ang))

    slot_w = p.body_w + 2.0 * p.cradle_slot_gap
    slot_d = p.total_depth + 2.0 * p.cradle_slot_gap
    outer_w = slot_w + 2.0 * p.cradle_wall_t

    # Phone front-bottom in desk Y: -(total_depth + gap)*sin_a ≈ -32.4mm
    # Phone rear-bottom in desk Y: +gap*sin_a ≈ 0mm
    y_front_outer = -(p.total_depth + p.cradle_slot_gap) * sin_a - p.cradle_wall_t
    y_rear_outer = p.cradle_wall_t + p.cradle_foot_back_ext
    base_len = y_rear_outer - y_front_outer
    base_cy = (y_front_outer + y_rear_outer) / 2.0

    # Max height needed for side/rear cradle walls:
    # At Y_phone = cradle_side_wall_h (20mm), Z_phone = 0 -> z_desk = base_t + 20*sin_a ≈ 22.5mm
    # At Y_phone = 20mm, Z_phone = D -> z_desk = base_t + 20*sin_a + D*cos_a ≈ 31.1mm
    top_z = p.cradle_base_t + p.cradle_side_wall_h * sin_a + p.total_depth * cos_a

    # 1. Sculpted side-profile cradle base + cradle walls:
    # Build main upright block covering front+sides+rear up to cradle_side_wall_h, plus low flat rear foot
    main_y_back = p.cradle_side_wall_h * cos_a + p.cradle_wall_t + 2.0
    main_len = main_y_back - y_front_outer
    main_cy = (y_front_outer + main_y_back) / 2.0

    body = _rounded_box(outer_w, main_len, top_z, 6.0, 0.0, main_cy, 0.0)
    # Rear anti-tip foot (6.0mm thick plate extending back to y_rear_outer)
    foot = _rounded_box(outer_w, base_len, 6.5, 6.0, 0.0, base_cy, 0.0)
    cradle = body + foot

    # 2. Subtract tilted phone slot cavity (extruded from Y_phone=-gap up to Y_phone=110mm)
    slot_cutter = (
        phone_loc
        * Pos(0.0, -p.cradle_slot_gap, -p.cradle_slot_gap)
        * _rounded_box(slot_w, 110.0, slot_d, p.corner_r + p.cradle_slot_gap, 0.0, 55.0, 0.0)
    )
    cradle = cradle - slot_cutter

    # 3. Cut down front wall above Y_phone = cradle_front_lip_h (5.5mm) so mics-keys is 100% exposed!
    front_cut = (
        phone_loc
        * Pos(0.0, p.cradle_front_lip_h, p.total_depth - 2.0)
        * Box(outer_w + 2.0, 60.0, 30.0, align=(Align.CENTER, Align.MIN, Align.MIN))
    )
    cradle = cradle - front_cut

    # 4. Slanted top trim: cut entire upper cradle above Y_phone = cradle_side_wall_h (20.0mm)
    # This cleanly caps side cheeks and rear wall at 20.0mm, well below TF (31.75) and speaker grille (23.0)
    top_trim = (
        phone_loc
        * Pos(0.0, p.cradle_side_wall_h, -30.0)
        * Box(outer_w + 2.0, 60.0, 90.0, align=(Align.CENTER, Align.MIN, Align.MIN))
    )
    cradle = cradle - top_trim

    # 5. Trim front-top lip slant cleanly by cutting anything in front above front_lip_h + wall
    # Round bottom anti-slip silicone pad recesses (4x Ø10.2 x 0.8mm)
    pad_xs = (-outer_w / 2.0 + 12.0, outer_w / 2.0 - 12.0)
    pad_ys = (y_front_outer + 10.0, y_rear_outer - 10.0)
    for px in pad_xs:
        for py in pad_ys:
            pad = Pos(px, py, -0.1) * Cylinder(
                p.cradle_pad_d / 2.0, p.cradle_pad_depth + 0.1,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
            cradle = cradle - pad

    return _single_solid(cradle, "desktop_cradle")


def build_all_parts(p: EnclosureParams, screen_pin_pts: tuple[tuple[float, float], ...]) -> dict[str, Solid]:
    """Build all 6 printable parts in their assembly coordinates (cradle in desk coords)."""
    return {
        "front_shell": build_front_shell(p),
        "mid_frame": build_mid_frame(p, screen_pin_pts),
        "rear_shell": build_rear_shell(p),
        "camera_clamp": build_camera_clamp(p),
        "rear_retainer": build_rear_retainer(p),
        "desktop_cradle": build_desktop_cradle_desk(p),
    }


def orient_for_printing(name: str, part: Solid) -> Solid:
    """Return a copy of the part oriented flat on Z=0 for support-free FDM printing."""
    if name == "front_shell":
        # Front face (Z_max) down on build plate
        oriented = part.moved(Location(Rot(180, 0, 0)))
    elif name == "mid_frame":
        # Screen side (Z_max) down on build plate so standoffs point UP
        oriented = part.moved(Location(Rot(180, 0, 0)))
    elif name in ("rear_shell", "camera_clamp", "desktop_cradle"):
        oriented = part
    elif name == "rear_retainer":
        # Top bridge flat down on build plate so speaker foot points UP
        oriented = part.moved(Location(Rot(180, 0, 0)))
    else:
        oriented = part
    bb = oriented.bounding_box()
    return oriented.moved(Location(Pos(-bb.center().X, -bb.center().Y, -bb.min.Z)))

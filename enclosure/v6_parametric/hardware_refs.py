"""Load, orient, and validate real hardware STEP models, envelopes, and screws."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from build123d import (
    Align,
    Box,
    Compound,
    Cylinder,
    Location,
    Pos,
    Rot,
    Shape,
    Solid,
    import_step,
)

from params import EnclosureParams, ScrewSpec

REFS_DIR = Path(__file__).resolve().parent / "refs"
SCREEN_STEP = REFS_DIR / "screen_2p8_st7789.step"
MICS_KEYS_STEP = REFS_DIR / "mics-keys_2026-06-15.step"
MAINBOARD_STEP = REFS_DIR / "3D_MainBoard-V6.0_2026-08-25.step"


@dataclass
class ScrewInstance:
    """Simulated screw split into non-interfering head/shank and pilot-engaging thread."""

    label: str
    spec: ScrewSpec
    head: Solid
    shank: Solid
    thread: Solid
    target_part: str
    clamped_part: str


@dataclass
class HardwareRefs:
    """Positioned hardware references and simulated fasteners in enclosure world coordinates."""

    screen: Shape
    screen_housing: Shape
    screen_active: Shape
    screen_pin_pts: tuple[tuple[float, float], ...]
    mics_keys: Shape
    mics_keys_mech: list[Shape]
    mainboard: Shape | None
    mainboard_mech: list[Shape]
    battery: Solid
    speaker: Solid
    camera: Compound
    screws: list[ScrewInstance]


def get_screen_location(p: EnclosureParams) -> Location:
    """Place 屏幕.step so active area is centered at (0, 47.5), front glass at z_front_inner, wide bezel on +X."""
    # Raw Solid 1 center after Rot(90,0,0): X=-13.647039, Y=-6.480623, Z=3.560 (front glass)
    dx = p.screen_active_center_x + 13.64703939269545
    dy = p.screen_active_center_y + 6.480622867308998
    dz = p.z_front_inner - p.screen_t
    return Location(Pos(dx, dy, dz) * Rot(90, 0, 0))


def get_mics_keys_location(p: EnclosureParams) -> Location:
    """Place mics-keys_2026-06-15.step centered in XY with back face at mk_z_back."""
    return Location(Pos(p.mk_center_x, p.mk_center_y, p.mk_z_back))


def get_mainboard_location(p: EnclosureParams) -> Location:
    """Place 3D_MainBoard-V6.0_2026-08-25.step with PCB back at z_mb_back and components facing -Z."""
    return Location(Pos(p.mb_origin_x, p.mb_origin_y, p.z_mb_back) * Rot(180, 0, 0) * Rot(0, 0, 90))


def _make_screw(
    label: str,
    spec: ScrewSpec,
    x: float,
    y: float,
    z_head_seat: float,
    flange_t: float,
    direction: int,  # +1: inserts from -Z toward +Z; -1: inserts from +Z toward -Z
    target_part: str,
    clamped_part: str,
) -> ScrewInstance:
    """Build head, clamped-shank, and engaged-thread solids along Z."""
    if direction > 0:
        # Head sits on [-head_h, 0] below seat; shank goes [0, flange_t]; thread goes [flange_t, thread_len]
        head = Pos(x, y, z_head_seat - spec.head_h / 2.0) * Cylinder(
            spec.head_d / 2.0, spec.head_h, align=(Align.CENTER, Align.CENTER, Align.CENTER)
        )
        shank = Pos(x, y, z_head_seat + flange_t / 2.0) * Cylinder(
            spec.nominal_d / 2.0, flange_t, align=(Align.CENTER, Align.CENTER, Align.CENTER)
        )
        engage = spec.thread_len - flange_t
        thread = Pos(x, y, z_head_seat + flange_t + engage / 2.0) * Cylinder(
            spec.nominal_d / 2.0, engage, align=(Align.CENTER, Align.CENTER, Align.CENTER)
        )
    else:
        head = Pos(x, y, z_head_seat + spec.head_h / 2.0) * Cylinder(
            spec.head_d / 2.0, spec.head_h, align=(Align.CENTER, Align.CENTER, Align.CENTER)
        )
        shank = Pos(x, y, z_head_seat - flange_t / 2.0) * Cylinder(
            spec.nominal_d / 2.0, flange_t, align=(Align.CENTER, Align.CENTER, Align.CENTER)
        )
        engage = spec.thread_len - flange_t
        thread = Pos(x, y, z_head_seat - flange_t - engage / 2.0) * Cylinder(
            spec.nominal_d / 2.0, engage, align=(Align.CENTER, Align.CENTER, Align.CENTER)
        )
    return ScrewInstance(
        label=label,
        spec=spec,
        head=head,
        shank=shank,
        thread=thread,
        target_part=target_part,
        clamped_part=clamped_part,
    )


def build_screw_instances(p: EnclosureParams) -> list[ScrewInstance]:
    """Create all 19 simulated screws (11x M2, 8x M3)."""
    screws: list[ScrewInstance] = []

    # 1. 4x M3 corner shell screws (rear_shell flange Z=[11.5, 13.5] -> front_shell boss)
    for i, (sx, sy) in enumerate(p.shell_screw_pts, start=1):
        screws.append(
            _make_screw(
                f"M3_shell_{i}", p.m3, sx, sy,
                z_head_seat=p.z_split - p.shell_flange_t,
                flange_t=p.shell_flange_t,
                direction=+1,
                target_part="front_shell",
                clamped_part="rear_shell",
            )
        )

    # 2. 4x M3 MainBoard screws (PCB Z=[18.2, 19.8] -> mid_frame boss)
    for i, (sx, sy) in enumerate(p.mb_hole_world_pts, start=1):
        screws.append(
            _make_screw(
                f"M3_mainboard_{i}", p.m3, sx, sy,
                z_head_seat=p.z_mb_back - p.mb_pcb_t,
                flange_t=p.mb_pcb_t,
                direction=+1,
                target_part="mid_frame",
                clamped_part="mainboard",
            )
        )

    # 3. 4x M2 mid_frame screws (mid_frame flange Z=[26.0, 27.6] -> front_shell boss)
    mid_flange = p.mid_frame_t - p.mid_counterbore_depth
    for i, (sx, sy) in enumerate(p.mid_screw_pts, start=1):
        screws.append(
            _make_screw(
                f"M2_midframe_{i}", p.m2, sx, sy,
                z_head_seat=p.z_mid_back + p.mid_counterbore_depth,
                flange_t=mid_flange,
                direction=+1,
                target_part="front_shell",
                clamped_part="mid_frame",
            )
        )

    # 4. 3x M2 mics-keys screws (PCB Z=[25.1, 26.7] -> front_shell boss)
    for i, sx in enumerate(p.mk_hole_xs, start=1):
        screws.append(
            _make_screw(
                f"M2_micskeys_{i}", p.m2, p.mk_center_x + sx, p.mk_center_y,
                z_head_seat=p.mk_z_back,
                flange_t=p.mk_pcb_t,
                direction=+1,
                target_part="front_shell",
                clamped_part="mics_keys",
            )
        )

    # 5. 2x M2 camera clamp screws (clamp Z=[6.14, 7.74] -> rear_shell boss)
    cam_clamp_seat = p.cam_floor_t + p.cam_t + 1.6
    for i, dx in enumerate((-p.cam_screw_dx, p.cam_screw_dx), start=1):
        screws.append(
            _make_screw(
                f"M2_cam_clamp_{i}", p.m2, p.cam_cx + dx, p.cam_cy,
                z_head_seat=cam_clamp_seat,
                flange_t=1.6,
                direction=-1,
                target_part="rear_shell",
                clamped_part="camera_clamp",
            )
        )

    # 6. 2x M2 rear retainer screws (retainer flange Z=[12.1, 13.7] -> rear_shell boss)
    retainer_seat = p.z_rear_inner + p.bat_t
    for i, (sx, sy) in enumerate(p.retainer_screw_pts, start=1):
        screws.append(
            _make_screw(
                f"M2_retainer_{i}", p.m2, sx, sy,
                z_head_seat=retainer_seat,
                flange_t=p.retainer_t,
                direction=-1,
                target_part="rear_shell",
                clamped_part="rear_retainer",
            )
        )

    assert len(screws) == 19
    return screws


def _fast_move(shape: Shape, loc: Location) -> Shape:
    """Apply relative Location via OCCT TopoDS_Shape.Moved without Python deepcopy."""
    moved = Shape.cast(shape.wrapped.Moved(loc.wrapped))
    moved.label = shape.label
    return moved


def load_hardware_refs(p: EnclosureParams, load_mainboard: bool = True) -> HardwareRefs:
    """Load real STEP components and synthetic peripheral envelopes in enclosure coordinates."""
    # Screen
    scr_raw = import_step(SCREEN_STEP)
    scr_loc = get_screen_location(p)
    scr = scr_raw.moved(scr_loc)
    sols = scr.solids()
    assert len(sols) == 2, f"Expected 2 solids in screen STEP, got {len(sols)}"
    housing, active = sols[0], sols[1]

    # Assert wide bezel is strictly on +X (right side looking at front)
    hbb = housing.bounding_box()
    abb = active.bounding_box()
    left_bezel = abb.min.X - hbb.min.X
    right_bezel = hbb.max.X - abb.max.X
    assert abs(abb.center().X - p.screen_active_center_x) < 0.05
    assert abs(abb.center().Y - p.screen_active_center_y) < 0.05
    assert abs(hbb.max.Z - p.z_front_inner) < 0.05
    assert right_bezel > left_bezel + 4.0, (
        f"Screen orientation wrong: left={left_bezel:.2f}, right={right_bezel:.2f}"
    )

    screen_pin_pts = (
        (-30.550, 24.280),
        (35.040, 24.280),
        (-30.550, 70.720),
        (35.040, 70.720),
    )

    # mics-keys_2026-06-15
    mk_raw = import_step(MICS_KEYS_STEP)
    mk_loc = get_mics_keys_location(p)
    mk_mech = [
        _fast_move(c, mk_loc)
        for c in mk_raw.children
        if not any(k in (c.label or "").lower() for k in ("silkscreen", "copper", "soldermask", "paste", "stiffener"))
    ]
    mk = Compound(children=mk_mech, label="mics-keys_2026-06-15")

    # MainBoard V6.0 (optional for --fast iteration, always enabled for full build/verify)
    mb = None
    mb_mech: list[Shape] = []
    if load_mainboard:
        mb_raw = import_step(MAINBOARD_STEP)
        mb_loc = get_mainboard_location(p)
        mb_mech = []
        for c in mb_raw.children:
            lbl = (c.label or "").lower()
            if any(k in lbl for k in ("silkscreen", "copper", "soldermask", "paste", "stiffener")):
                continue
            moved = _fast_move(c, mb_loc)
            if lbl.startswith("board~"):
                # Replace 300-via PCB substrate with exact outer PCB solid + 4x Ø3.0 holes for fast B-rep checks
                bbb = moved.bounding_box()
                pcb = Pos(bbb.center().X, bbb.center().Y, bbb.min.Z) * Box(
                    bbb.size.X, bbb.size.Y, bbb.size.Z, align=(Align.CENTER, Align.CENTER, Align.MIN)
                )
                for hx, hy in p.mb_hole_world_pts:
                    pcb = pcb - (
                        Pos(hx, hy, bbb.min.Z - 0.1)
                        * Cylinder(1.5, bbb.size.Z + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
                    )
                pcb.label = moved.label
                mb_mech.append(pcb)
            else:
                mb_mech.append(moved)
        mb = Compound(children=mb_mech, label="3D_MainBoard-V6.0")

    # 104050 battery envelope
    bat_w = p.bat_x1 - p.bat_x0
    bat_h = p.bat_y1 - p.bat_y0
    bat = Pos((p.bat_x0 + p.bat_x1) / 2.0, (p.bat_y0 + p.bat_y1) / 2.0, p.z_rear_inner) * Box(
        bat_w, bat_h, p.bat_t, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

    # 3525 speaker envelope
    spk_w = p.spk_x1 - p.spk_x0
    spk_h = p.spk_y1 - p.spk_y0
    spk = Pos((p.spk_x0 + p.spk_x1) / 2.0, (p.spk_y0 + p.spk_y1) / 2.0, p.z_rear_inner) * Box(
        spk_w, spk_h, p.spk_t, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

    # GC0308 camera module envelope (body 8.2x8.2 + measured Ø7.0mm rear lens barrel)
    cam_body = Pos(p.cam_cx, p.cam_cy, p.cam_floor_t) * Box(
        p.cam_size_xy, p.cam_size_xy, p.cam_t, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    cam_lens = Pos(p.cam_cx, p.cam_cy, p.cam_floor_t - 0.8) * Cylinder(
        p.cam_lens_actual_d / 2.0, 0.8, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    cam = Compound(children=[cam_body, cam_lens], label="GC0308_Camera")

    screws = build_screw_instances(p)
    return HardwareRefs(
        screen=scr,
        screen_housing=housing,
        screen_active=active,
        screen_pin_pts=screen_pin_pts,
        mics_keys=mk,
        mics_keys_mech=mk_mech,
        mainboard=mb,
        mainboard_mech=mb_mech,
        battery=bat,
        speaker=spk,
        camera=cam,
        screws=screws,
    )

"""Parametric configuration and geometric safety validation for RodakOS enclosure."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ScrewSpec:
    """Standard pan-head self-tapping / machine screw into plastic pilot hole."""

    name: str
    nominal_d: float
    thread_len: float
    head_d: float
    head_h: float
    pilot_d: float        # Plastic self-tapping hole diameter
    clearance_d: float    # Through-hole diameter on clamped part
    counterbore_d: float  # Tool/head recess diameter
    boss_od: float        # Minimum plastic boss outer diameter


@dataclass
class EnclosureParams:
    """All enclosure, hardware, fastener, and FDM print parameters (units: mm, deg)."""

    # --- Fasteners (only 2 screw types used across the entire enclosure) ---
    m2: ScrewSpec = field(
        default_factory=lambda: ScrewSpec(
            name="M2x5",
            nominal_d=2.0,
            thread_len=5.0,
            head_d=3.8,
            head_h=1.6,
            pilot_d=1.75,
            clearance_d=2.3,
            counterbore_d=4.4,
            boss_od=4.8,
        )
    )
    m3: ScrewSpec = field(
        default_factory=lambda: ScrewSpec(
            name="M3x6",
            nominal_d=3.0,
            thread_len=6.0,
            head_d=5.6,
            head_h=2.4,
            pilot_d=2.65,
            clearance_d=3.4,
            counterbore_d=6.6,
            boss_od=6.4,
        )
    )

    # --- Main body outer envelope ---
    # World frame (looking straight at front face):
    #   +X = right, -X = left, +Y = top, -Y = bottom (Y=0 is bottom face)
    #   +Z = front (+Z faces user), -Z = rear (Z=0 is rear outer surface)
    body_w: float = 106.0
    body_h: float = 86.0
    corner_r: float = 8.0
    wall_t: float = 2.4
    front_wall_t: float = 2.0
    rear_wall_t: float = 2.2
    outer_edge_fillet: float = 1.0

    # --- Z-stack (from rear Z=0 to front Z=total_depth) ---
    rear_pocket_depth: float = 11.5   # Accommodates 104050 battery (Z=[2.2, 13.7])
    mb_component_clearance: float = 4.5  # Z=[13.7, 18.2], U1 shield=3.11mm
    mb_pcb_t: float = 1.6             # Z=[18.2, 19.8]
    mb_standoff_h: float = 5.2        # Z=[19.8, 25.0] (clears U1/FPC behind MainBoard? Wait: components face -Z, back of PCB at Z=19.8)
    mid_frame_t: float = 2.6          # Z=[25.0, 27.6]
    screen_pocket_depth: float = 3.6  # Z=[27.6, 31.2] (Screen housing=3.56mm)

    # Split plane between rear_shell and front_shell (kept well below USB-C cutout & recess)
    z_split: float = 12.0
    lip_h: float = 1.0
    lip_w: float = 1.0
    lip_gap: float = 0.20

    # --- Screen (屏幕.step): 66.95 x 47.80 x 3.56 mm, active 57.60 x 43.20 mm ---
    # Raw Solid 0: X=[-44.877, 22.073], Y=[-0.650, 3.560], Z=[-17.419, 30.381]
    # Raw Solid 1 (active): X=[-42.447, 15.153], Y=[2.0, 3.0], Z=[-15.119, 28.081]
    # Wide bezel (6.92 mm) is on +X; narrow bezel (2.43 mm) is on -X.
    screen_w: float = 66.95
    screen_h: float = 47.80
    screen_t: float = 3.56
    screen_active_w: float = 57.60
    screen_active_h: float = 43.20
    screen_narrow_bezel: float = 2.430
    screen_wide_bezel: float = 6.920
    screen_vert_bezel: float = 2.300
    screen_active_center_x: float = 0.0
    screen_active_center_y: float = 47.5
    screen_xy_gap: float = 0.30
    screen_window_extra: float = 0.60
    screen_window_chamfer: float = 0.70
    screen_pin_hole_d: float = 1.60
    screen_pin_hole_depth: float = 0.90

    # --- mics-keys_2026-06-15 PCB (83.975 x 9.975 x 1.60 mm) ---
    mk_center_x: float = 0.0
    mk_center_y: float = 11.5
    mk_z_back: float = 25.10          # PCB Z=[25.10, 26.70], switches Z_max=34.70 (1.5mm proud of Z=33.2)
    mk_w: float = 83.975
    mk_h: float = 9.975
    mk_pcb_t: float = 1.60
    mk_boss_od: float = 4.00          # Strictly <= 4.0mm due to 2.30mm clearance to FPC2
    mk_pilot_depth: float = 4.50
    mk_hole_xs: tuple[float, ...] = (-28.0, 10.0, 28.0)
    mk_switch_xs: tuple[float, ...] = (-21.0, -9.0, 3.0)   # SW2, SW1, SW3
    mk_button_hole_d: float = 4.60    # Clears ~3.4mm stem even after FDM shrinkage
    mk_button_chamfer: float = 0.35
    mk_mic_xs: tuple[float, ...] = (-33.0, 33.0)           # MIC1, MIC2
    mk_mic_slot_w: float = 1.25       # Narrowed to 1.25mm so MIC2 duct boss keeps >=0.82mm wall while clearing LED1
    mk_mic_slot_h: float = 2.80
    mk_mic_duct_gap: float = 1.09     # Duct boss stops at Z=28.70 (1.09mm above MIC top 27.61, 0.43mm above LED1 28.27)
    mk_led_x: float = 37.0                                  # LED1 (5.0x5.4mm square 5050, 4.0x4.0mm emitter)
    mk_led_win_w: float = 4.40        # Blind interior diffuser pocket width (closed seamless outer face!)
    mk_led_win_h: float = 4.40        # Blind interior diffuser pocket height
    mk_led_win_r: float = 0.60
    mk_led_diffuser_t: float = 0.60   # Solid outer diffuser wall thickness (3x0.2mm layers; 0.4mm for black filament)

    # --- MainBoard V6.0 (49.975 x 69.975 x 1.60 mm local) ---
    # Placed via Pos(mb_origin_x, mb_origin_y, z_mb_back) * Rot(180,0,0) * Rot(0,0,90)
    # Local holes at (0,0), (44,0), (0,-64), (44,-64) map to:
    #   (mb_origin_x, 69.5), (mb_origin_x, 25.5), (mb_origin_x+64, 69.5), (mb_origin_x+64, 25.5)
    # Shifted +0.60mm from -47.4 to -46.8 so left standoffs keep 0.60mm clearance to front_shell inner wall
    # and USB1 mouth (-50.55) clears the -50.60 inner wall for straight drop-in assembly.
    mb_origin_x: float = -46.8
    mb_origin_y: float = 69.5
    mb_standoff_od: float = 6.40
    mb_pilot_depth: float = 6.60      # Stops at Z=26.40, leaving 1.20mm safe floor under screen

    # Left wall cutouts (X = -53.0 .. -50.6)
    # USB1 actual metal receptacle mouth: Z=[15.040, 18.200] -> true center 16.620 (legs Z=[18.20, 19.20] are inside PCB)
    usbc_y: float = 60.0
    usbc_z: float = 16.62
    usbc_cut_w: float = 10.2
    usbc_cut_h: float = 4.8           # 3.16mm shell + ±0.82mm symmetric FDM & overhang clearance
    usbc_recess_w: float = 13.4
    usbc_recess_h: float = 7.4        # Z=[12.92, 20.32], leaves 0.92mm solid wall above z_split=12.0
    usbc_recess_depth: float = 1.2

    # U6 TF-123-ARP9H15 actual MicroSD card slot channel: Z=[16.600, 17.674] -> true center 17.137
    tf_y: float = 37.5
    tf_z: float = 17.14
    tf_cut_w: float = 13.8
    tf_cut_h: float = 3.2             # 1.07mm channel + ±1.06mm symmetric clearance
    tf_recess_w: float = 16.4
    tf_recess_h: float = 6.2
    tf_recess_depth: float = 1.2

    chg_led_y: float = 51.5
    chg_led_z: float = 17.92
    chg_led_d: float = 1.8

    # --- Corner M3 shell fasteners & mid_frame M2 fasteners ---
    shell_screw_pts: tuple[tuple[float, float], ...] = (
        (-46.5, 6.5),
        (46.5, 6.5),
        (-46.5, 79.5),
        (46.5, 79.5),
    )
    shell_flange_t: float = 2.0       # Z=[11.5, 13.5]
    shell_front_boss_od: float = 7.2
    shell_rear_boss_od: float = 8.8
    shell_pilot_depth: float = 7.0    # Z=[13.5, 20.5], 2.0+7.0=9.0mm max

    mid_screw_pts: tuple[tuple[float, float], ...] = (
        (-38.0, 19.5),
        (38.0, 19.5),
        (-38.0, 76.0),
        (38.0, 76.0),
    )
    mid_counterbore_depth: float = 1.0
    mid_pilot_depth: float = 4.4      # 1.6mm flange + 4.4mm hole = 6.0mm max

    # --- Rear internal modules (inside rear_shell Z=[2.2, 13.5]) ---
    # 104050 protected LiPo pack: 42.0 x 52.0 x 11.5 mm
    bat_x0: float = -21.5
    bat_x1: float = 20.5
    bat_y0: float = 11.5
    bat_y1: float = 63.5
    bat_t: float = 11.5
    bat_gap: float = 0.45

    # 3525 enclosed speaker: 25.4 x 35.4 x 6.7 mm (factory peel-and-stick perimeter foam gasket + exposed oval cone)
    spk_x0: float = 23.0
    spk_x1: float = 48.4
    spk_y0: float = 23.0
    spk_y1: float = 58.4
    spk_t: float = 6.7
    spk_gap: float = 0.40
    spk_win_w: float = 18.0           # Exposes centered oval cone while keeping 3.7mm L/R x 4.3mm T/B gasket flange
    spk_win_h: float = 26.8
    spk_win_r: float = 8.5
    spk_rib_w: float = 1.20           # 4 slim horizontal finger-guard ribs (~80% open area, 4.4mm slots)
    spk_rib_t: float = 1.20           # Flush at Z=[0, 1.2] -> 1.0mm cone excursion gap below Z=2.2
    spk_wall_h: float = 9.6           # Raised acoustic chamber walls Z=[2.2, 11.8] (< z_split=12.0)

    # GC0308 rear camera module: 8.2 x 8.2 x 4.94 mm, measured lens barrel Ø7.0 mm
    cam_cx: float = 7.0
    cam_cy: float = 77.5
    cam_size_xy: float = 8.2
    cam_t: float = 4.94
    cam_gap: float = 0.30
    cam_lens_actual_d: float = 7.0
    cam_lens_hole_d: float = 7.60     # Ø7.0mm measured lens + 0.60mm FDM shrinkage & assembly clearance
    cam_lens_chamfer: float = 0.40
    cam_floor_t: float = 1.2          # Z=[0.0, 1.2] behind camera lens
    cam_screw_dx: float = 8.0         # Clamp M2 screws at cam_cx +/- 8.0

    # Rear retainer bar (holds 104050 battery + 3525 speaker with 0.4mm foam pad allowance)
    retainer_screw_pts: tuple[tuple[float, float], ...] = (
        (-25.0, 42.0),
        (24.0, 17.0),
    )
    retainer_t: float = 1.6

    # --- Detachable 15 deg desktop cradle ---
    cradle_tilt_deg: float = 15.0
    cradle_slot_gap: float = 0.40     # Per-side clearance -> +0.8mm total width/depth
    cradle_wall_t: float = 2.8
    cradle_base_t: float = 3.2
    cradle_front_lip_h: float = 5.5   # Well below Y=6.5 mics-keys PCB
    cradle_side_wall_h: float = 20.0  # Well below Y=31.75 TF slot & Y=55.5 USB-C
    cradle_rear_wall_h: float = 20.0  # Well below Y=23.0 speaker grille & Y=73.4 camera
    cradle_foot_back_ext: float = 24.0
    cradle_pad_d: float = 10.2
    cradle_pad_depth: float = 0.8

    # --- Derived Z planes ---
    @property
    def z_rear_inner(self) -> float:
        return self.rear_wall_t

    @property
    def z_mb_back(self) -> float:
        return self.rear_wall_t + self.rear_pocket_depth + self.mb_component_clearance + self.mb_pcb_t

    @property
    def z_mid_back(self) -> float:
        return self.z_mb_back + self.mb_standoff_h

    @property
    def z_mid_front(self) -> float:
        return self.z_mid_back + self.mid_frame_t

    @property
    def z_front_inner(self) -> float:
        return self.z_mid_front + self.screen_pocket_depth

    @property
    def total_depth(self) -> float:
        return self.z_front_inner + self.front_wall_t

    @property
    def mb_hole_world_pts(self) -> tuple[tuple[float, float], ...]:
        return (
            (self.mb_origin_x, self.mb_origin_y),
            (self.mb_origin_x + 64.0, self.mb_origin_y),
            (self.mb_origin_x, self.mb_origin_y - 44.0),
            (self.mb_origin_x + 64.0, self.mb_origin_y - 44.0),
        )

    @property
    def screen_x0(self) -> float:
        return self.screen_active_center_x - self.screen_active_w / 2.0 - self.screen_narrow_bezel

    @property
    def screen_x1(self) -> float:
        return self.screen_active_center_x + self.screen_active_w / 2.0 + self.screen_wide_bezel

    @property
    def screen_y0(self) -> float:
        return self.screen_active_center_y - self.screen_active_h / 2.0 - self.screen_vert_bezel

    @property
    def screen_y1(self) -> float:
        return self.screen_active_center_y + self.screen_active_h / 2.0 + self.screen_vert_bezel

    def validate(self) -> None:
        """Assert geometric invariants before building parts."""
        assert abs((self.screen_x1 - self.screen_x0) - self.screen_w) < 0.02
        assert abs((self.screen_y1 - self.screen_y0) - self.screen_h) < 0.02
        # Wide bezel must be on +X (right side when viewing front)
        right_bezel = self.screen_x1 - (self.screen_active_center_x + self.screen_active_w / 2.0)
        left_bezel = (self.screen_active_center_x - self.screen_active_w / 2.0) - self.screen_x0
        assert right_bezel > left_bezel + 4.0, "Wide bezel must be on +X right side"

        # M3 MainBoard pilot hole must leave >= 1.0mm solid floor under screen
        mb_hole_end = self.z_mb_back + self.mb_pilot_depth
        assert self.z_mid_front - mb_hole_end >= 1.0, (
            f"MainBoard pilot hole too close to screen: floor={self.z_mid_front - mb_hole_end:.2f}"
        )

        # M2 mics-keys pilot hole must leave >= 1.5mm front wall
        mk_hole_end = self.mk_z_back + self.mk_pcb_t + self.mk_pilot_depth
        assert self.total_depth - mk_hole_end >= 1.5, "mics-keys pilot hole too deep"

        # Corner M3 shell screw must engage front boss without breaking front wall
        shell_hole_end = self.z_split + self.shell_pilot_depth
        assert self.z_front_inner - shell_hole_end >= 2.0, "Shell M3 pilot hole too deep"

        # Left-wall USB-C/TF cutouts & recesses must stay solidly inside front_shell above z_split & mating lip
        female_lip_top = self.z_split + self.lip_h + 0.25
        assert self.usbc_z - self.usbc_recess_h / 2.0 >= self.z_split + 0.60, (
            f"USB-C outer recess too close to z_split: {self.usbc_z - self.usbc_recess_h / 2.0:.2f} vs {self.z_split:.2f}"
        )
        assert self.usbc_z - self.usbc_cut_h / 2.0 >= female_lip_top + 0.60, (
            f"USB-C through cutout too close to mating lip: {self.usbc_z - self.usbc_cut_h / 2.0:.2f} vs {female_lip_top:.2f}"
        )
        assert self.tf_z - self.tf_recess_h / 2.0 >= self.z_split + 0.60, "TF outer recess too close to z_split"

        # mid_frame left MainBoard standoffs must keep >= 0.50mm FDM clearance from front_shell inner left wall
        left_inner_wall = -self.body_w / 2.0 + self.wall_t
        left_standoff_x_min = self.mb_origin_x - self.mb_standoff_od / 2.0
        assert left_standoff_x_min >= left_inner_wall + 0.50, (
            f"mid_frame left standoffs too close to front_shell wall: {left_standoff_x_min:.2f} vs {left_inner_wall:.2f}"
        )

        # Battery clearance inside rear_shell + under MainBoard U1 (Z_min=15.09)
        bat_z_top = self.rear_wall_t + self.bat_t
        assert bat_z_top < 14.5, f"Battery too tall for U1 clearance: {bat_z_top:.2f}"

        # Camera lens aperture must include >= 0.50mm FDM shrinkage margin over measured barrel
        assert self.cam_lens_hole_d >= self.cam_lens_actual_d + 0.50, (
            f"Camera aperture too tight for FDM shrinkage: {self.cam_lens_hole_d:.2f} vs {self.cam_lens_actual_d:.2f}"
        )
        # MIC2 vertical slot and LED1 interior diffuser pocket must keep >= 1.0mm solid light-blocking wall
        mic2_right = self.mk_center_x + self.mk_mic_xs[1] + self.mk_mic_slot_w / 2.0
        led1_left = self.mk_center_x + self.mk_led_x - self.mk_led_win_w / 2.0
        assert led1_left - mic2_right >= 1.0, (
            f"Wall between MIC2 slot and LED1 diffuser pocket too thin: {led1_left - mic2_right:.2f}mm"
        )
        assert 0.35 <= self.mk_led_diffuser_t <= self.front_wall_t - 0.4, (
            f"RGB diffuser thickness out of safe range: {self.mk_led_diffuser_t:.2f}mm"
        )
        # mics-keys component vertical clearance to front_shell inner ceiling
        mk_pcb_top = self.mk_z_back + self.mk_pcb_t
        assert self.z_front_inner - (mk_pcb_top + 3.48) >= 0.80, "Switch base headroom < 0.8mm"
        assert self.z_front_inner - (mk_pcb_top + 1.57) >= 2.00, "RGB LED headroom < 2.0mm"

        # Cradle must not occlude mics-keys, TF, USB-C, speaker grille, or camera
        assert self.cradle_front_lip_h < self.mk_center_y - self.mk_h / 2.0
        assert self.cradle_side_wall_h < self.tf_y - self.tf_cut_w / 2.0
        assert self.cradle_rear_wall_h < self.spk_y0


PARAMS = EnclosureParams()
PARAMS.validate()

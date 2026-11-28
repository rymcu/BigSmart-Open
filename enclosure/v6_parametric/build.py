"""One-command parametric build, export (STL/STEP), and B-rep verification entry point."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from build123d import Compound, export_step, export_stl

ENCLOSURE_DIR = Path(__file__).resolve().parent
if str(ENCLOSURE_DIR) not in sys.path:
    sys.path.insert(0, str(ENCLOSURE_DIR))

from hardware_refs import _fast_move, load_hardware_refs
from params import PARAMS
from parts import build_all_parts, get_cradle_phone_transform, orient_for_printing
from verify import verify_all


def main() -> int:
    parser = argparse.ArgumentParser(description="Build and verify RYMCU BigSmart V6.0 parametric enclosure.")
    parser.add_argument(
        "--fast",
        action="store_true",
        help="Skip loading 52MB 3D_MainBoard-V6.0 STEP (quick geometry iteration only; run full before release).",
    )
    parser.add_argument(
        "--with-hw-assembly",
        action="store_true",
        help="Also export full assembly STEP with embedded hardware models (~360MB, gitignored).",
    )
    args = parser.parse_args()

    t0 = time.perf_counter()
    p = PARAMS
    p.validate()

    out_dir = ENCLOSURE_DIR / "out"
    stl_dir = out_dir / "stl"
    step_dir = out_dir / "step"
    render_dir = out_dir / "renders"
    for d in (out_dir, stl_dir, step_dir, render_dir):
        d.mkdir(parents=True, exist_ok=True)

    print(f"[1/4] Loading hardware references (load_mainboard={not args.fast})...")
    hw = load_hardware_refs(p, load_mainboard=not args.fast)

    print("[2/4] Building 6 parametric enclosure parts...")
    parts = build_all_parts(p, hw.screen_pin_pts)

    print("[3/4] Exporting printable STL / STEP parts & assemblies...")
    for name, solid in parts.items():
        printable = orient_for_printing(name, solid)
        export_stl(printable, str(stl_dir / f"{name}.stl"))
        export_step(solid, str(step_dir / f"{name}.step"))

    # Export handset + cradle assembly (without heavy hardware STEP)
    phone_loc = get_cradle_phone_transform(p)
    handset_children = [
        parts["front_shell"].moved(phone_loc),
        parts["mid_frame"].moved(phone_loc),
        parts["rear_shell"].moved(phone_loc),
        parts["camera_clamp"].moved(phone_loc),
        parts["rear_retainer"].moved(phone_loc),
        parts["desktop_cradle"],
    ]
    enclosure_asm = Compound(children=handset_children, label="BigSmart_V6_Enclosure_Assembly")
    export_step(enclosure_asm, str(out_dir / "bigsmart_enclosure_assembly.step"))

    if args.with_hw_assembly:
        hw_children = list(handset_children) + [
            _fast_move(hw.screen, phone_loc),
            _fast_move(hw.mics_keys, phone_loc),
            _fast_move(hw.battery, phone_loc),
            _fast_move(hw.speaker, phone_loc),
            _fast_move(hw.camera, phone_loc),
        ]
        if hw.mainboard is not None:
            hw_children.append(_fast_move(hw.mainboard, phone_loc))
        full_asm = Compound(children=hw_children, label="BigSmart_V6_Full_Assembly_With_HW")
        export_step(full_asm, str(out_dir / "bigsmart_full_assembly_with_hw.step"))

    print("[4/4] Running B-rep interference checks, screw audits, and renders...")
    report = verify_all(parts, hw, p, render_dir)
    for line in report:
        print(" ", line)

    dt = time.perf_counter() - t0
    print(f"\nCompleted in {dt:.1f}s. Output directory: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

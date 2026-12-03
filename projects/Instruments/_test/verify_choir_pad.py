# -*- coding: utf-8 -*-
"""Verify Choir Pad registry and constants."""
import sys, os
sys.path.insert(0, "/opt/data/repos/musicom/projects/Instruments")

from instrument_registry import (
    ALL_INSTRUMENTS, by_name, by_program, CHOIR_PAD,
    registry_table
)

print("=" * 60)
print("REGISTRY VERIFICATION — Choir Pad (GM91)")
print("=" * 60)

# 1. Direct import
print(f"\nCHOIR_PAD constant: {CHOIR_PAD}")
print(f"  name={CHOIR_PAD.name!r} family={CHOIR_PAD.family}")
print(f"  program={CHOIR_PAD.midi_program} gm_name={CHOIR_PAD.gm_name!r}")
print(f"  stem_label={CHOIR_PAD.stem_label!r}")
print(f"  range={CHOIR_PAD.range_min}-{CHOIR_PAD.range_max}")
print(f"  sweet_spot={CHOIR_PAD.sweet_spot}")
print(f"  solo_range={CHOIR_PAD.solo_range}")
print(f"  synthesis={CHOIR_PAD.synthesis}")
print(f"  zones={CHOIR_PAD.zones}")
print(f"  articulations={list(CHOIR_PAD.articulations)[:5]}")
print(f"  reverb_tail={CHOIR_PAD.reverb_tail}")
print(f"  eq_body={CHOIR_PAD.eq_body} eq_presence={CHOIR_PAD.eq_presence} eq_air={CHOIR_PAD.eq_air}")
print(f"  pan={CHOIR_PAD.pan}")
print(f"  humanize_dna={CHOIR_PAD.humanize_dna}")

# 2. by_name lookup
n = by_name("choir pad")
print(f"\nby_name('choir pad'): {n} (program={n.midi_program})")
assert n.midi_program == 91, f"expected GM91, got GM{n.midi_program}"

# 3. by_program lookup
p = by_program(91)
print(f"by_program(91): {p} (name={p.name!r})")

# 4. Range checks
assert CHOIR_PAD.in_range(60), "C4 should be in range"
assert CHOIR_PAD.in_range(36), "C2 should be in range"
assert CHOIR_PAD.in_range(96), "C7 should be in range"
assert not CHOIR_PAD.in_range(24), "C1 should be out of range"
assert CHOIR_PAD.in_sweet_spot(72), "C5 should be in sweet spot"
assert not CHOIR_PAD.in_sweet_spot(24), "C1 should not be in sweet spot"

# 5. Registry table — show the row
print(f"\nRegistry table (showing Synth family):")
lines = registry_table().split("\n")
for line in lines:
    if "Synth" in line or "Family" in line:
        print(line)
print(f"\n... ({len(ALL_INSTRUMENTS)} total instruments)")

# 6. Total count
print(f"\nTotal instruments: {len(ALL_INSTRUMENTS)}")
assert "choir_pad" in ALL_INSTRUMENTS, "choir_pad not in ALL_INSTRUMENTS"

print("\n✓ Registry verification PASSED")
print("=" * 60)
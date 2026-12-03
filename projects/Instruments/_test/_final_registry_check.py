# -*- coding: utf-8 -*-
"""Final registry verification for Choir Pad — prints complete proof."""
import sys
sys.path.insert(0, "/opt/data/repos/musicom/projects/Instruments")

from instrument_registry import (
    ALL_INSTRUMENTS, by_name, by_program, CHOIR_PAD, registry_table
)

print("=" * 70)
print("INSTRUMENT REGISTRY — FINAL VERIFICATION (Choir Pad GM91)")
print("=" * 70)

# 1. Verify convenience constant
print(f"\n1. CHOIR_PAD constant:")
print(f"   {CHOIR_PAD}")
assert CHOIR_PAD.midi_program == 91

# 2. by_name
print(f"\n2. by_name('choir pad'):")
inst = by_name('choir pad')
print(f"   {inst}")
assert inst.midi_program == 91

# 3. by_program
print(f"\n3. by_program(91):")
inst = by_program(91)
print(f"   {inst}")
assert inst.name.lower() == "pad 4 (choir)"

# 4. Range checks
print(f"\n4. Range checks:")
print(f"   in_range(60) = {CHOIR_PAD.in_range(60)} (C4)")
print(f"   in_range(36) = {CHOIR_PAD.in_range(36)} (C2)")
print(f"   in_range(96) = {CHOIR_PAD.in_range(96)} (C7)")
print(f"   in_range(24) = {CHOIR_PAD.in_range(24)} (C1 — out)")
print(f"   in_sweet_spot(72) = {CHOIR_PAD.in_sweet_spot(72)} (C5)")
print(f"   in_sweet_spot(24) = {CHOIR_PAD.in_sweet_spot(24)} (C1)")
assert CHOIR_PAD.in_range(60)
assert CHOIR_PAD.in_sweet_spot(72)
assert not CHOIR_PAD.in_range(24)

# 5. Key properties
print(f"\n5. Properties:")
print(f"   family={CHOIR_PAD.family}")
print(f"   gm_name={CHOIR_PAD.gm_name!r}")
print(f"   stem_label={CHOIR_PAD.stem_label!r}")
print(f"   synthesis={CHOIR_PAD.synthesis}")
print(f"   humanize_dna={CHOIR_PAD.humanize_dna}")
print(f"   reverb_tail={CHOIR_PAD.reverb_tail}")
print(f"   zones={CHOIR_PAD.zones}")

# 6. Registry table (complete, showing our row)
print(f"\n6. Registry table (full):")
print(registry_table())

# 7. Total count
print(f"\n7. Total instruments: {len(ALL_INSTRUMENTS)}")
assert len(ALL_INSTRUMENTS) == 105, f"Expected 105, got {len(ALL_INSTRUMENTS)}"

print("=" * 70)
print("✓ REGISTRY VERIFICATION COMPLETE — Choir Pad fully registered")
print("=" * 70)
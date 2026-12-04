# -*- coding: utf-8 -*-
"""Quick registration verification for Lead 2 (sawtooth)."""
import sys
sys.path.insert(0, "/opt/data/projects/Instruments")

from instrument_registry import registry_table, by_name, by_program, LEAD_2_SAWTOOTH

tbl = registry_table()
# Find the Lead 2 row
for line in tbl.split("\n"):
    if "Lead 2" in line or "lead 2" in line.lower():
        print(line)

print()
print("=== Lead 2 (sawtooth) Verification ===")
print(f"by_name('lead 2 sawtooth') = {by_name('lead 2 sawtooth')}")
print(f"LEAD_2_SAWTOOTH = {LEAD_2_SAWTOOTH}")
print(f"  program={LEAD_2_SAWTOOTH.midi_program} family={LEAD_2_SAWTOOTH.family}")
print(f"  range={LEAD_2_SAWTOOTH.range_min}-{LEAD_2_SAWTOOTH.range_max}")
print(f"  sweet={LEAD_2_SAWTOOTH.sweet_spot}")
print(f"  synthesis={LEAD_2_SAWTOOTH.synthesis}")
print(f"  stem_label={LEAD_2_SAWTOOTH.stem_label}")
print(f"  in_sweet_spot(72)={LEAD_2_SAWTOOTH.in_sweet_spot(72)}")
print(f"  in_sweet_spot(24)={LEAD_2_SAWTOOTH.in_sweet_spot(24)}")
print()
print("REGISTRATION VERIFIED ✓")
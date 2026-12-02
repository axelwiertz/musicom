# -*- coding: utf-8 -*-
"""Final registration verification for Lead 1 (square)."""
import sys
sys.path.insert(0, "/opt/data/projects/Instruments")
from instrument_registry import LEAD_1_SQUARE, by_name, by_program, registry_table

print("=== Lead 1 (square) registration check ===")
print(f"  LEAD_1_SQUARE.midi_program = {LEAD_1_SQUARE.midi_program} (should be 80)")
print(f"  by_name('lead_1_square') = {by_name('lead_1_square')}")
print(f"  by_name('Lead 1 (square)') = {by_name('Lead 1 (square)')}")
print(f"  in_sweet_spot(72) = {LEAD_1_SQUARE.in_sweet_spot(72)}")
print(f"  in_sweet_spot(24) = {LEAD_1_SQUARE.in_sweet_spot(24)}")
print(f"  range_min = {LEAD_1_SQUARE.range_min} range_max = {LEAD_1_SQUARE.range_max}")
print(f"  stem_label = {LEAD_1_SQUARE.stem_label!r}")
print(f"  synthesis = {LEAD_1_SQUARE.synthesis!r}")
print(f"  reverb_tail = {LEAD_1_SQUARE.reverb_tail}s")
print(f"  EQ_body = {LEAD_1_SQUARE.eq_body}")
print(f"  EQ_presence = {LEAD_1_SQUARE.eq_presence}")
print(f"  EQ_air = {LEAD_1_SQUARE.eq_air}")

print()
print("=== Registry table (Synth family only) ===")
for line in registry_table().split("\n"):
    if "Synth" in line or "Family" in line:
        print(line)

inst = by_name.__globals__.get("ALL_INSTRUMENTS", {})
print()
print(f"Total registered: {len(inst)}")
print("Done.")
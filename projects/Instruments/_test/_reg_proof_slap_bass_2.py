#!/usr/bin/env python3
"""Verify Slap Bass 2 registration in the registry."""
import sys
sys.path.insert(0, "/opt/data/projects/Instruments")
from instrument_registry import ALL_INSTRUMENTS, by_name, by_program, SLAP_BASS_2, registry_table

inst = by_name("slap bass 2")
print(f"by_name(slap bass 2): {inst}")
print(f"  program={inst.midi_program}, range={inst.range_min}-{inst.range_max}")
print(f"  sweet={inst.sweet_spot}, zones={inst.zones}")
print(f"  synthesis={inst.synthesis}, reverbtail={inst.reverb_tail}")
print(f"  gm_name={inst.gm_name}, stem_label={inst.stem_label}")

inst2 = by_program(37)
print(f"\nby_program(37): {inst2}")
print(f"  name={inst2.name}, family={inst2.family}")

assert SLAP_BASS_2 is inst
assert SLAP_BASS_2.midi_program == 37
assert SLAP_BASS_2.name == "Slap Bass 2"
assert SLAP_BASS_2.family == "Bass"
assert SLAP_BASS_2.stem_label == "Slap_Bass_2"
print("\nAll assertions passed!")

# Print Bass-family rows from registry table
table = registry_table()
print("\nRegistry table (Bass family):")
for line in table.split("\n"):
    if "Bass" in line or line.startswith("| Family"):
        print(line)
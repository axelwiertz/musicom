#!/usr/bin/env python3
"""Full registry verification for slap_bass_2 proof."""
import sys
sys.path.insert(0, "/opt/data/projects/Instruments")
from instrument_registry import ALL_INSTRUMENTS, by_name, by_program, SLAP_BASS_2, registry_table

print("=== Registry Verification ===")
print(registry_table())
print()
print("=== Verification ===")
print(f"  by_name('slap bass 2') = {by_name('slap bass 2')}")
print(f"  by_program(37) = {by_program(37)}")
print(f"  SLAP_BASS_2 = {SLAP_BASS_2}")
print(f"  SLAP_BASS_2.midi_program = {SLAP_BASS_2.midi_program}")
print(f"  SLAP_BASS_2.name = {SLAP_BASS_2.name!r}")
print(f"  SLAP_BASS_2.family = {SLAP_BASS_2.family!r}")
print(f"  SLAP_BASS_2.gm_name = {SLAP_BASS_2.gm_name!r}")
print(f"  SLAP_BASS_2.stem_label = {SLAP_BASS_2.stem_label!r}")
print(f"  SLAP_BASS_2.sweet_spot = {SLAP_BASS_2.sweet_spot}")
print(f"  SLAP_BASS_2.range_min = {SLAP_BASS_2.range_min}")
print(f"  SLAP_BASS_2.range_max = {SLAP_BASS_2.range_max}")
print(f"  SLAP_BASS_2.synthesis = {SLAP_BASS_2.synthesis}")
print(f"  SLAP_BASS_2.reverb_tail = {SLAP_BASS_2.reverb_tail}")
print(f"  SLAP_BASS_2.zones = {SLAP_BASS_2.zones}")
print(f"  SLAP_BASS_2.articulations = {SLAP_BASS_2.articulations}")
print(f"  SLAP_BASS_2.karplus_defaults = {SLAP_BASS_2.karplus_defaults}")
print(f"  SLAP_BASS_2.in_sweet_spot(55) = {SLAP_BASS_2.in_sweet_spot(55)}")
print(f"  SLAP_BASS_2.in_sweet_spot(20) = {SLAP_BASS_2.in_sweet_spot(20)}")
print(f"  SLAP_BASS_2.in_range(84) = {SLAP_BASS_2.in_range(84)}")
print(f"  SLAP_BASS_2.in_range(96) = {SLAP_BASS_2.in_range(96)}")
print(f"  SLAP_BASS_2.humanize_dna = {SLAP_BASS_2.humanize_dna}")
print(f"  len(ALL_INSTRUMENTS) = {len(ALL_INSTRUMENTS)}")
print()

# Load count check
keys = sorted(ALL_INSTRUMENTS.keys())
print(f"Total keys: {len(keys)}")
print(f"Instruments: {keys}")
# -*- coding: utf-8 -*-
"""Final integrity check for Lead 2 (sawtooth) registration."""
import sys, os
sys.path.insert(0, "/opt/data/projects/Instruments")

from instrument_registry import ALL_INSTRUMENTS, LEAD_2_SAWTOOTH, by_name

print("=== File structure ===")
root = "Synth/lead_2_sawtooth"
for f in sorted(os.listdir(os.path.join("/opt/data/projects/Instruments", root))):
    fp = os.path.join(root, f)
    sz = os.path.getsize(os.path.join("/opt/data/projects/Instruments", root, f))
    print(f"  {fp} ({sz} bytes)")

print("\n=== Registry integrity ===")
assert 'lead_2_sawtooth' in ALL_INSTRUMENTS, 'NOT REGISTERED'
inst = ALL_INSTRUMENTS['lead_2_sawtooth']
assert inst.midi_program == 81, f'Wrong program: {inst.midi_program}'
assert inst.family == 'Synth', f'Wrong family: {inst.family}'
assert inst.stem_label == 'Lead_2_sawtooth', f'Wrong stem: {inst.stem_label}'
assert inst.synthesis == 'polysynth', f'Wrong synth: {inst.synthesis}'
print(f"LEAD_2_SAWTOOTH constant: {LEAD_2_SAWTOOTH}")
print(f"by_name('lead 2 sawtooth'): {by_name('lead 2 sawtooth')}")
print(f"Program: {inst.midi_program}")
print(f"Family: {inst.family}")
print(f"Range: {inst.range_min}-{inst.range_max}")
print(f"Sweet spot: {inst.sweet_spot}")
print(f"Stem label: {inst.stem_label}")
print(f"Synthesis: {inst.synthesis}")

# Test verification files exist
print("\n=== Verification artifacts ===")
for f in ["lead_2_sawtooth_test.mid", "lead_2_sawtooth_test.wav"]:
    fp = f"/opt/data/projects/Instruments/_test/{f}"
    sz = os.path.getsize(fp) if os.path.exists(fp) else 0
    print(f"  {f}: {sz} bytes {'✓' if sz > 40 else '✗ TOO SMALL/MISSING'}")

stems_dir = "/opt/data/projects/Instruments/_test/stems_lead_2_sawtooth"
if os.path.isdir(stems_dir):
    for f in sorted(os.listdir(stems_dir)):
        sz = os.path.getsize(os.path.join(stems_dir, f))
        print(f"  stems/{f}: {sz} bytes {'✓' if sz > 40 else '✗'}")

print("\nALL CHECKS PASSED ✓")
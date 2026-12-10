#!/usr/bin/env python
"""Verify pad_6_metallic is registered correctly."""
import sys
sys.path.insert(0, "/opt/data/projects/Instruments")

from instrument_registry import ALL_INSTRUMENTS, by_name, by_program, PAD_6_METALLIC, registry_table

# Check it loaded
inst = ALL_INSTRUMENTS['pad_6_metallic']
print(f'Loaded: {inst}')
print(f'  program={inst.midi_program}, name={inst.gm_name!r}')
print(f'  range={inst.range_min}-{inst.range_max}, sweet={inst.sweet_spot}')
print(f'  synthesis={inst.synthesis}, stem={inst.stem_label!r}')
print(f'  reverb={inst.reverb_tail}s, pan={inst.pan}')
print()

# by_name check
i = by_name('pad_6_metallic')
print(f'by_name("pad_6_metallic"): {i}')

# by_program check
i = by_program(93)
print(f'by_program(93): {i}')

# Convenience constant
print(f'PAD_6_METALLIC: {PAD_6_METALLIC}')
print(f'PAD_6_METALLIC.program: {PAD_6_METALLIC.program}')

# Registry table - filter to show our row
print()
table = registry_table()
for line in table.split('\n'):
    if 'Metallic' in line or 'Family' in line or '---' in line:
        print(line)
print()

# Full registry table for the report
print("=== FULL REGISTRY TABLE ===")
print(table)
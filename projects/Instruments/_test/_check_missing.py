#!/usr/bin/env python3
"""Check which GM programs are NOT registered yet."""
import sys
sys.path.insert(0, "/opt/data/projects/Instruments")
from instrument_registry import ALL_INSTRUMENTS

progs = set()
for k, v in ALL_INSTRUMENTS.items():
    if v.midi_program is not None:
        progs.add(v.midi_program)

print("Registered programs:", sorted(progs))
print("Count:", len(progs))

all_gm = set(range(128))
missing = sorted(all_gm - progs)
print("Missing GM programs:", missing)
print("Missing count:", len(missing))
#!/usr/bin/env python
"""Find GM programs not yet in the registry."""
import re, inspect, sys, os
sys.path.insert(0, "/opt/data/projects/Instruments")

# Load GM_PROGRAMS from pipeline
from sound.render.pipeline import RenderPipeline
src = inspect.getsource(RenderPipeline.render_stems)
m = re.search(r'GM_PROGRAMS = \[(.*?)\]', src, re.S)
labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(',') if x.strip()]

# Load instrument registry
from instrument_registry import ALL_INSTRUMENTS
registered_progs = set()
for inst in ALL_INSTRUMENTS.values():
    if inst.midi_program is not None:
        registered_progs.add(inst.midi_program)

print("GM programs NOT in registry:")
for i, lbl in enumerate(labels):
    if i not in registered_progs:
        print(f"  GM {i:3d}: {lbl}")
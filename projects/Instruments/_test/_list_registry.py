# -*- coding: utf-8 -*-
"""List all registered instruments and their GM programs."""
import sys
sys.path.insert(0, "/opt/data/repos/musicom/projects/Instruments")

from instrument_registry import ALL_INSTRUMENTS
progs = sorted((i.midi_program, i.name, i.family) for i in ALL_INSTRUMENTS.values())
for p, n, f in progs:
    print(f'GM{p:3d}  {f:12s}  {n}')
print(f'\nTotal: {len(progs)} instruments')

# Also find free programs from pipeline
import inspect
import re
from sound.render import pipeline as pipeline_mod
src = inspect.getsource(pipeline_mod)
m = re.search(r'GM_PROGRAMS\s*=\s*\[(.*?)\]', src, re.S | re.DOTALL)
if m:
    labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(',') if x.strip()]
    print(f'\nGM_PROGRAMS has {len(labels)} entries')
    taken = {i.midi_program for i in ALL_INSTRUMENTS.values()}
    free = [(i, labels[i]) for i in range(len(labels)) if i not in taken and labels[i] not in ('None', '', 'None')]
    print(f'Free GM programs ({len(free)}):')
    for pgm, label in free:
        print(f'  GM{pgm:3d} -> {label!r}')
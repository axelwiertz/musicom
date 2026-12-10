#!/usr/bin/env python
"""Dump GM_PROGRAMS from pipeline."""
import re, inspect, sys
sys.path.insert(0, "/opt/data/projects/Instruments")
from sound.render.pipeline import RenderPipeline
src = inspect.getsource(RenderPipeline.render_stems)
m = re.search(r'GM_PROGRAMS = \[(.*?)\]', src, re.S)
labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(',') if x.strip()]
for i, lbl in enumerate(labels):
    print(f'{i:3d}: {lbl}')
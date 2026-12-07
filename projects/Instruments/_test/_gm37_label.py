#!/usr/bin/env python3
"""Check GM_PROGRAMS[37] from the pipeline."""
import ast
with open("/opt/data/repos/musicom/sound/render/pipeline.py") as f:
    content = f.read()
start = content.find("GM_PROGRAMS = [")
list_start = content.index("[", start)
depth = 0
i = list_start
for i in range(list_start, len(content)):
    if content[i] == "[": depth += 1
    elif content[i] == "]":
        depth -= 1
        if depth == 0:
            break
list_str = content[list_start:i+1]
gm_progs = ast.literal_eval(list_str)
print(f"Length: {len(gm_progs)}")
print(f"GM36 = {repr(gm_progs[36])}")
print(f"GM37 = {repr(gm_progs[37])}")
print(f"GM38 = {repr(gm_progs[38])}")
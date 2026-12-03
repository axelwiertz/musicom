# -*- coding: utf-8 -*-
"""Check GM_PROGRAMS labels and FluidR3 preset for GM91."""
import sys, inspect, re, os
sys.path.insert(0, "/opt/data/repos/musicom/projects/Instruments")

from sound.render import pipeline as pm
src = inspect.getsource(pm)
m = re.search(r'GM_PROGRAMS\s*=\s*\[(.*?)\]', src, re.S | re.DOTALL)
if m:
    labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(',') if x.strip()]
    for i in [52, 54, 88, 89, 90, 91, 92, 93]:
        print(f'GM_PROGRAMS[{i}] = {labels[i]!r}')

# Also check FluidR3 preset name for GM91
# Look for the soundfont
from sound.render.fluidsynth import discover_soundfont
sf2 = discover_soundfont()
print(f'\nSoundFont: {sf2}')

import struct
data = open(sf2, 'rb').read()
phdr_pos = data.find(b'phdr')
if phdr_pos >= 0:
    phdr_size = struct.unpack('<I', data[phdr_pos+4:phdr_pos+8])[0]
    preset_names = {}
    for i in range(phdr_size // 38):
        off = phdr_pos + 8 + i * 38
        name = data[off:off+20].split(b'\x00')[0].decode('latin1')
        preset_num, bank = struct.unpack('<HH', data[off+20:off+24])
        preset_names[(bank, preset_num)] = name
    for pgm in [52, 54, 88, 89, 90, 91, 92, 93]:
        sf2_name = preset_names.get((0, pgm), 'MISSING')
        print(f'  FluidR3 preset {pgm} = {sf2_name!r}')

# Also check the existing Synth Voice to understand formant approach
import sys
sys.path.insert(0, "/opt/data/repos/musicom/projects/Instruments")
from Synth.synth_voice.synth_voice import (
    MIDI_PROGRAM as SV_PGM, GM_NAME as SV_GM, STEM_LABEL as SV_STEM,
    SYNTHESIS as SV_SYNTH, ARTICULATIONS as SV_ART, REVERB_TAIL as SV_RT,
    PAN as SV_PAN
)
print(f'\nSynth Voice: pgm={SV_PGM} gm={SV_GM!r} stem={SV_STEM!r} synth={SV_SYNTH} reverb={SV_RT}s')
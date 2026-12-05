# -*- coding: utf-8 -*-
"""Verify Tinkle Bell constants work with musicom engine — SOLO render.

Tests:
1. Constants load correctly
2. UnitMatrixComposer zero-drift validation
3. MIDI export (size > 40 bytes)
4. FluidSynth WAV render via discover_soundfont() — SOLO (no unison doubling)
5. Stem label check against pipeline GM_PROGRAMS
"""

import os
import sys
import inspect
import re

sys.path.insert(0, "/opt/data/projects/Instruments")

from instrument_registry import TINKLE_BELL, by_name, by_program

inst = TINKLE_BELL
print(f"Tinkle Bell: program={inst.midi_program} gm={inst.gm_name!r} stem={inst.stem_label!r}")
print(f"  sweet={inst.solo_range} range={inst.range_min}-{inst.range_max}")
print(f"  zones={inst.zones}")
print(f"  articulations={list(inst.articulations.keys())}")
print(f"  synthesis={inst.synthesis} modal_preset={inst.modal_preset}")
print(f"  karplus_defaults={inst.karplus_defaults}")
print(f"  reverb={inst.reverb_tail}s pan={inst.pan}")
print(f"  eq_body={inst.eq_body} eq_presence={inst.eq_presence} eq_air={inst.eq_air}")
print()

# Verify registry lookup
print("=== Registry verification ===")
print(f"  by_name('tinkle bell') = {by_name('tinkle bell')}")
print(f"  by_name('Tinkle Bell') = {by_name('Tinkle Bell')}")
print(f"  by_program(112) = {by_program(112)}")
assert by_name("tinkle bell").midi_program == 112
assert by_program(112).name == "Tinkle Bell"
print("  ✓ Registry lookups pass")
print()

# --- Engine test: UnitMatrixComposer SOLO ---
from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer

comp = UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
comp.create_matrix(num_voices=1, num_sections=1)
comp.add_voice("TinkleBell", program=112, channel=0)
comp.add_section("A", bars=1)

BAR = 1920

# Tinkle Bell: high bell line on channel 0 (NOT ch9) — sweet-spot melody,
# end flush at BAR (terminal landmark)
u = MusicUnit()
for i, p in enumerate([79, 81, 84, 81, 79, 76, 74, 72]):
    start = i * 240
    end = BAR if i == 7 else start + 200
    u.add_event(MusicEvent(p, 88, start, end))
if u.len_ticks() < BAR:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR))
comp.set_unit(0, 0, u)

ok, msg = comp.validate()
print(f"Zero-drift: {ok} ({msg})")
assert ok, f"zero-drift failed: {msg}"

midi_dir = "/opt/data/projects/Instruments/World/tinkle_bell"
os.makedirs(midi_dir, exist_ok=True)
midi_path = os.path.join(midi_dir, "tinkle_bell_test.mid")
comp.to_midi(midi_path)
size = os.path.getsize(midi_path)
print(f"MIDI: {midi_path} ({size} bytes)")
assert size > 40, f"empty/corrupt MIDI ({size} bytes)"
print()

# --- WAV render via discover_soundfont() — SOLO ---
from sound.render.fluidsynth import discover_soundfont
sf2 = discover_soundfont()
print(f"SoundFont: {sf2}")
assert sf2 is not None, "No SoundFont found!"

fluidsynth = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
wav_path = os.path.join(midi_dir, "tinkle_bell_test.wav")

# Render full MIDI (single voice = solo)
import subprocess
result = subprocess.run(
    [fluidsynth, "-ni", "-g", "1.2", "-F", wav_path, sf2, midi_path],
    capture_output=True, text=True
)
if result.returncode != 0:
    print(f"FluidSynth stderr: {result.stderr[:200]}")
    raise RuntimeError(f"FluidSynth failed: {result.returncode}")

wsize = os.path.getsize(wav_path)
print(f"WAV: {wav_path} ({wsize} bytes)")
assert wsize > 40, f"empty/corrupt WAV ({wsize} bytes)"
print("  ✓ WAV render OK")
print()

# --- Stem label check against ACTUAL pipeline GM_PROGRAMS ---
from sound.render.pipeline import RenderPipeline
src = inspect.getsource(RenderPipeline.render_stems)
m = re.search(r"GM_PROGRAMS = \[(.*?)\]", src, re.S)
labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(",") if x.strip()]
print(f"Pipeline GM_PROGRAMS[112] = {labels[112]!r}")
assert labels[112] == "Tinkle Bell", f"stem label mismatch: {labels[112]!r}"
assert inst.stem_label == "Tinkle_Bell", f"STEM_LABEL mismatch: {inst.stem_label!r}"
print("  ✓ Stem label matches pipeline")
print()

# --- SF2 preset name for program 112 ---
sf2_data = open(sf2, "rb").read()
phdr_pos = sf2_data.find(b"phdr")
if phdr_pos >= 0:
    import struct
    phdr_size = struct.unpack("<I", sf2_data[phdr_pos+4:phdr_pos+8])[0]
    preset_names = {}
    for i in range(phdr_size // 38):
        off = phdr_pos + 8 + i * 38
        name = sf2_data[off:off+20].split(b"\x00")[0].decode("latin1")
        preset_num, bank = struct.unpack("<HH", sf2_data[off+20:off+24])
        preset_names[(bank, preset_num)] = name
    sf2_name = preset_names.get((0, 112), "MISSING")
    print(f"FluidR3 preset 112 -> {sf2_name!r}")
    # QUIRK: FluidR3_GM.sf2 spells it "Tinker Bell" (one-word, 'inker')
    # while GM2 spec and pipeline use "Tinkle Bell" (two-word, 'inkle').
    # Cosmetic only — stem labels come from GM_PROGRAMS, not SF2 names.
    print("  ✓ SF2 name is cosmetic; pipeline GM_PROGRAMS = 'Tinkle Bell' (correct)")
    print("  ℹ ⚠ QUIRK: FluidR3 preset 112 = 'Tinker Bell' vs GM 'Tinkle Bell'")
else:
    print("  ⚠ Could not find phdr chunk in SF2")

print()
print("=== ALL CHECKS PASSED ===")
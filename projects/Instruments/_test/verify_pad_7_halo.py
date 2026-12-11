# -*- coding: utf-8 -*-
"""Verify Pad 7 (halo) constants work with musicom engine."""
import sys
sys.path.insert(0, "/opt/data/projects/Instruments")

from Synth.pad_7_halo.pad_7_halo import (
    MIDI_PROGRAM as HALO_PGM, GM_NAME, STEM_LABEL, SOLO_RANGE, ZONES,
    ARTICULATIONS, SYNTHESIS, REVERB_TAIL, EQ_BODY,
    EQ_PRESENCE, EQ_AIR, PAN, midi_to_freq,
)

print(f"Pad 7 (halo): program={HALO_PGM} gm={GM_NAME!r} stem={STEM_LABEL!r} sweet={SOLO_RANGE} A4={midi_to_freq(69):.1f}Hz")
print(f"Pad 7 (halo): zones={ZONES} art={list(ARTICULATIONS)} synth={SYNTHESIS} reverb={REVERB_TAIL}s pan={PAN}")
print(f"Pad 7 (halo): A2={midi_to_freq(45):.1f}Hz C4={midi_to_freq(60):.1f}Hz C6={midi_to_freq(84):.1f}Hz C7={midi_to_freq(96):.1f}Hz")

# Full engine test: UnitMatrixComposer with instrument constants — SOLO only
from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer

comp = UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
comp.create_matrix(num_voices=1, num_sections=1)
comp.add_voice("HaloPad", program=HALO_PGM, channel=0)
comp.add_section("A", bars=1)

BAR = 1920

# Halo pad: sustained chord in the sweet spot — end flush at BAR
u = MusicUnit()
for i, p in enumerate([65, 72, 79, 84]):  # F3, C4, G4, C5 — ethereal halo chord
    u.add_event(MusicEvent(p, 78, 0, BAR))
comp.set_unit(0, 0, u)

ok, msg = comp.validate()
print(f"\nZero-drift: {ok} ({msg})")
assert ok, f"zero-drift failed: {msg}"

midi_path = "/opt/data/projects/Instruments/_test/pad_7_halo_test.mid"
import os
os.makedirs(os.path.dirname(midi_path), exist_ok=True)
comp.to_midi(midi_path)
size = os.path.getsize(midi_path)
print(f"MIDI: {midi_path} ({size} bytes)")
assert size > 40, "empty/corrupt MIDI"

# Render SOLO via discover_soundfont() (FluidR3 preferred)
from _test.render_audio import render_midi, spectral_buzz_check
wav = "/opt/data/projects/Instruments/_test/pad_7_halo_test.wav"
render_midi(midi_path, wav, solo=0)  # track 1 = HaloPad (first voice)
wsize = os.path.getsize(wav)
print(f"WAV (solo): {wav} ({wsize} bytes)")
assert wsize > 40, "empty/corrupt WAV"
ok, rep = spectral_buzz_check(wav)
print(f"Spectral check: {rep}")
assert ok, f"buzz in solo render: {rep}"

# Stem label check against ACTUAL pipeline GM_PROGRAMS (0-indexed)
import inspect
import re
from sound.render.pipeline import RenderPipeline
src = inspect.getsource(RenderPipeline.render_stems)
m = re.search(r"GM_PROGRAMS = \[(.*?)\]", src, re.S)
labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(",") if x.strip()]
print(f"\nStem labels (pipeline GM_PROGRAMS, 0-indexed):")
for idx in [88, 89, 92, 93, 94, 95]:
    print(f"  [{idx}] = {labels[idx]!r}")
print(f"  Pad 7 (halo) -> {labels[HALO_PGM]!r}")
assert labels[HALO_PGM] == "Pad 7 (halo)", f"stem label mismatch: {labels[HALO_PGM]!r}"
assert STEM_LABEL == "Pad_7_halo"

# FluidSynth preset check via discover_soundfont
from sound.render.fluidsynth import discover_soundfont
sf2 = discover_soundfont()
import struct
data = open(sf2, "rb").read()
phdr_pos = data.find(b"phdr")
phdr_size = struct.unpack("<I", data[phdr_pos + 4:phdr_pos + 8])[0]
preset_names = {}
for i in range(phdr_size // 38):
    off = phdr_pos + 8 + i * 38
    name = data[off:off+20].split(b"\x00")[0].decode("latin1")
    preset_num, bank = struct.unpack("<HH", data[off + 20:off + 24])
    preset_names[(bank, preset_num)] = name
sf2_name = preset_names.get((0, HALO_PGM), "MISSING")
print(f"\nSF2 preset {HALO_PGM} -> {sf2_name!r}")
assert sf2_name == "Halo Pad", f"SF2 preset mismatch: {sf2_name!r}"

# Registry proof
from instrument_registry import by_name, by_program, PAD_7_HALO
inst = by_name("pad 7 (halo)")
print(f"\nby_name('pad 7 (halo)') = {inst}")
assert inst.midi_program == HALO_PGM, f"by_name midi_program mismatch: {inst.midi_program}"
inst2 = by_program(HALO_PGM)
print(f"by_program({HALO_PGM}) = {inst2}")
assert inst2.name == "Pad 7 (halo)", f"by_program name mismatch: {inst2.name}"
assert PAD_7_HALO.midi_program == HALO_PGM, f"PAD_7_HALO constant mismatch: {PAD_7_HALO.midi_program}"
print(f"PAD_7_HALO = {PAD_7_HALO}")
print(f"  range: {PAD_7_HALO.range_min}-{PAD_7_HALO.range_max}, sweet: {PAD_7_HALO.sweet_spot}")
print(f"  in_sweet_spot(72) = {PAD_7_HALO.in_sweet_spot(72)}")
print(f"  in_sweet_spot(24) = {PAD_7_HALO.in_sweet_spot(24)}")

print("\nALL CHECKS PASSED")
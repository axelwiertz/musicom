# -*- coding: utf-8 -*-
"""Verify Pad 5 (bowed) constants work with musicom engine.

Follows the patter from verify_marimba.py but renders SOLO (no unison
doubling — see 2026-09-01 bugfix).
"""
import sys
sys.path.insert(0, "/opt/data/projects/Instruments")

from Synth.bowed_pad.bowed_pad import (
    MIDI_PROGRAM as PGM, GM_NAME, STEM_LABEL, SOLO_RANGE, ZONES,
    ARTICULATIONS, SYNTHESIS, REVERB_TAIL, EQ_BODY,
    EQ_PRESENCE, EQ_AIR, PAN, midi_to_freq,
    ADDITIVE_HARMONICS, POLYSYNTH_DEFAULTS, FM_DEFAULTS,
    SYNTHESIS_DEFAULTS,
)

print(f"Pad 5 (bowed): program={PGM} gm={GM_NAME!r} stem={STEM_LABEL!r} "
      f"sweet={SOLO_RANGE} A4={midi_to_freq(69):.1f}Hz")
print(f"Range: {36}–{96} zones={ZONES}")
print(f"Synth: {SYNTHESIS} reverb={REVERB_TAIL}s pan={PAN}")
print(f"Additive harmonics: {ADDITIVE_HARMONICS}")
print(f"Polysynth defaults: {POLYSYNTH_DEFAULTS}")
print(f"FM defaults: {FM_DEFAULTS}")
print(f"Synthesis defaults: {SYNTHESIS_DEFAULTS}")

# Full engine test: UnitMatrixComposer with instrument constants
from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer

comp = UnitMatrixComposer(bpm=100, ticks_per_beat=480, beats_per_bar=4)
comp.create_matrix(num_voices=2, num_sections=1)
comp.add_voice("BowedPad", program=PGM, channel=0)
# Second voice: low bass drum (octave+ below, NOT unison — avoids comb-filtering)
comp.add_voice("BassDrum", program=36, channel=9)  # GM 36 = Slap Bass 1 on ch9 is drums

comp.add_section("A", bars=2)

BAR = 1920  # ticks per bar at 120 bpm; but we used bpm=100 so let me recalc...
# Actually at any bpm, BAR = ticks_per_beat * beats_per_bar = 480 * 4 = 1920
# (ticks are absolute, not tempo-dependent)

# Track 0: Bowed pad — sustained C4-E4-G4 chord (the ethereal glass pad chord),
# ringing full 2 bars. Pad entrance with 2-note swell in second bar.
u = MusicUnit()
# First bar: hold C4-E4-G4 chord, full duration
for i, p in enumerate([60, 64, 67]):
    u.add_event(MusicEvent(p, 72, 0, BAR * 2))
# Second bar: add a high shimmer line (C5, G5) for glass sparkle
u.add_event(MusicEvent(72, 65, BAR, BAR * 2))   # C5 shimmer
u.add_event(MusicEvent(79, 62, BAR, BAR * 2))   # G5 shimmer
# Terminal landmark — pad events already fill to BAR*2 (1920*2=3840)
if u.len_ticks() < BAR * 2:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR * 2))
comp.set_unit(0, 0, u)

# Track 1: Low drum accent (channel 9 percussion, kick-like)
# Using GM note 36 (kick drum on GM map) on quarter notes
u = MusicUnit()
for i, tick in enumerate(range(0, BAR * 2, BAR // 2)):
    u.add_event(MusicEvent(36, 96, tick, tick + 120))
if u.len_ticks() < BAR * 2:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR * 2))
comp.set_unit(1, 0, u)

ok, msg = comp.validate()
print(f"\nZero-drift: {ok} ({msg})")
assert ok, f"zero-drift failed: {msg}"

import os
outdir = "/opt/data/projects/Instruments/_test"
os.makedirs(outdir, exist_ok=True)
midi_path = os.path.join(outdir, "bowed_pad_test.mid")
comp.to_midi(midi_path)
size = os.path.getsize(midi_path)
print(f"MIDI: {midi_path} ({size} bytes)")
assert size > 40, f"empty/corrupt MIDI ({size} bytes)"

# Render to WAV via FluidSynth using discover_soundfont()
from _test.render_audio import render_midi, spectral_buzz_check
fluidsynth = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"

wav = os.path.join(outdir, "bowed_pad_test.wav")
# Render: bowed pad SOLO (track 1 = first voice = "BowedPad" at index 0)
render_midi(midi_path, wav, solo=0)  # solo track 0 = first voice only
wsize = os.path.getsize(wav)
print(f"WAV (solo): {wav} ({wsize} bytes)")
assert wsize > 40, f"empty/corrupt WAV ({wsize} bytes)"

ok_buzz, rep = spectral_buzz_check(wav)
print(f"Spectral check: {rep}")
assert ok_buzz, f"buzz in solo render: {rep}"

# Stem label check against ACTUAL pipeline GM_PROGRAMS (0-indexed)
import inspect
import re
from sound.render.pipeline import RenderPipeline
src = inspect.getsource(RenderPipeline.render_stems)
m = re.search(r"GM_PROGRAMS = \[(.*?)\]", src, re.S)
labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(",") if x.strip()]
print(f"\nStem labels (pipeline GM_PROGRAMS, 0-indexed):")
for idx in [88, 89, 90, 91, 92]:
    print(f"  [{idx}] = {labels[idx]!r}")
assert labels[PGM] == "Pad 5 (bowed)", f"stem label mismatch: {labels[PGM]!r}"
assert STEM_LABEL == "Pad_5_bowed", f"STEM_LABEL mismatch: {STEM_LABEL!r}"

# Quick stem render test through RenderPipeline
out_dir = os.path.join(outdir, "stems_bowed_pad")
pipeline = RenderPipeline(fluidsynth_bin=fluidsynth, soundfont_path=None, gain=1.2)
pipeline.renderer.bin = fluidsynth
import tempfile
# Use discover_soundfont for SF2
from sound.render.fluidsynth import discover_soundfont
sf2 = discover_soundfont()
pipeline.render_stems(midi_path, out_dir, soundfont=sf2)
stem_files = sorted(os.listdir(out_dir))
print(f"\nStems rendered ({len(stem_files)} files):")
for f in stem_files:
    fp = os.path.join(out_dir, f)
    print(f"  {f} ({os.path.getsize(fp)} bytes)")
assert any("Pad_5_bowed" in f for f in stem_files), f"no bowed_pad stem in {stem_files}"
bowed_stem = [f for f in stem_files if "Pad_5_bowed" in f][0]
assert os.path.getsize(os.path.join(out_dir, bowed_stem)) > 40, "empty bowed_pad stem"

print("\nALL CHECKS PASSED")
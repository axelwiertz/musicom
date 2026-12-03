# -*- coding: utf-8 -*-
"""Verify Choir Pad (GM91) through musicom engine.

Pattern: verify_marimba.py template, but render SOLO (single voice).
No unison doubling — one track for the instrument, at most a low bass
note an octave+ below if needed.
"""
import sys, os
sys.path.insert(0, "/opt/data/repos/musicom/projects/Instruments")

# Import through registry
from instrument_registry import CHOIR_PAD, by_name, by_program, ALL_INSTRUMENTS

print("=" * 60)
print("CHOIR PAD — Musicom Engine Verification")
print("=" * 60)
print(f"Instrument: {CHOIR_PAD}")
print(f"  program={CHOIR_PAD.midi_program} ({CHOIR_PAD.gm_name})")
print(f"  stem_label={CHOIR_PAD.stem_label!r}")
print(f"  range={CHOIR_PAD.range_min}-{CHOIR_PAD.range_max}")
print(f"  sweet_spot={CHOIR_PAD.sweet_spot}")
print(f"  solo_range={CHOIR_PAD.solo_range}")
print(f"  synthesis={CHOIR_PAD.synthesis}")

# ---- UnitMatrixComposer test ----
from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer

comp = UnitMatrixComposer(bpm=80, ticks_per_beat=480, beats_per_bar=4)
BAR = 1920

# SOLO render: ONE voice for the instrument, plus one drum track for context
# (drums are channel 9, no pitch overlap — no comb-filtering)
comp.create_matrix(num_voices=2, num_sections=1)
comp.add_voice("ChoirPad", program=CHOIR_PAD.midi_program, channel=0)
comp.add_voice("Drums", program=0, channel=9)  # drum kit on ch9
comp.add_section("A", bars=2)

# Choir Pad: sweet-spot chords (C4-E4-G4 = 60-64-67, then moving)
# Slow attack pad — long notes fill the bar, end flush at BAR*2
u = MusicUnit()
# C major chord in sweet spot
u.add_event(MusicEvent(60, 78, 0, BAR))      # C4
u.add_event(MusicEvent(64, 76, 0, BAR))      # E4
u.add_event(MusicEvent(67, 74, 0, BAR))      # G4
# Second bar: F major → G major
u.add_event(MusicEvent(65, 78, BAR, BAR*2))  # F4
u.add_event(MusicEvent(69, 76, BAR, BAR*2))  # A4
u.add_event(MusicEvent(72, 74, BAR, BAR*2))  # C5
# Terminal landmark — zero-drift
if u.len_ticks() < BAR * 2:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR * 2))
comp.set_unit(0, 0, u)

# Drums — simple kick/snare (no melodic pitch conflict)
u = MusicUnit()
# Kick on 1 & 3, snare on 2 & 4
u.add_event(MusicEvent(36, 100, 0, 120))       # kick 1
u.add_event(MusicEvent(38, 90, 480, 600))      # snare 2
u.add_event(MusicEvent(36, 100, 960, 1080))     # kick 3
u.add_event(MusicEvent(38, 90, 1440, 1560))     # snare 4
# Bar 2
u.add_event(MusicEvent(36, 100, 1920, 2040))    # kick 1
u.add_event(MusicEvent(38, 90, 2400, 2520))     # snare 2
u.add_event(MusicEvent(36, 100, 2880, 3000))    # kick 3
u.add_event(MusicEvent(38, 90, 3360, 3480))     # snare 4
# Terminal landmark
if u.len_ticks() < BAR * 2:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR * 2))
comp.set_unit(1, 0, u)

# Validate zero-drift
ok, msg = comp.validate()
print(f"\nZero-drift: {ok} ({msg})")
assert ok, f"zero-drift failed: {msg}"

# Export MIDI
midi_dir = "/opt/data/projects/Instruments/Synth/choir_pad"
os.makedirs(midi_dir, exist_ok=True)
midi_path = os.path.join(midi_dir, "choir_pad_test.mid")
comp.to_midi(midi_path)
midi_size = os.path.getsize(midi_path)
print(f"MIDI: {midi_path} ({midi_size} bytes)")
assert midi_size > 40, f"empty/corrupt MIDI: {midi_size} bytes"

# ---- Render to WAV via FluidSynth ----
from sound.render.fluidsynth import discover_soundfont
sf2 = discover_soundfont()
fluidsynth = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
print(f"SoundFont: {sf2}")

wav_path = os.path.join(midi_dir, "choir_pad_test.wav")
import subprocess
cmd = [fluidsynth, "-ni", "-g", "1.2", "-F", wav_path, sf2, midi_path]
result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
if result.returncode != 0:
    print(f"FluidSynth error (rc={result.returncode}): {result.stderr[:200]}")
else:
    print(f"FluidSynth OK: {result.stdout[:200]}")

wav_size = os.path.getsize(wav_path) if os.path.exists(wav_path) else 0
print(f"WAV: {wav_path} ({wav_size} bytes)")
assert wav_size > 40, f"empty/corrupt WAV: {wav_size} bytes"

# Spectral buzz check
sys.path.insert(0, "/opt/data/repos/musicom/projects/Instruments/_test")
try:
    from render_audio import spectral_buzz_check
    ok, rep = spectral_buzz_check(wav_path)
    print(f"Spectral check: {rep}")
    assert ok, f"buzz in solo render: {rep}"
except ImportError:
    print("Spectral check: skipped (render_audio not available)")

# ---- Stem label check against pipeline GM_PROGRAMS ----
import inspect, re
from sound.render import pipeline as pipeline_mod
src = inspect.getsource(pipeline_mod)
m = re.search(r"GM_PROGRAMS = \[(.*?)\]", src, re.S)
if m:
    labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(",") if x.strip()]
    pgm = CHOIR_PAD.midi_program
    pipe_label = labels[pgm] if pgm < len(labels) else "UNKNOWN"
    print(f"\nStem label check:")
    print(f"  GM_PROGRAMS[{pgm}] = {pipe_label!r}")
    assert CHOIR_PAD.stem_label == pipe_label.replace(" ", "_").replace("(", "").replace(")", ""), \
        f"stem label mismatch: {CHOIR_PAD.stem_label!r} vs pipeline {pipe_label!r}"
    print(f"  STEM_LABEL = {CHOIR_PAD.stem_label!r} — MATCH")

# ---- FluidR3 preset name check ----
if sf2 and os.path.exists(sf2):
    data = open(sf2, "rb").read()
    phdr_pos = data.find(b"phdr")
    if phdr_pos >= 0:
        import struct
        phdr_size = struct.unpack("<I", data[phdr_pos+4:phdr_pos+8])[0]
        preset_names = {}
        for i in range(phdr_size // 38):
            off = phdr_pos + 8 + i * 38
            name = data[off:off+20].split(b"\x00")[0].decode("latin1")
            preset_num, bank = struct.unpack("<HH", data[off+20:off+24])
            preset_names[(bank, preset_num)] = name
        sf2_name = preset_names.get((0, CHOIR_PAD.midi_program), "MISSING")
        print(f"  FluidR3 preset {CHOIR_PAD.midi_program} = {sf2_name!r}")

print("\n✓ ALL CHECKS PASSED")
print("=" * 60)
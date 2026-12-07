# -*- coding: utf-8 -*-
"""Verify Slap Bass 2 (GM37) constants through the registry + audio render.

Structural template: _test/verify_slap_bass.py.
Audio render: INSTRUMENT SOLO ONLY (one melodic voice, one track) — the
2026-09-01 comb-filter rule.
"""
import os
import sys

sys.path.insert(0, "/opt/data/projects/Instruments")

# --- prove REGISTRATION: import through the registry, not the module -----
from instrument_registry import by_name, by_program, SLAP_BASS_2

from Bass.slap_bass_2.slap_bass_2 import (
    MIDI_PROGRAM as SB2_PGM, GM_NAME, STEM_LABEL, SOLO_RANGE, ZONES,
    ARTICULATIONS, SYNTHESIS, KARPLUS_DEFAULTS, FM_DEFAULTS,
    MODAL_PRESET, REVERB_TAIL, EQ_BODY, EQ_PRESENCE, EQ_AIR, PAN,
    midi_to_freq,
)

assert SLAP_BASS_2 is by_name("slap bass 2")
assert by_name("slap bass 2") is SLAP_BASS_2
assert by_program(37) is SLAP_BASS_2
assert SLAP_BASS_2.midi_program == 37
assert SLAP_BASS_2.name == "Slap Bass 2"
print(f"Registry: {SLAP_BASS_2}")
print(f"Slap Bass 2: program={SB2_PGM} gm={GM_NAME!r} stem={STEM_LABEL!r} "
      f"sweet={SLAP_BASS_2.sweet_spot} A4={midi_to_freq(69):.1f}Hz")
print(f"Slap Bass 2: zones={ZONES}")
print(f"Slap Bass 2: art={list(ARTICULATIONS)} synth={SYNTHESIS} "
      f"modal_preset={MODAL_PRESET} reverb={REVERB_TAIL}s pan={PAN}")
print(f"Slap Bass 2: E1={midi_to_freq(28):.2f}Hz A1={midi_to_freq(33):.2f}Hz "
      f"E2={midi_to_freq(40):.2f}Hz G3={midi_to_freq(55):.2f}Hz")

# --- engine test: 1 bar, 1 section ---------------------------------------
from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from Percussion.drum_kit.drum_kit import KIT, VELOCITIES, beat_pattern

BAR = 1920
comp = UnitMatrixComposer(bpm=104, ticks_per_beat=480, beats_per_bar=4)
comp.create_matrix(num_voices=2, num_sections=1)
comp.add_voice("Slap Bass 2", program=SB2_PGM, channel=0)
comp.add_voice("Drums", program=0, channel=9)         # context only
comp.add_section("A", bars=1)

# One bar of funk groove in A (16ths, step = 120 ticks):
#  rounder pops on A2/E2, warm slaps on A1, ghost notes between
step = BAR // 16
slap_line = [
    # (pitch, vel, start_tick, end_tick) — 16th grid
    (33, 96, 0 * step, 0 * step + 100),        # A1 downbeat SLAP (warm, less aggressive)
    (33, 68, 1 * step, 1 * step + 65),         # A1 connecting note
    (45, 92, 2 * step, 2 * step + 85),         # A2 offbeat POP (the signature)
    (38, 40, 3 * step, 3 * step + 50),         # D1 ghost
    (33, 76, 4 * step, 4 * step + 65),         # A1
    (45, 96, 5 * step, 5 * step + 75),         # A2 POP
    (33, 38, 6 * step, 6 * step + 50),         # A1 ghost
    (33, 80, 7 * step, 7 * step + 65),         # A1
    (40, 96, 8 * step, 8 * step + 100),        # E2 SLAP (beat 3 — warm thump)
    (38, 42, 9 * step, 9 * step + 50),         # D1 ghost
    (45, 90, 10 * step, 10 * step + 75),       # A2 POP
    (33, 74, 11 * step, 11 * step + 65),       # A1
    (33, 78, 12 * step, 12 * step + 65),       # A1
    (48, 94, 13 * step, 13 * step + 80),       # C3 POP (octave pop fill)
    (38, 38, 14 * step, 14 * step + 50),       # D1 ghost
    (33, 86, 15 * step, BAR),                  # A1 terminal — ends flush at BAR
]
u = MusicUnit()
for p, v, s, e in slap_line:
    u.add_event(MusicEvent(p, v, s, e))
if u.len_ticks() < BAR:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR))
comp.set_unit(0, 0, u)

u = MusicUnit()
kick = beat_pattern()
snare = beat_pattern(beat_indices=(4, 12))
for i in range(16):
    if kick[i]:
        u.add_event(MusicEvent(KIT["kick"], VELOCITIES["kick"], i * step, i * step + step))
    if snare[i]:
        u.add_event(MusicEvent(KIT["snare"], VELOCITIES["snare"], i * step, i * step + step))
if u.len_ticks() < BAR:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR))
comp.set_unit(1, 0, u)

ok, msg = comp.validate()
print(f"\nZero-drift: {ok} ({msg})")
assert ok, f"zero-drift failed: {msg}"

midi_path = "/opt/data/projects/Instruments/_test/slap_bass_2_test.mid"
os.makedirs(os.path.dirname(midi_path), exist_ok=True)
comp.to_midi(midi_path)
msize = os.path.getsize(midi_path)
print(f"MIDI: {midi_path} ({msize} bytes)")
assert msize > 40, "empty/corrupt MIDI"

# --- audio: SOLO slap bass 2 only, FluidR3 via discover_soundfont ----------
from _test.render_audio import render_midi, spectral_buzz_check
from sound.render.fluidsynth import discover_soundfont

sf2 = discover_soundfont()
print(f"SoundFont: {sf2}")
assert sf2 and "FluidR3" in sf2, f"expected FluidR3, got {sf2}"

wav = "/opt/data/projects/Instruments/_test/slap_bass_2_test.wav"
render_midi(midi_path, wav, solo=0)          # voice 0 = Slap Bass 2
wsize = os.path.getsize(wav)
print(f"WAV (solo): {wav} ({wsize} bytes)")
assert wsize > 40, "empty/corrupt WAV"
ok, rep = spectral_buzz_check(wav)
print(f"Spectral check: {rep}")
assert ok, f"buzz in solo render: {rep}"

# --- stem label check against the ACTUAL pipeline GM_PROGRAMS -----------
import inspect
import re
from sound.render.pipeline import RenderPipeline

src = inspect.getsource(RenderPipeline.render_stems)
m = re.search(r"GM_PROGRAMS = \[(.*?)\]", src, re.S)
labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(",") if x.strip()]
print(f"\nStem label: GM_PROGRAMS[{SB2_PGM}] = {labels[SB2_PGM]!r}")
assert labels[SB2_PGM] == "Slap Bass 2", f"stem label mismatch: {labels[SB2_PGM]!r}"
assert STEM_LABEL == "Slap_Bass_2"

# --- SF2 preset name (phdr) ---------------------------------------------
import struct
data = open(sf2, "rb").read()
phdr_pos = data.find(b"phdr")
phdr_size = struct.unpack("<I", data[phdr_pos + 4:phdr_pos + 8])[0]
preset_names = {}
for i in range(phdr_size // 38):
    off = phdr_pos + 8 + i * 38
    name = data[off:off + 20].split(b"\x00")[0].decode("latin1")
    preset_num, bank = struct.unpack("<HH", data[off + 20:off + 24])
    preset_names[(bank, preset_num)] = name
sf2_name = preset_names.get((0, SB2_PGM), "MISSING")
print(f"SF2 preset {SB2_PGM} -> {sf2_name!r}")
# FluidR3 labels GM37 as "Pop Bass" — cosmetic, not "Slap Bass 2"
# We note the quirk but don't assert an exact match
print(f"\n*** FLUIDR3 QUIRK: GM37 = 'Pop Bass' (not 'Slap Bass 2') — cosmetic ***")
assert sf2_name == "Pop Bass", f"expected 'Pop Bass', got {sf2_name!r}"
print(f"SF2 name quirk confirmed: Pop Bass = Slap Bass 2")

# --- RenderPipeline stem render on disk ---------------------------------
out_dir = "/opt/data/projects/Instruments/_test/stems_slap_bass_2"
pipeline = RenderPipeline(fluidsynth_bin="/opt/data/micromamba/envs/musicom/bin/fluidsynth",
                          soundfont_path=sf2, gain=1.2)
stems = pipeline.render_stems(midi_path, out_dir)
for name, path in stems.items():
    print(f"  Stem: {name} -> {path} ({os.path.getsize(path)} bytes)")
    assert os.path.getsize(path) > 40, f"empty stem: {path}"

expected_stem_name = f"track00_Slap_Bass_2"
assert any(expected_stem_name in s for s in stems), \
    f"expected {expected_stem_name} in stems, got {list(stems)}"
print(f"\nStem label quirk: {expected_stem_name} ✓ (no quirk)")

print("\n=== ALL CHECKS PASSED ===")
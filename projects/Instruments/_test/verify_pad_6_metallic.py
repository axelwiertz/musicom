# -*- coding: utf-8 -*-
"""Verify Pad 6 (metallic) constants work with musicom engine."""
import sys, os
sys.path.insert(0, "/opt/data/projects/Instruments")

from Synth.pad_6_metallic.pad_6_metallic import (
    MIDI_PROGRAM as PGM, GM_NAME, STEM_LABEL, SOLO_RANGE, ZONES,
    ARTICULATIONS, SYNTHESIS, REVERB_TAIL, EQ_BODY,
    EQ_PRESENCE, EQ_AIR, PAN, midi_to_freq,
)

print(f"Pad 6 (metallic): program={PGM} gm={GM_NAME!r} stem={STEM_LABEL!r} sweet={SOLO_RANGE} A4={midi_to_freq(69):.1f}Hz")
print(f"  zones={ZONES} art={list(ARTICULATIONS)} synth={SYNTHESIS} reverb={REVERB_TAIL}s pan={PAN}")
print(f"  A2={midi_to_freq(45):.1f}Hz C4={midi_to_freq(60):.1f}Hz C6={midi_to_freq(84):.1f}Hz C7={midi_to_freq(96):.1f}Hz")

# Full engine test: UnitMatrixComposer with instrument constants — SOLO only
from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer

comp = UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
comp.create_matrix(num_voices=1, num_sections=1)
comp.add_voice("Pad_6_metallic", program=PGM, channel=0)
comp.add_section("A", bars=1)

BAR = 1920

# Pad 6 (metallic): solo pad — Cmaj7 chord (C4-E4-G4-B4) sustained for 1 bar
# Chordal voice: 4-note chord in the sweet spot
u = MusicUnit()
for p in [60, 64, 67, 71]:   # C4-E4-G4-B4
    u.add_event(MusicEvent(p, 80, 0, BAR))
if u.len_ticks() < BAR:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR))
comp.set_unit(0, 0, u)

ok, msg = comp.validate()
print(f"\nZero-drift: {ok} ({msg})")
assert ok, f"zero-drift failed: {msg}"

midi_path = "/opt/data/projects/Instruments/_test/pad_6_metallic_test.mid"
os.makedirs(os.path.dirname(midi_path), exist_ok=True)
comp.to_midi(midi_path)
size = os.path.getsize(midi_path)
print(f"MIDI: {midi_path} ({size} bytes)")
assert size > 40, f"empty/corrupt MIDI ({size} bytes)"

# Render SOLO via discover_soundfont()
from _test.render_audio import render_midi, spectral_buzz_check

wav = "/opt/data/projects/Instruments/_test/pad_6_metallic_test.wav"
render_midi(midi_path, wav, solo=0)  # track 1 = Pad 6 (first/only voice)
wsize = os.path.getsize(wav)
print(f"WAV (solo): {wav} ({wsize} bytes)")
assert wsize > 40, f"empty/corrupt WAV ({wsize} bytes)"

# Spectral check
ok, rep = spectral_buzz_check(wav)
print(f"Spectral check: {rep}")
assert ok, f"buzz in solo render: {rep}"

# Stem label check against ACTUAL pipeline GM_PROGRAMS (0-indexed)
import inspect, re
from sound.render.pipeline import RenderPipeline
src = inspect.getsource(RenderPipeline.render_stems)
m = re.search(r"GM_PROGRAMS = \[(.*?)\]", src, re.S)
labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(",") if x.strip()]
print(f"\nStem labels (pipeline GM_PROGRAMS, 0-indexed):")
for idx in [93]:
    print(f"  [{idx}] = {labels[idx]!r}")
print(f"  Pad 6 -> {labels[PGM]!r}")
assert labels[PGM] == "Pad 6 (metallic)", f"stem label mismatch: {labels[PGM]!r}"
assert STEM_LABEL == "Pad_6_metallic", f"STEM_LABEL mismatch: {STEM_LABEL!r}"

# Check stem label sanitation: parens stripped, spaces -> underscores
expected_stem = "Pad_6_metallic"
assert STEM_LABEL == expected_stem, f"expected {expected_stem!r}, got {STEM_LABEL!r}"
print(f"  Stem label: {STEM_LABEL!r} (matches expected {expected_stem!r})")

# FluidR3 preset name for program 93
sf2_path = None
from sound.render.fluidsynth import discover_soundfont
sf2_path = discover_soundfont()
if sf2_path:
    import struct
    data = open(sf2_path, "rb").read()
    phdr_pos = data.find(b"phdr")
    phdr_size = struct.unpack("<I", data[phdr_pos + 4:phdr_pos + 8])[0]
    preset_names = {}
    for i in range(phdr_size // 38):
        off = phdr_pos + 8 + i * 38
        name = data[off:off+20].split(b"\x00")[0].decode("latin1")
        preset_num, bank = struct.unpack("<HH", data[off + 20:off + 24])
        preset_names[(bank, preset_num)] = name
    sf2_name = preset_names.get((0, PGM), "MISSING")
    print(f"SF2 preset {PGM} -> {sf2_name!r}")
    assert sf2_name == "Metal Pad", f"SF2 preset mismatch: {sf2_name!r}"

print("\nALL CHECKS PASSED")
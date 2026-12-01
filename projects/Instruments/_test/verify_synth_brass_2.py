# -*- coding: utf-8 -*-
"""Verify Synth Brass 2 constants work with musicom engine.

GM63 = Synth Brass 2 — the softer/darker sibling of GM62 Synth Brass 1.
Rendered SOLO (one voice, one track — no unison doubling, per 2026-09-01
comb-filter rule). Drums on ch9 for context only.
"""
import sys
sys.path.insert(0, "/opt/data/projects/Instruments")

from Synth.synth_brass_2.synth_brass_2 import (
    MIDI_PROGRAM as SB2_PGM, GM_NAME, STEM_LABEL, SOLO_RANGE, ZONES,
    ARTICULATIONS, SYNTHESIS, POLYSYNTH_DEFAULTS, FM_DEFAULTS, ADDITIVE_DEFAULTS,
    REVERB_TAIL, EQ_BODY, EQ_PRESENCE, EQ_AIR, PAN, midi_to_freq,
)

print(f"Synth Brass 2: program={SB2_PGM} gm={GM_NAME!r} stem={STEM_LABEL!r} sweet={SOLO_RANGE} A4={midi_to_freq(69):.1f}Hz")
print(f"Synth Brass 2: zones={ZONES} art={list(ARTICULATIONS)} synth={SYNTHESIS} reverb={REVERB_TAIL}s pan={PAN}")
print(f"Synth Brass 2: C2={midi_to_freq(36):.1f}Hz C3={midi_to_freq(48):.1f}Hz C4={midi_to_freq(60):.1f}Hz C6={midi_to_freq(84):.1f}Hz")
print(f"Synth Brass 2: polysynth_defaults cutoff={POLYSYNTH_DEFAULTS['filter_cutoff']} Hz "
      f"attack={POLYSYNTH_DEFAULTS['env_attack']}s "
      f"release={POLYSYNTH_DEFAULTS['env_release']}s")

# Full engine test: UnitMatrixComposer with instrument constants
from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer, create_chord_unit

comp = UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
comp.create_matrix(num_voices=2, num_sections=1)
comp.add_voice("SynthBrass2", program=SB2_PGM, channel=0)
comp.add_voice("DrumKit", program=0, channel=9)  # percussion on ch9
comp.add_section("A", bars=1)

BAR = 1920

# Synth Brass 2: sustained Cmaj7 chord in the sweet spot — the pad voice.
# Hold the full bar so the slow attack speaks. Terminal landmark at BAR.
u = MusicUnit()
for p in [60, 64, 67, 71]:  # C4-E4-G4-B4 = Cmaj7
    u.add_event(MusicEvent(p, 78, 0, BAR))
if u.len_ticks() < BAR:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR))
comp.set_unit(0, 0, u)

# Drums: simple kick+snare+hat pattern on ch9 for context
u = MusicUnit()
for tick, p in [(0, 36), (240, 42), (480, 38), (720, 42),
                 (960, 36), (1200, 42), (1440, 38), (1680, 42)]:
    u.add_event(MusicEvent(p, 80, tick, tick + 120))
if u.len_ticks() < BAR:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR))
comp.set_unit(1, 0, u)

ok, msg = comp.validate()
print(f"\nZero-drift: {ok} ({msg})")
assert ok, f"zero-drift failed: {msg}"

midi_path = "/opt/data/projects/Instruments/_test/synth_brass_2_test.mid"
import os
os.makedirs(os.path.dirname(midi_path), exist_ok=True)
comp.to_midi(midi_path)
size = os.path.getsize(midi_path)
print(f"MIDI: {midi_path} ({size} bytes)")
assert size > 40, "empty/corrupt MIDI"

# Render SOLO (instrument only) via discover_soundfont()
from _test.render_audio import render_midi, spectral_buzz_check
wav = "/opt/data/projects/Instruments/_test/synth_brass_2_test.wav"
render_midi(midi_path, wav, solo=0)  # track 1 = Synth Brass 2 (first voice)
wsize = os.path.getsize(wav)
print(f"WAV (solo): {wav} ({wsize} bytes)")
assert wsize > 40, "empty/corrupt WAV"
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
for idx in [62, 63, 64]:
    print(f"  [{idx}] = {labels[idx]!r}")
print(f"  Synth Brass 2 -> {labels[SB2_PGM]!r}")
pipeline_label = labels[SB2_PGM]
sanitized = pipeline_label.replace(" ", "_").replace("(", "").replace(")", "").replace("/", "_")
assert sanitized == STEM_LABEL, f"stem label mismatch: {sanitized!r} vs {STEM_LABEL!r}"

# SF2 preset name verification from FluidR3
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
sf2_name = preset_names.get((0, SB2_PGM), "MISSING")
print(f"\nSF2 preset {SB2_PGM} -> {sf2_name!r}")
print(f"SF2 preset 62 -> {preset_names.get((0, 62), 'MISSING')!r} (sibling check)")

# Full RenderPipeline stem render
out_dir = "/opt/data/projects/Instruments/_test/stems_synth_brass_2"
pipeline = RenderPipeline(soundfont_path=sf2, gain=1.2)
pipeline.render_stems(midi_path, out_dir)
stem_files = sorted(os.listdir(out_dir))
print(f"\nStems rendered ({len(stem_files)} files):")
for f in stem_files:
    fp = os.path.join(out_dir, f)
    print(f"  {f} ({os.path.getsize(fp)} bytes)")
assert any("Synth_Brass_2" in f for f in stem_files), f"no Synth Brass 2 stem in {stem_files}"
sb2_stem = [f for f in stem_files if "Synth_Brass_2" in f][0]
assert os.path.getsize(os.path.join(out_dir, sb2_stem)) > 40, "empty Synth Brass 2 stem"

# PolySynth smoke test: synthesize a quick brass note
from sound.synthesis.polysynth import PolyVoice
import numpy as np
pv = PolyVoice(sample_rate=22050)
pv.osc1.waveform = POLYSYNTH_DEFAULTS["osc1_waveform"]           # saw
pv.osc2.waveform = POLYSYNTH_DEFAULTS["osc2_waveform"]           # saw
pv.osc2.detune_cents = POLYSYNTH_DEFAULTS["osc2_detune_cents"]   # +5c (narrower than GM62)
pv.osc3.waveform = POLYSYNTH_DEFAULTS["osc3_waveform"]           # square
pv.osc3.level = POLYSYNTH_DEFAULTS["osc3_level"]
pv.filter.cutoff = POLYSYNTH_DEFAULTS["filter_cutoff"]           # 2100 Hz (lower than GM62)
pv.filter.resonance = POLYSYNTH_DEFAULTS["filter_resonance"]     # 0.30 (gentler than GM62)
pv.env1.set(attack=POLYSYNTH_DEFAULTS["env_attack"],             # 0.04 s (slower than GM62)
            decay=POLYSYNTH_DEFAULTS["env_decay"],
            sustain=POLYSYNTH_DEFAULTS["env_sustain"],
            release=POLYSYNTH_DEFAULTS["env_release"])
pv.env2.set(attack=POLYSYNTH_DEFAULTS["env_attack"],
            decay=POLYSYNTH_DEFAULTS["env_decay"],
            sustain=POLYSYNTH_DEFAULTS["env_sustain"],
            release=POLYSYNTH_DEFAULTS["env_release"])
freq = 440.0 * 2.0 ** ((60 - 69) / 12.0)  # C4 = 261.63 Hz
audio = pv.render_note(freq=freq, duration=2.0)
peak = float(np.max(np.abs(audio)))
late_rms = float(np.sqrt(np.mean(audio[int(1.0 * 22050):int(1.5 * 22050)] ** 2)))
print(f"PolySynth synth_brass_2 (C4): peak={peak:.3f} sustain_rms={late_rms:.4f}")
assert peak > 0, "polysynth synth_brass_2 render silent"
assert late_rms > 0.01, "brass pad sustain should hold (not fast decay)"

print("\nALL CHECKS PASSED")
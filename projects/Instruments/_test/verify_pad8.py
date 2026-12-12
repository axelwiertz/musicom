# -*- coding: utf-8 -*-
"""Verify Pad 8 (sweep) constants work with musicom engine.

GM95 = Pad 8 (sweep) — the filter-sweep synth pad, the final member of
the GM pad family (pads 1-7 already registered). Rendered SOLO (one voice,
one track — no unison doubling, per 2026-09-01 comb-filter rule).
Drums on ch9 for context only.
"""
import sys
sys.path.insert(0, "/opt/data/projects/Instruments")

from Synth.pad_8_sweep.pad_8_sweep import (
    MIDI_PROGRAM as P8_PGM, GM_NAME, STEM_LABEL, SOLO_RANGE, ZONES,
    ARTICULATIONS, SYNTHESIS, POLYSYNTH_DEFAULTS, FM_DEFAULTS, ADDITIVE_DEFAULTS,
    REVERB_TAIL, EQ_BODY, EQ_PRESENCE, EQ_AIR, PAN, midi_to_freq,
)

print(f"Pad 8 (sweep): program={P8_PGM} gm={GM_NAME!r} stem={STEM_LABEL!r} sweet={SOLO_RANGE} A4={midi_to_freq(69):.1f}Hz")
print(f"Pad 8 (sweep): zones={ZONES} art={list(ARTICULATIONS)} synth={SYNTHESIS} reverb={REVERB_TAIL}s pan={PAN}")
print(f"Pad 8 (sweep): C2={midi_to_freq(36):.1f}Hz C3={midi_to_freq(48):.1f}Hz C4={midi_to_freq(60):.1f}Hz C6={midi_to_freq(84):.1f}Hz")
print(f"Pad 8 (sweep): polysynth_defaults cutoff={POLYSYNTH_DEFAULTS['filter_cutoff']} Hz "
      f"filter_env_attack={POLYSYNTH_DEFAULTS['filter_env_attack']}s "
      f"filter_env_amount={POLYSYNTH_DEFAULTS['filter_env_amount']}")

# Registry check
from instrument_registry import ALL_INSTRUMENTS, by_name, by_program, registry_table, PAD_8_SWEEP
print(f"\nRegistry:")
print(f"  PAD_8_SWEEP = {PAD_8_SWEEP}")
print(f"  by_name('pad_8_sweep') = {by_name('pad_8_sweep')}")
print(f"  by_program(95) = {by_program(95)}")
print(f"  PAD_8_SWEEP.stem_label = {PAD_8_SWEEP.stem_label!r}")
print(f"  PAD_8_SWEEP.synthesis = {PAD_8_SWEEP.synthesis!r}")
assert PAD_8_SWEEP.midi_program == 95
assert PAD_8_SWEEP.stem_label == "Pad_8_sweep"
assert PAD_8_SWEEP.gm_name == "Pad 8 (sweep)"

# Print registry table and find our row
print("\nRegistry table (Pad 7 + Pad 8 rows):")
for line in registry_table().split('\n'):
    if 'Pad 7' in line or 'Pad 8' in line or 'Pad_7' in line or 'Pad_8' in line:
        print(f"  {line}")

# Full engine test: UnitMatrixComposer with instrument constants
from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer

comp = UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
comp.create_matrix(num_voices=2, num_sections=1)
comp.add_voice("Pad8Sweep", program=P8_PGM, channel=0)
comp.add_voice("DrumKit", program=0, channel=9)  # percussion on ch9
comp.add_section("A", bars=1)

BAR = 1920

# Pad 8 (sweep): sustained Cmaj7 chord in the sweet spot — the pad voice.
# Hold the full bar so the filter envelope has time to open.
# Terminal landmark at BAR.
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

midi_path = "/opt/data/projects/Instruments/_test/pad_8_sweep_test.mid"
import os
os.makedirs(os.path.dirname(midi_path), exist_ok=True)
comp.to_midi(midi_path)
size = os.path.getsize(midi_path)
print(f"MIDI: {midi_path} ({size} bytes)")
assert size > 40, "empty/corrupt MIDI"

# Render SOLO (instrument only) via discover_soundfont()
from _test.render_audio import render_midi, spectral_buzz_check
wav = "/opt/data/projects/Instruments/_test/pad_8_sweep_test.wav"
render_midi(midi_path, wav, solo=0)  # track 1 = Pad 8 (sweep) (first voice)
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
for idx in [94, 95, 96]:
    print(f"  [{idx}] = {labels[idx]!r}")
print(f"  Pad 8 (sweep) -> {labels[P8_PGM]!r}")
pipeline_label = labels[P8_PGM]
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
sf2_name = preset_names.get((0, P8_PGM), "MISSING")
print(f"\nSF2 preset {P8_PGM} -> {sf2_name!r}")
print(f"SF2 preset 94 -> {preset_names.get((0, 94), 'MISSING')!r} (sibling check)")

# Full RenderPipeline stem render
out_dir = "/opt/data/projects/Instruments/_test/stems_pad_8_sweep"
pipeline = RenderPipeline(soundfont_path=sf2, gain=1.2)
pipeline.render_stems(midi_path, out_dir)
stem_files = sorted(os.listdir(out_dir))
print(f"\nStems rendered ({len(stem_files)} files):")
for f in stem_files:
    fp = os.path.join(out_dir, f)
    print(f"  {f} ({os.path.getsize(fp)} bytes)")
assert any("Pad_8_sweep" in f for f in stem_files), f"no Pad_8_sweep stem in {stem_files}"
p8_stem = [f for f in stem_files if "Pad_8_sweep" in f][0]
assert os.path.getsize(os.path.join(out_dir, p8_stem)) > 40, "empty Pad 8 (sweep) stem"

# PolySynth smoke test: synthesize a quick sweep-pad note
from sound.synthesis.polysynth import PolyVoice
import numpy as np
pv = PolyVoice(sample_rate=22050)
pv.osc1.waveform = POLYSYNTH_DEFAULTS["osc1_waveform"]           # saw
pv.osc2.waveform = POLYSYNTH_DEFAULTS["osc2_waveform"]           # saw
pv.osc2.detune_cents = POLYSYNTH_DEFAULTS["osc2_detune_cents"]   # +4c
pv.osc3.waveform = POLYSYNTH_DEFAULTS["osc3_waveform"]           # triangle
pv.osc3.level = POLYSYNTH_DEFAULTS["osc3_level"]
pv.filter.cutoff = POLYSYNTH_DEFAULTS["filter_cutoff"]           # 1800 Hz
pv.filter.resonance = POLYSYNTH_DEFAULTS["filter_resonance"]     # 0.55
pv.filter.env_amount = POLYSYNTH_DEFAULTS["filter_env_amount"]   # 0.70
# Amp envelope (env1): fast VCA attack
pv.env1.set(attack=POLYSYNTH_DEFAULTS["env_attack"],
            decay=POLYSYNTH_DEFAULTS["env_decay"],
            sustain=POLYSYNTH_DEFAULTS["env_sustain"],
            release=POLYSYNTH_DEFAULTS["env_release"])
# Filter envelope (env2): slow sweep
pv.env2.set(attack=POLYSYNTH_DEFAULTS["filter_env_attack"],
            decay=POLYSYNTH_DEFAULTS["filter_env_decay"],
            sustain=POLYSYNTH_DEFAULTS["filter_env_sustain"],
            release=POLYSYNTH_DEFAULTS["filter_env_release"])
freq = 440.0 * 2.0 ** ((60 - 69) / 12.0)  # C4 = 261.63 Hz
audio = pv.render_note(freq=freq, duration=2.0)
peak = float(np.max(np.abs(audio)))
late_rms = float(np.sqrt(np.mean(audio[int(1.0 * 22050):int(1.5 * 22050)] ** 2)))
print(f"\nPolySynth pad_8_sweep (C4): peak={peak:.3f} sustain_rms={late_rms:.4f}")
assert peak > 0, "polysynth pad_8_sweep render silent"
assert late_rms > 0.01, "sweep pad sustain should hold (not fast decay)"

print("\nALL CHECKS PASSED")

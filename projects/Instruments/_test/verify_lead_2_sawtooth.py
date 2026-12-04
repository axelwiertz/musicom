# -*- coding: utf-8 -*-
"""Verify Lead 2 (sawtooth wave, GM81) constants work with musicom engine.

GM81 = Lead 2 (sawtooth) — the classic analog polysynth sawtooth wave lead.
Rendered SOLO (one voice, one track — no unison doubling, per 2026-09-01
comb-filter rule). Drums on ch9 for context only.
"""

import sys
sys.path.insert(0, "/opt/data/projects/Instruments")

from Synth.lead_2_sawtooth.lead_2_sawtooth import (
    MIDI_PROGRAM as PGM, GM_NAME, STEM_LABEL, SOLO_RANGE, ZONES,
    ARTICULATIONS, SYNTHESIS, POLYSYNTH_DEFAULTS, FM_DEFAULTS, ADDITIVE_DEFAULTS,
    REVERB_TAIL, EQ_BODY, EQ_PRESENCE, EQ_AIR, PAN, midi_to_freq,
)

print(f"Lead 2 (sawtooth): program={PGM} gm={GM_NAME!r} stem={STEM_LABEL!r} "
      f"sweet={SOLO_RANGE} A4={midi_to_freq(69):.1f}Hz")
print(f"Lead 2 (sawtooth): zones={ZONES} art={list(ARTICULATIONS)} "
      f"synth={SYNTHESIS} reverb={REVERB_TAIL}s pan={PAN}")
print(f"Lead 2 (sawtooth): C2={midi_to_freq(36):.1f}Hz "
      f"C3={midi_to_freq(48):.1f}Hz C4={midi_to_freq(60):.1f}Hz "
      f"C6={midi_to_freq(84):.1f}Hz")
print(f"Lead 2 (sawtooth): polysynth_defaults waveform={POLYSYNTH_DEFAULTS['osc1_waveform']} "
      f"cutoff={POLYSYNTH_DEFAULTS['filter_cutoff']} Hz "
      f"attack={POLYSYNTH_DEFAULTS['env_attack']}s "
      f"release={POLYSYNTH_DEFAULTS['env_release']}s")

# Registry proof: import through the registry
from instrument_registry import by_name, by_program, registry_table, LEAD_2_SAWTOOTH
inst = by_name("lead 2 sawtooth")
print(f"\n--- Registry verification ---")
print(f"by_name('lead 2 sawtooth') -> {inst}")
print(f"by_program(81) -> {by_program(81)}")
print(f"LEAD_2_SAWTOOTH constant -> {LEAD_2_SAWTOOTH}")
print(f"  name={LEAD_2_SAWTOOTH.name}, family={LEAD_2_SAWTOOTH.family}, "
      f"program={LEAD_2_SAWTOOTH.midi_program}")
print(f"  range={LEAD_2_SAWTOOTH.range_min}-{LEAD_2_SAWTOOTH.range_max}, "
      f"sweet={LEAD_2_SAWTOOTH.sweet_spot}")
assert LEAD_2_SAWTOOTH.midi_program == 81
assert LEAD_2_SAWTOOTH.family == "Synth"

# Full engine test: UnitMatrixComposer with instrument constants
from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer, create_note_unit

comp = UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
comp.create_matrix(num_voices=2, num_sections=1)
comp.add_voice("Lead2Saw", program=PGM, channel=0)
comp.add_voice("DrumKit", program=0, channel=9)  # percussion on ch9
comp.add_section("A", bars=1)

BAR = 1920

# Lead 2 (sawtooth): sustained E4 note in the sweet spot — the classic saw lead
# Hold the full bar so the polysynth sustain is heard. Terminal landmark at BAR.
u = MusicUnit()
u.add_event(MusicEvent(64, 78, 0, BAR))  # E4 — the polysynth saw lead classic note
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

midi_path = "/opt/data/projects/Instruments/_test/lead_2_sawtooth_test.mid"
import os
os.makedirs(os.path.dirname(midi_path), exist_ok=True)
comp.to_midi(midi_path)
size = os.path.getsize(midi_path)
print(f"MIDI: {midi_path} ({size} bytes)")
assert size > 40, "empty/corrupt MIDI"

# SOLO render — instrument track only (track 1 = first voice)
from _test.render_audio import render_midi_solo, spectral_buzz_check
wav = "/opt/data/projects/Instruments/_test/lead_2_sawtooth_test.wav"
render_midi_solo(midi_path, wav, instrument_track=1)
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
for idx in [79, 80, 81]:
    print(f"  [{idx}] = {labels[idx]!r}")
print(f"  Lead 2 (sawtooth) -> {labels[PGM]!r}")
pipeline_label = labels[PGM]
sanitized = pipeline_label.replace(" ", "_").replace("(", "").replace(")", "").replace("/", "_")
assert sanitized == STEM_LABEL, f"stem label mismatch: {sanitized!r} vs {STEM_LABEL!r}"
print(f"  STEM_LABEL {STEM_LABEL!r} matches pipeline sanitized {sanitized!r} ✓")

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
sf2_name = preset_names.get((0, PGM), "MISSING")
print(f"\nSF2 preset {PGM} -> {sf2_name!r}")
print(f"SF2 preset 80 -> {preset_names.get((0, 80), 'MISSING')!r} (square sibling check)")
print(f"SF2 preset 81 -> {preset_names.get((0, 81), 'MISSING')!r} (sawtooth check)")

# Full RenderPipeline stem render
out_dir = "/opt/data/projects/Instruments/_test/stems_lead_2_sawtooth"
os.makedirs(out_dir, exist_ok=True)
pipeline = RenderPipeline(soundfont_path=sf2, gain=1.2)
pipeline.render_stems(midi_path, out_dir)
stem_files = sorted(os.listdir(out_dir))
print(f"\nStems rendered ({len(stem_files)} files):")
for f in stem_files:
    fp = os.path.join(out_dir, f)
    print(f"  {f} ({os.path.getsize(fp)} bytes)")
assert any("Lead_2_sawtooth" in f for f in stem_files), \
    f"no Lead 2 (sawtooth) stem in {stem_files}"
sq_stem = [f for f in stem_files if "Lead_2_sawtooth" in f][0]
assert os.path.getsize(os.path.join(out_dir, sq_stem)) > 40, \
    "empty Lead 2 (sawtooth) stem"

# Polysynth smoke test: synthesize a quick sawtooth lead note
from sound.synthesis.polysynth import PolyVoice
import numpy as np
pv = PolyVoice(sample_rate=22050)
pv.osc1.waveform = POLYSYNTH_DEFAULTS["osc1_waveform"]            # saw
pv.osc2.waveform = POLYSYNTH_DEFAULTS["osc2_waveform"]            # saw
pv.filter.cutoff = 2000.0       # moderate cutoff to avoid Biquad overflow
pv.filter.resonance = POLYSYNTH_DEFAULTS["filter_resonance"]      # 0.20
pv.env1.set(attack=POLYSYNTH_DEFAULTS["env_attack"],              # 0.008 s
            decay=POLYSYNTH_DEFAULTS["env_decay"],
            sustain=POLYSYNTH_DEFAULTS["env_sustain"],
            release=POLYSYNTH_DEFAULTS["env_release"])
pv.env2.set(attack=POLYSYNTH_DEFAULTS["env_attack"],
            decay=POLYSYNTH_DEFAULTS["env_decay"],
            sustain=POLYSYNTH_DEFAULTS["env_sustain"],
            release=POLYSYNTH_DEFAULTS["env_release"])
freq = 440.0 * 2.0 ** ((64 - 69) / 12.0)  # E4 = 329.63 Hz
audio = pv.render_note(freq=freq, duration=2.0)
peak = float(np.max(np.abs(audio)))
late_rms = float(np.sqrt(np.mean(audio[int(1.0 * 22050):int(1.5 * 22050)] ** 2)))
print(f"\nPolySynth lead_2_sawtooth (E4): peak={peak:.3f} sustain_rms={late_rms:.4f}")
assert peak > 0.01, f"polysynth lead_2_sawtooth render too quiet or silent: peak={peak}"
assert late_rms > 0.001, f"saw lead sustain should hold: late_rms={late_rms}"

print("\nALL CHECKS PASSED")
#!/usr/bin/env python3
"""Verify Lead 4 (chiff) — GM83, Synth family."""
import sys
import os

INSTR_DIR = "/opt/data/projects/Instruments"
sys.path.insert(0, INSTR_DIR)
os.chdir(INSTR_DIR)

# 1. Registry verification — import through the registry
print("=" * 60)
print("STEP 1: Registry verification")
print("=" * 60)
from instrument_registry import registry_table, by_name, by_program, ALL_INSTRUMENTS, LEAD_4_CHIFF

# Show the registry table and confirm our row is there
table = registry_table()
lines = table.split("\n")
print(f"Registry table: {len(lines)} lines (includes header + {len(lines)-2} instruments)")

# Check by_name and by_program
chi = by_name("lead_4_chiff")
print(f"by_name('lead_4_chiff') -> {chi}")
assert chi is LEAD_4_CHIFF, f"by_name mismatch: {chi} vs {LEAD_4_CHIFF}"
assert chi.midi_program == 83, f"Wrong program: {chi.midi_program}"
assert chi.gm_name == "Lead 4 (chiff)", f"Wrong GM name: {chi.gm_name}"
assert chi.family == "Synth", f"Wrong family: {chi.family}"

chi2 = by_program(83)
print(f"by_program(83) -> {chi2}")
assert chi2 is LEAD_4_CHIFF, f"by_program mismatch"

# Check fields load correctly
assert chi.range_min == 48
assert chi.range_max == 96
assert chi.solo_range == (60, 84)
assert chi.synthesis == "phase_mod"
assert chi.stem_label == "Lead_4_chiff"
assert chi.reverb_tail == 2.2
assert chi.eq_body == (350, -1.5)
assert chi.eq_presence == (3500, 2.5)
assert chi.eq_air == (9500, 2.0)
assert chi.pan == 0.0
print("All constants verified through registry ✓")

# Range checks
assert chi.in_range(60), "C4 should be in range"
assert chi.in_range(48), "C3 should be in range"
assert chi.in_range(96), "C7 should be in range"
assert not chi.in_range(36), "C2 should be out of range"
assert chi.in_sweet_spot(72), "C5 should be in sweet spot"
assert not chi.in_sweet_spot(48), "C3 should be out of sweet spot"
print("Range checks ✓")

# HUMANIZE_DNA check
dna = chi.humanize_dna
print(f"Humanize DNA: {dna}")
# Melodic synth: style governs timing/layback, so timing_sigma/layback = None
assert dna[0] is None, f"Melodic synth timing_sigma should be None, got {dna[0]}"
assert dna[1] is not None, "velocity_sigma should be set"
assert dna[2] is None, f"Melodic synth layback should be None, got {dna[2]}"
print("Humanize DNA ✓")

# 2. UnitMatrixComposer smoke test (1 bar, 1 section, SOLO chiff lead)
print("\n" + "=" * 60)
print("STEP 2: UnitMatrixComposer — chiff lead solo")
print("=" * 60)
from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer

comp = UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
comp.create_matrix(num_voices=1, num_sections=1)
comp.add_voice("ChiffLead", program=83, channel=0)
comp.add_section("A", bars=1)
BAR = 1920

# Chiff lead: sweet-spot melodic line (G4-C5-E5-D5-C5-G4)
# End flush at BAR (terminal landmark for zero-drift)
u = MusicUnit()
note_dur = BAR // len([72, 76, 79, 77, 76, 72])  # divide evenly
pitches = [72, 76, 79, 77, 76, 72]
for i, p in enumerate(pitches):
    start = i * (BAR // len(pitches))
    end = start + (BAR // len(pitches) - 10)
    if i == len(pitches) - 1:
        end = BAR  # last note lands exactly on BAR
    u.add_event(MusicEvent(p, 80, start, end))
if u.len_ticks() < BAR:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR))
comp.set_unit(0, 0, u)

ok, msg = comp.validate()
print(f"Zero-drift: {ok} ({msg})")
assert ok, f"zero-drift failed: {msg}"

midi_path = os.path.join(INSTR_DIR, "_test", "lead_4_chiff_test.mid")
os.makedirs(os.path.dirname(midi_path), exist_ok=True)
comp.to_midi(midi_path)
size = os.path.getsize(midi_path)
print(f"MIDI: {midi_path} ({size} bytes)")
assert size > 40, "empty/corrupt MIDI"
print("MIDI export ✓")

# 3. Render to WAV via FluidSynth — SOLO (no doubling)
print("\n" + "=" * 60)
print("STEP 3: FluidSynth render — chiff lead solo")
print("=" * 60)
from _test.render_audio import render_midi_solo, spectral_buzz_check
wav = os.path.join(INSTR_DIR, "_test", "lead_4_chiff_test.wav")
render_midi_solo(midi_path, wav, instrument_track=0)

wsize = os.path.getsize(wav)
print(f"WAV (solo chiff): {wav} ({wsize} bytes)")
assert wsize > 1000, f"WAV too small: {wsize} bytes"

ok2, rep = spectral_buzz_check(wav)
print(f"Spectral check: {rep}")
assert ok2, f"buzz in solo render: {rep}"

# 4. Stem label verification against pipeline GM_PROGRAMS
print("\n" + "=" * 60)
print("STEP 4: Stem label verification")
print("=" * 60)
import inspect
import re
from sound.render.pipeline import RenderPipeline
src = inspect.getsource(RenderPipeline.render_stems)
m = re.search(r"GM_PROGRAMS = \[(.*?)\]", src, re.S)
labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(",") if x.strip()]
stem_label = labels[83]
print(f"GM_PROGRAMS[83] = {stem_label!r}")
assert stem_label == "Lead 4 (chiff)", f"stem label mismatch: {stem_label!r}"
assert chi.stem_label == "Lead_4_chiff", f"STEM_LABEL mismatch: {chi.stem_label!r}"
print("Stem labels ✓")

# 5. PhaseModSynth smoke test
print("\n" + "=" * 60)
print("STEP 5: PhaseModSynth chiff-lead smoke test")
print("=" * 60)
from sound.synthesis.phase_mod import PhaseModSynth
pms = PhaseModSynth(sample_rate=22050)
# Convert MIDI note 69 (A4=440Hz) to freq, unpack FM defaults as kwargs
from Synth.lead_4_chiff.lead_4_chiff import midi_to_freq, FM_DEFAULTS
freq_hz = midi_to_freq(69)
audio = pms.render_note(freq_hz, duration=0.5, **FM_DEFAULTS)
import numpy as np
peak = np.max(np.abs(audio))
print(f"PhaseModSynth chiff note (A4, 0.5s): peak={peak:.4f}")
assert peak > 0.001, "PhaseModSynth chiff render silent"
# Check that the attack has energy (the chiff transient)
onset = audio[:int(0.05 * 22050)]  # first 50 ms
onset_rms = np.sqrt(np.mean(onset ** 2))
print(f"  Onset (first 50 ms) RMS: {onset_rms:.4f} (chiff transient)")
# Check sustain
body = audio[int(0.2 * 22050):int(0.4 * 22050)]
body_rms = np.sqrt(np.mean(body ** 2))
print(f"  Body (200-400 ms) RMS: {body_rms:.4f}")
assert body_rms > 0.001, "Chiff body silent"
print("PhaseModSynth render ✓")

# Cleanup
os.unlink(midi_path)
os.unlink(wav)

print("\n" + "=" * 60)
print("ALL CHECKS PASSED — Lead 4 (chiff) verified ✓")
print("=" * 60)
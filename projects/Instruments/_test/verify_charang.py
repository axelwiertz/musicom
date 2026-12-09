# -*- coding: utf-8 -*-
"""Verify Lead 5 (charang, GM84) — musicom engine test.

Full end-to-end verification through the registry:
1. Load constants via instrument_registry (proves registration)
2. UnitMatrixComposer with charang SOLO (one voice, no unison doubling)
3. Zero-drift validation
4. MIDI export (size > 40 bytes)
5. FluidSynth WAV render via discover_soundfont()
6. Spectral buzz check (4–8 kHz band)
7. Stem label check against pipeline GM_PROGRAMS
8. Registration proof
"""

import os
import sys

INSTR_DIR = "/opt/data/projects/Instruments"
sys.path.insert(0, INSTR_DIR)

# 1. Load constants THROUGH THE REGISTRY
from instrument_registry import by_name, by_program, CHARANG

print("=" * 60)
print("LEAD 5 (CHARANG) — GM84 VERIFICATION")
print("=" * 60)

# Print all constants
c = CHARANG
print(f"\nCHARANG: program={c.midi_program} gm={c.gm_name!r} stem={c.stem_label!r}")
print(f"  range={c.range_min}-{c.range_max} solo={c.solo_range} sweet={c.sweet_spot}")
print(f"  synthesis={c.synthesis} reverb={c.reverb_tail}s pan={c.pan}")
print(f"  zones={c.zones}")
print(f"  articulations={list(c.articulations) if c.articulations else 'N/A'}")
print(f"  fm_defaults={c.fm_defaults}")
print(f"  synthesis_defaults={c.synthesis_defaults}")
print(f"  polysynth_defaults={c.polysynth_defaults}")

# Registration proof
print(f"\n--- Registration proof ---")
print(f"by_name('charang') = {by_name('charang')}")
print(f"by_name('Lead 5 (charang)') = {by_name('Lead 5 (charang)')}")
print(f"by_program(84) = {by_program(84)}")
print(f"by_program(83) = {by_program(83)} (distinct — Lead 4 chiff)")
assert by_name('charang').midi_program == 84
assert by_program(84).midi_program == 84
assert by_program(84).gm_name == "Lead 5 (charang)"
assert by_program(83).midi_program == 83  # distinct
print("  Registration: OK — all lookups resolve correctly")

# Sweet spot checks
assert c.in_sweet_spot(72) == True, "G5 should be in sweet spot"
assert c.in_sweet_spot(36) == False, "C2 should NOT be in sweet spot"
assert c.in_sweet_spot(67) == True, "G4 should be in sweet spot"
print("  Sweet spot: OK")

# Humanize DNA
print(f"  humanize_dna = {c.humanize_dna}")
assert c.humanize_dna[0] is None  # timing governed by style
assert c.humanize_dna[1] == 4.0   # Synth family velocity sigma

# Stem label
print(f"  stem_label = {c.stem_label!r}")
assert c.stem_label == "Lead_5_charang", f"stem label mismatch: {c.stem_label!r}"

# 2. Full engine test: UnitMatrixComposer — CHARANG SOLO only
from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer

comp = UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
comp.create_matrix(num_voices=1, num_sections=1)
comp.add_voice("Charang", program=c.midi_program, channel=0)
comp.add_section("A", bars=1)

BAR = 1920

# Charang solo: aggressive lead line in the G4–C6 sweet spot
# Single voice — NO second melodic patch on the same pitches
u = MusicUnit()
pitches = [67, 71, 74, 79, 84, 79, 74, 67]  # G4 B4 D5 G5 C6 G5 D5 G4
for i, p in enumerate(pitches):
    start = i * 240
    end = BAR if i == len(pitches) - 1 else i * 240 + 220
    u.add_event(MusicEvent(p, 88, start, end))

# Ensure terminal landmark at BAR (zero-drift invariant)
if u.len_ticks() < BAR:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR))

comp.set_unit(0, 0, u)

# 3. Zero-drift validation
ok, msg = comp.validate()
print(f"\nZero-drift: {ok} ({msg})")
assert ok, f"zero-drift failed: {msg}"

# 4. MIDI export
midi_dir = "/opt/data/projects/Instruments/_test"
os.makedirs(midi_dir, exist_ok=True)
midi_path = os.path.join(midi_dir, "charang_test.mid")
comp.to_midi(midi_path)
midi_size = os.path.getsize(midi_path)
print(f"MIDI: {midi_path} ({midi_size} bytes)")
assert midi_size > 40, f"empty/corrupt MIDI: {midi_size} bytes"

# 5. FluidSynth WAV render via discover_soundfont() — SOLO
from _test.render_audio import render_midi_solo, spectral_buzz_check

wav = os.path.join(midi_dir, "charang_test.wav")
render_midi_solo(midi_path, wav, instrument_track=0)
wav_size = os.path.getsize(wav)
print(f"WAV (solo): {wav} ({wav_size} bytes)")
assert wav_size > 40, f"empty/corrupt WAV: {wav_size} bytes"

# 6. Spectral buzz check
ok_buzz, buzz_report = spectral_buzz_check(wav)
print(f"Spectral check: {buzz_report}")
assert ok_buzz, f"buzz in solo render: {buzz_report}"

# 7. Stem label check against pipeline GM_PROGRAMS
import inspect
import re
from sound.render.pipeline import RenderPipeline
src = inspect.getsource(RenderPipeline.render_stems)
m = re.search(r"GM_PROGRAMS = \[(.*?)\]", src, re.S)
labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(",") if x.strip()]
pipeline_label = labels[84]
print(f"\nPipeline GM_PROGRAMS[84] = {pipeline_label!r}")
assert pipeline_label == "Lead 5 (charang)", f"pipeline label mismatch: {pipeline_label!r}"
assert c.stem_label == "Lead_5_charang", f"stem label mismatch: {c.stem_label!r}"
# Verify sanitized form matches
sanitized = pipeline_label.replace(" ", "_").replace("(", "").replace(")", "").replace("/", "_")
assert sanitized == "Lead_5_charang", f"santizied mismatch: {sanitized!r}"
print(f"  Sanitized stem = {sanitized!r} ✓")
print(f"  Stem label: OK")

print("\n" + "=" * 60)
print("ALL CHECKS PASSED ✓")
print("=" * 60)

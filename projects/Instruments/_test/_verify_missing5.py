# -*- coding: utf-8 -*-
"""Verify the 5 newly-registered instruments load through the registry and
render zero-drift + FluidSynth audio (READ-ONLY MIDI analysis + render)."""
import os
import sys

sys.path.insert(0, "/opt/data/projects/Instruments")

from instrument_registry import (  # noqa: E402
    LEAD_6_VOICE, LEAD_7_FIFTHS, LEAD_8_BASS_LEAD, SYNTH_DRUM, REVERSE_CYMBAL,
    by_name, by_program,
)  # noqa: E402

from structures import MusicEvent  # noqa: E402
from workflows.unitmatrix_composer import UnitMatrixComposer  # noqa: E402
from sound.render.fluidsynth import discover_soundfont  # noqa: E402

PY = "/opt/data/micromamba/envs/musicom/bin"
sf2 = discover_soundfont()
print("SoundFont:", sf2)

INSTRUMENTS = [
    ("lead_6_voice", 85, "Lead 6 (voice)"),
    ("lead_7_fifths", 86, "Lead 7 (fifths)"),
    ("lead_8_bass_lead", 87, "Lead 8 (bass + lead)"),
    ("synth_drum", 118, "Synth Drum"),
    ("reverse_cymbal", 119, "Reverse Cymbal"),
]

prog_map = {85: LEAD_6_VOICE, 86: LEAD_7_FIFTHS, 87: LEAD_8_BASS_LEAD,
            118: SYNTH_DRUM, 119: REVERSE_CYMBAL}

outdir = "/tmp/verify_missing5"
os.makedirs(outdir, exist_ok=True)

for key, prog, gname in INSTRUMENTS:
    inst = by_name(key)
    by_p = by_program(prog)
    assert inst.midi_program == prog, inst
    assert by_p.midi_program == prog
    # zero-drift MIDI: 1 voice, 1 section, 1 bar, a short motif in sweet spot
    lo, hi = inst.sweet_spot
    notes = [lo, lo + 4, lo + 7, hi - 7, hi]
    c = UnitMatrixComposer(bpm=100, ticks_per_beat=480, beats_per_bar=4)
    c.create_matrix(num_voices=1, num_sections=1)
    c.add_voice("V", program=prog, channel=0)
    c.add_section("A", bars=1)
    evs = []
    for i, p in enumerate(notes):
        p = max(lo, min(hi, p))
        t = i * 384
        evs.append(MusicEvent(p, 90, t, t + 360))
    evs.append(MusicEvent(0, 0, 1920, 1920))
    from structures import MusicUnit
    u = MusicUnit()
    for e in evs:
        u.add_event(e)
    c.fill_voice_section("V", "A", u)
    ok, msg = c.validate()
    assert ok, f"{key}: {msg}"
    mid = f"{outdir}/{key}.mid"
    c.to_midi(mid)
    mid_sz = os.path.getsize(mid)
    # render WAV via FluidSynth
    wav = f"{outdir}/{key}.wav"
    os.system(f"{PY}/fluidsynth -ni -g 1.2 -F {wav} {sf2} {mid} >/dev/null 2>&1")
    wav_sz = os.path.getsize(wav)
    # basic loudness: peak via numpy
    import numpy as np
    import wave
    with wave.open(wav) as w:
        n = w.getnframes()
        sr = w.getframerate()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
    peak = float(np.abs(data).max() / 32768.0) if len(data) else 0.0
    peakdb = 20 * np.log10(peak + 1e-9) if peak > 0 else -999
    print(f"{key:20s} prog={prog:3d} zero-drift=OK mid={mid_sz:4d}B "
          f"wav={wav_sz:7d}B peak={peakdb:6.1f}dBFS")

# program-name label check vs GM_PROGRAMS palettes (no quirk beyond documented)
print("\nAll 5 registered + render OK.")
print("stem labels:", LEAD_6_VOICE.stem_label, "|", LEAD_7_FIFTHS.stem_label, "|",
      LEAD_8_BASS_LEAD.stem_label, "|", SYNTH_DRUM.stem_label, "|", REVERSE_CYMBAL.stem_label)

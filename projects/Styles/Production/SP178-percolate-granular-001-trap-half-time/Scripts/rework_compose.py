# -*- coding: utf-8 -*-
"""Rework 001-trap-half-time to pass the 3-rule pre-flight gate.

Fixes (harmonic rule only — grid sync = 0 off-grid, zero-drift already clean):
  1. 808 bass roots [28,28,35,31] = E,E,B,G clash with the pad chords
     (E-natural vs pad Eb; B-natural vs bar1 Eb-major).  Re-root to the
     bar chords: [24,24,27,31] = C, C, Eb, G (root of bar0 Cm(maj7), root of
     bar1 Eb-major, 3rd of bar1).
  2. Lead motif F (pc 5) is a non-chord tone in bar0 Cm(maj7) {C,Eb,G,B}.
     Replace the minor-pentatonic scale with the bar0 chord-tone arpeggio
     C5 E_b5 G5 E_b5.

Regenerates the clean MIDI via the musicom engine (validate + to_midi).
"""
from pathlib import Path

from structures import MusicEvent, MusicUnit, MidiInstrument
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.provenance import write_provenance, AI_ASSISTED

TPB = 480
BEATS = 4
BAR = TPB * BEATS
EIGHTH = TPB // 2
SIXTEENTH = TPB // 4
BPM = 140
SECTIONS = 4
BARS_PER_SECTION = 4
SECTION = BAR * BARS_PER_SECTION

ROOT = Path("/opt/data/repos/musicom/projects/Styles")
OUT = ROOT / "Production" / "SP178-percolate-granular-001-trap-half-time"
MIDI_DIR = OUT / "MIDI"
for d in (MIDI_DIR,):
    d.mkdir(parents=True, exist_ok=True)


def euclidean(pulses, steps, rotation=0):
    out = [False] * steps
    bucket = 0.0
    idx = 0
    for _ in range(steps):
        bucket += pulses
        if bucket >= steps:
            bucket -= steps
            out[idx] = True
        idx += 1
    return out[rotation:] + out[:rotation]


def clamp(events, sec):
    for e in events:
        if e.end_tick > sec:
            e.end_tick = sec
        if e.start_tick > sec:
            e.start_tick = sec - 10
    if not events or events[-1].end_tick < sec:
        events.append(MusicEvent(pitch=0, volume=0,
                                 start_tick=sec - 10, end_tick=sec))
    return events


def unit(events, sec):
    return MusicUnit(events=clamp(events, sec))


def build_kick():
    ev = []
    for i, hit in enumerate(euclidean(2, 16, rotation=0)):
        if hit:
            t = i * SIXTEENTH
            ev.append(MusicEvent(pitch=36, volume=105, start_tick=t,
                                 end_tick=t + SIXTEENTH))
    ev.append(MusicEvent(pitch=38, volume=100, start_tick=8 * SIXTEENTH,
                         end_tick=8 * SIXTEENTH + SIXTEENTH))
    return unit(ev, SECTION)


def build_hat():
    ev = []
    for i in range(16):
        t = i * SIXTEENTH
        vel = 60 if i % 2 == 0 else 75
        ev.append(MusicEvent(pitch=70, volume=vel, start_tick=t,
                             end_tick=t + SIXTEENTH))
    for j in range(4):
        t = 14 * SIXTEENTH + j * (SIXTEENTH // 2)
        ev.append(MusicEvent(pitch=70, volume=90, start_tick=t,
                             end_tick=t + SIXTEENTH // 2))
    return unit(ev, SECTION)


def build_808():
    # FIXED: roots re-anchored to bar0 (Cm(maj7)=C) and bar1 (Eb-major=Eb).
    roots = [24, 24, 27, 31]  # C1, C1, Eb1, G1
    ev = []
    for i, r in enumerate(roots):
        t = i * (BAR // 2)
        ev.append(MusicEvent(pitch=r, volume=95, start_tick=t,
                             end_tick=t + BAR // 2))
    return unit(ev, SECTION)


def build_pad():
    chords = [
        [48, 51, 55, 59],   # Cm(maj7): C Eb G B
        [51, 55, 58, 63],   # Eb:  Eb G Bb Eb
        [43, 47, 50, 55],   # G:   G B D G
        [48, 51, 55, 59],   # Cm(maj7)
    ]
    ev = []
    for ci, ch in enumerate(chords):
        t = ci * BAR
        for p in ch:
            ev.append(MusicEvent(pitch=p, volume=65, start_tick=t,
                                 end_tick=t + BAR))
    return unit(ev, SECTION)


def build_lead():
    # FIXED: bar0 Cm(maj7) chord-tone arpeggio C5 Eb5 G5 Eb5 (no out-of-chord F).
    scale = [72, 75, 79]  # C5, Eb5, G5
    motif = [
        (0, 0, 1.0), (1.5, 1, 0.5), (2.0, 2, 0.5), (3.5, 1, 1.5),
    ]
    ev = []
    for beat, pi, dur in motif:
        t = int(beat * TPB)
        ev.append(MusicEvent(pitch=scale[pi], volume=88, start_tick=t,
                             end_tick=t + int(dur * TPB)))
    return unit(ev, SECTION)


def main():
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB,
                                  beats_per_bar=BEATS)
    composer.create_matrix(num_voices=5, num_sections=SECTIONS)
    composer.add_voice("KickSnare", program=0, channel=9)
    composer.add_voice("Hat", program=0, channel=9)
    composer.add_voice("808", program=MidiInstrument.BASS, channel=2)
    composer.add_voice("Pad", program=MidiInstrument.STRING_ENSEMBLE, channel=3)
    composer.add_voice("Lead", program=80, channel=0)

    for s in range(SECTIONS):
        name = f"S{s+1}"
        composer.add_section(name, bars=BARS_PER_SECTION)
        composer.fill_voice_section("KickSnare", name, build_kick())
        composer.fill_voice_section("Hat", name, build_hat())
        composer.fill_voice_section("808", name, build_808())
        composer.fill_voice_section("Pad", name, build_pad())
        composer.fill_voice_section("Lead", name, build_lead())

    ok, msg = composer.validate()
    if not ok:
        raise SystemExit(f"VALIDATION FAILED: {msg}")

    midi_path = MIDI_DIR / "trap-half-time-reworked.mid"
    composer.to_midi(str(midi_path))
    write_provenance(str(midi_path), AI_ASSISTED, "trap-half-time-reworked",
                     parameters={"bpm": BPM, "808": "C-Eb roots (reworked)",
                                 "scale": "Cm(maj7) diatonic (reworked)",
                                 "rework": "808 E/B->C/Eb roots; lead F->chord tone"})
    print(f"OK {midi_path} validate={msg}")
    print(f"REWORKED_MIDI={midi_path}")


if __name__ == "__main__":
    main()
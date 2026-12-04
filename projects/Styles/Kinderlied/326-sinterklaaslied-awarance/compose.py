# -*- coding: utf-8 -*-
"""326-sinterklaaslied-awarance — a personalised Sinterklaas liedje (engine).

A sung Sinterklaas surprise for the "paarden-guru" at Awarance (vet /
osteopath / bekapper / instructrice). Cheerful C-major march, 112 BPM, 4/4,
I–IV–V (the engine's 'sinterklaas' progression flavour).

The lead (recorder, GM 74) carries a hand-authored syllable-aligned melody —
one note per syllable of the Dutch text (134 notes). The vocal is sung over the
PERFECT (grid-locked) melody by the MBROLA diphone pipeline (see sing.py), so
the recorder doubles the voice — idiomatic for a sing-along.

Accompaniment (method-driven, per-bar HarmonyPlan):
  Lead  = recorder (GM 74)   — the sung melody
  Pad   = celesta (GM 8)     — sustained triad per bar
  Bass  = tuba   (GM 58)     — oom-pah root/fifth
  Arp   = glockenspiel (GM 9) — bell-glitter 8th arpeggio
  Drums = light march (ch9)  — kick 1&3, snare 2&4, soft 8th hats
"""

from __future__ import annotations

import json
import os

from structures import MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.cell_engine import _unit_from_events
from workflows.humanize import export_dual
from workflows.harmony_method import harmonizer_plan

# ----------------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------------
BPM = 112
TPB = 480
BPB = 4
BAR = TPB * BPB            # 1920 ticks
SEED = 326

STYLE = "sinterklaas"
KEY = "C"
FORM = "through-composed (8 lines, single sung verse)"
HARMONIZER = "functional"   # template source (I–IV–V in C)

PROG = {"Lead": 74, "Pad": 8, "Bass": 58, "Arp": 9, "Drums": 0}
CHAN = {"Lead": 0, "Pad": 1, "Bass": 2, "Arp": 3, "Drums": 9}

# ----------------------------------------------------------------------------
# Melody — one MIDI pitch per syllable, 8 lines. Line-end note is held.
# C-major singable register (B4=71 .. A5=81). Conjunct + dotted 'arrival' lilt.
# ----------------------------------------------------------------------------
MELODY_PITCHES = [
    # L1 "In Spanbroek sta jij dagelijks voor paard en ruiter klaar" (14)
    [72, 74, 76, 77, 79, 76, 77, 79, 81, 79, 77, 76, 74, 72],
    # L2 "Als dierenarts osteopaat bekapper en instructrice, heel bijzonder echt waar" (22)
    [71, 72, 74, 76, 77, 79, 81, 79, 77, 76, 74, 72, 74, 76, 77, 79, 79, 77, 76, 74, 77, 79],
    # L3 "Bij Awarance weet jij precies hoe ieder paard beweegt" (15)
    [79, 76, 77, 79, 81, 79, 77, 76, 77, 74, 76, 77, 79, 77, 74],
    # L4 "En houd je warme voeten met merinosokken als de kou zich weer eens veegt" (20)
    [74, 76, 77, 79, 79, 81, 79, 77, 76, 77, 79, 77, 76, 74, 76, 77, 79, 77, 76, 72],
    # L5 "Ook naast de bak verveel jij je geen enkel ogenblik" (14)
    [72, 74, 76, 77, 79, 77, 76, 74, 76, 77, 79, 76, 74, 72],
    # L6 "Met een spelletje So Clover of een snijplank voor een lekker stuk" (17)
    [74, 76, 77, 79, 79, 81, 79, 77, 76, 77, 79, 77, 76, 74, 76, 77, 79],
    # L7 "De Pieten gingen voor deze paarden-guru graag op pad" (15)
    [79, 77, 76, 77, 79, 81, 79, 77, 76, 77, 79, 81, 79, 77, 76],
    # L8 "Pak het pakje maar snel uit, Sint wenst je veel plezier met wat je had" (17)
    [77, 79, 79, 81, 79, 77, 76, 74, 76, 77, 79, 77, 76, 74, 76, 74, 72],
]
LINE_END_DUR = [4, 4, 4, 4, 4, 4, 4, 8]   # 16th-duration of each line's last note


def total_ticks():
    t = 0
    for li, pitches in enumerate(MELODY_PITCHES):
        for j, _p in enumerate(pitches):
            d16 = LINE_END_DUR[li] if j == len(pitches) - 1 else 2
            t += d16 * 120
        t += 240            # phrase breath after each line
    return t


def melody_events():
    """One MusicEvent per syllable; phrase breath (240t) after each line."""
    evs = []
    cursor = 0
    for li, pitches in enumerate(MELODY_PITCHES):
        for j, midi in enumerate(pitches):
            d16 = LINE_END_DUR[li] if j == len(pitches) - 1 else 2
            dur = d16 * 120
            evs.append(MusicEvent(midi, 96, cursor, cursor + dur - 8))
            cursor += dur
        cursor += 240
    return evs


# ----------------------------------------------------------------------------
# Accompaniment builders (plan-aware, from the 318 pattern)
# ----------------------------------------------------------------------------
def pad_events(plan):
    evs = []
    for b in range(plan.n_bars):
        tones = plan.chord_at(b).chord_tones()[:3]
        base = b * BAR
        for t in tones:
            evs.append(MusicEvent(t + 12, 62, base, base + BAR))
    return evs


def bass_events(plan):
    evs = []
    for b in range(plan.n_bars):
        r = plan.chord_at(b).root_midi
        base = b * BAR
        evs.append(MusicEvent(r, 92, base, base + 420))
        evs.append(MusicEvent(r + 7, 84, base + 480, base + 840))
        evs.append(MusicEvent(r, 92, base + 960, base + 1380))
        evs.append(MusicEvent(r + 7, 84, base + 1440, base + 1800))
    return evs


def arp_events(plan):
    evs = []
    for b in range(plan.n_bars):
        tones = plan.chord_at(b).chord_tones()[:3]
        r = plan.chord_at(b).root_midi
        arp = tuple(t + 12 for t in tones) + (r + 24,)
        base = b * BAR
        for e in range(8):
            evs.append(MusicEvent(arp[e % 4], 66, base + e * 240,
                                  base + e * 240 + 230))
    return evs


def drums_events(bars):
    evs = []
    for b in range(bars):
        base = b * BAR
        for beat in (0, 2):
            evs.append(MusicEvent(36, 90, base + beat * 480,
                                  base + beat * 480 + 100))
        for beat in (1, 3):
            evs.append(MusicEvent(38, 82, base + beat * 480,
                                  base + beat * 480 + 90))
        for e in range(8):
            evs.append(MusicEvent(42, 46, base + e * 240,
                                  base + e * 240 + 70))
    return evs


# ----------------------------------------------------------------------------
# Compose + export
# ----------------------------------------------------------------------------
def main():
    out_dir = os.path.dirname(os.path.abspath(__file__))
    midi_dir = os.path.join(out_dir, "MIDI")
    os.makedirs(midi_dir, exist_ok=True)
    base = os.path.join(midi_dir, "326-sinterklaaslied-awarance")

    n_notes = sum(len(p) for p in MELODY_PITCHES)
    bars = (total_ticks() + BAR - 1) // BAR
    print(f"melody notes: {n_notes}, total bars: {bars}")

    full_plan = harmonizer_plan(HARMONIZER, KEY, ["Song"], [bars],
                                style=STYLE, seed=SEED)

    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    composer.create_matrix(num_voices=5, num_sections=1)
    for vname in ("Lead", "Pad", "Bass", "Arp", "Drums"):
        composer.add_voice(vname, program=PROG[vname], channel=CHAN[vname])
    composer.add_section("Song", bars=bars)

    section_len = bars * BAR
    cells = {
        "Lead": melody_events(),
        "Pad": pad_events(full_plan),
        "Bass": bass_events(full_plan),
        "Arp": arp_events(full_plan),
        "Drums": drums_events(bars),
    }
    for vname, evs in cells.items():
        composer.fill_voice_section(vname, "Song",
                                    _unit_from_events(evs, section_len))

    instruments = {"Drums": (2.0, 4.0, 0.0, 0.01)}  # drums anchor; melodic = style
    hz = export_dual(composer, base + "-perfect.mid", base + "-humanized.mid",
                     style=STYLE, seed=SEED, bpm=BPM, instruments=instruments)

    prov = {
        "project": "326-sinterklaaslied-awarance",
        "style": STYLE, "key": KEY, "bpm": BPM, "time_sig": "4/4",
        "form": FORM, "seed": SEED,
        "harmonizer": HARMONIZER, "harmony_source": "template (without phase-1)",
        "progression": [c.degree for c in full_plan.chords],
        "melody": {
            "notes": n_notes, "bars": bars,
            "register": "B4..A5", "range_semitones": 10,
            "cadence": "V-I on the final line (authentic); half cadence at line 2",
            "style_note": "conjunct, singable children's march, syllable-aligned",
        },
        "voices": [{"name": v, "program": PROG[v], "channel": CHAN[v]}
                   for v in ("Lead", "Pad", "Bass", "Arp", "Drums")],
        "humanize": hz,
    }
    with open(os.path.join(midi_dir, "326-sinterklaaslied-awarance.provenance.json"),
              "w") as f:
        json.dump(prov, f, indent=2, ensure_ascii=False)

    print("wrote", base + "-perfect.mid")
    print("wrote", base + "-humanized.mid")
    print("harmonizer:", HARMONIZER,
          "| progression:", [c.degree for c in full_plan.chords])


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""326-sinterklaaslied-awarance — SUNG version.

Adds an MBROLA diphone vocal (Dutch, nl2) singing the personalised
Sinterklaas-lijst text to the hand-authored melody, mixed over the FluidSynth
accompaniment, mastered to -16 LUFS.

Vocal is sung to the PERFECT (grid-locked) melody so voice + accompaniment are
sample-tight; the recorder (Lead) doubles the voice — idiomatic for a
sing-along (a Sinterklaas surprise is usually recited/sung aloud).

Lyrics are syllable-aligned 1:1 with the melody (134 notes = 134 tokens).
"""

import json
import os
import sys

sys.path.insert(0, "/opt/data/svs")
from sing_song import sing, extract_melody  # noqa: E402

BASE = os.path.dirname(os.path.abspath(__file__))
MIDI = os.path.join(BASE, "MIDI", "326-sinterklaaslied-awarance-perfect.mid")
AUDIO = os.path.join(BASE, "Audio")
ANALYSIS = os.path.join(BASE, "Analysis")
os.makedirs(AUDIO, exist_ok=True)
os.makedirs(ANALYSIS, exist_ok=True)
OUT = os.path.join(AUDIO, "326-sinterklaaslied-awarance-sung")

# --- Lyrics, one syllable per token (matches the 134-note melody 1:1) ------
LYRIC_LINES = [
    "in span broek sta jij da ge lijks voor paard en rui ter klaar",
    "als die ren arts os te o paat be kap per en in struc tri ce "
    "heel bij zon der echt waar",
    "bij a wa ran ce weet jij pre cies hoe ie der paard be weegt",
    "en houd je war me voe ten met me ri no sok ken als de kou zich "
    "weer eens veegt",
    "ook naast de bak ver veel jij je geen en kel o gen blik",
    "met een spel le tje so clo ver of een snij plank voor een lek ker stuk",
    "de pie ten gin gen voor de ze paar den gu ru graag op pad",
    "pak het pak je maar snel uit sint wenst je veel ple zier met wat je had",
]
LYRICS = " ".join(LYRIC_LINES)


def main():
    notes = extract_melody(MIDI)
    tokens = LYRICS.split()
    print(f"melody notes: {len(notes)}  |  lyric tokens: {len(tokens)}")
    if len(tokens) != len(notes):
        raise SystemExit(
            f"MISALIGNMENT: {len(tokens)} lyric tokens vs {len(notes)} melody "
            f"notes — fix the syllable split before singing.")

    stats = sing(MIDI, LYRICS, OUT, voice="nl2")
    report = {
        "project": "326-sinterklaaslied-awarance",
        "variant": "sung",
        "source_midi": os.path.basename(MIDI),
        "voice": "nl2 (MBROLA diphone, Dutch)",
        "lyrics": LYRICS,
        "note_count": len(notes),
        "token_count": len(tokens),
        "phoneme_count": stats["phonemes"],
        "mix": {k: v for k, v in stats.items()
                if k not in ("notes", "syllables", "phonemes")},
    }
    with open(os.path.join(ANALYSIS, "sung_report.json"), "w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(json.dumps(stats, indent=2))
    print("wrote", OUT + ".wav", "and", OUT + ".ogg")


if __name__ == "__main__":
    main()

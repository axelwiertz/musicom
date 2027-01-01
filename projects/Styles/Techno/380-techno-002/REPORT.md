# REPORT — 380-techno-002

- **Project:** 380-techno-002 (380)
- **Style:** Techno  |  **Method:** 002 (Layer: concrete)
- **Generative signature:** Markov degree walk @ 8th
- **Form:** intro-break-drop-outro -> sections ['Intro', 'Break', 'Drop', 'Outro'] [4, 8, 8, 4], 24 bars
- **Harmoniser:** functional  |  **Key:** C (mode major)  |  **BPM:** 120
- **Seed:** 826724539  |  scale pcs: [0, 2, 4, 5, 7, 9, 11]

## Reasonable default (autonomous decision)
- Key pinned to **C major** (or **Am** for minor styles): the generic `compose()` path fixes `pattern="major"` (C-major pcs) for its weak-note scale snap, so a non-C key would snap passing tones off-key. C-major / A-natural-minor share the C-major pc set, keeping every note in-key.

## Voices (GM)
- ch0 prog 54 Synth Voice (lead)  ·  ch1 prog 88 Pad 1 (pad)
- ch2 prog 38 Synth Bass 1 (bass) · ch3 prog 7 Harpsichord (arp)
- ch9 Drum Kit (4-on-floor + 16th hats)

## Verification (REAL read-back numbers)

| Gate | perfect | humanized |
|---|---|---|
| zero-drift distinct track lengths | 1 | 1 |
| grid off-grid / total | 0 / 324 | 268 / 324 |

Tiered harmony (perfect MIDI, every pitched voice):

| Voice | in-scale (untagged/nonres/strong) | in-chord strong viol |
|---|---|---|
| track_ch0 | 0/0/0 | 0 |
| track_ch1 | 0/0/0 | 0 |
| track_ch2 | 0/0/0 | 0 |
| track_ch3 | 0/0/0 | 0 |
| track_ch9 (drums) | — (rhythm) | — |

Rhythm ramp (lead onsets/bar per section):
- Intro: 3.5
- Break: 3.5
- Drop: 3.75
- Outro: 3.0

## Renders (mastered to -10.0 LUFS)
- phase1: LUFS=-10.2 dBTP=-1.0 dur=50.0s wav=8820524B ogg=387331B
- perfect: LUFS=-11.56 dBTP=-1.0 dur=55.24s wav=9744172B ogg=342510B
- humanized: LUFS=-11.68 dBTP=-1.0 dur=55.24s wav=9744172B ogg=343200B

## Files
- MIDI/: -phase1.mid / -perfect.mid / -humanized.mid (+ provenance)
- Audio/: -phase1 / -perfect / -humanized .ogg (+ master_stats.json)
- Analysis/: audit.json / summary.json / grid_visualization.txt
- README.md / index.html / REPORT.md

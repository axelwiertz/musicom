# REPORT — 384-indianclassical-p0

Autonomous nightly composition via generic engine `compose_nightly()` (P0/P1/P2), 2027-01-02.

- **Project:** 384-indianclassical-p0 (384)
- **Style:** IndianClassical  |  **Method:** P0 (family-diverse per section)
- **Form:** intro-verse-chorus-bridge-outro -> sections ['Intro', 'Verse', 'Chorus', 'Bridge', 'Outro'] [4, 8, 8, 4, 4], 28 bars
- **Harmoniser:** `abstract` (P1 abstract layer)  |  **Key:** B  |  **BPM:** 120
- **Seed:** 1317727206  |  humanize seed: 1317727206

## Per-section methods (P0) + abstract method (P1)

| Section | Method | Family | Signature |
|---|---|---|---|
| Intro | `037` | `037` | FHN neural-spike ISI contour @ 16th |
| Verse | `002` | `tonal-walk` | Markov degree walk @ 8th |
| Chorus | `043` | `043` | strange-attractor (Lorenz) orbit @ 16th |
| Bridge | `018` | `018` | Schillinger resultant rhythm + chord-cycle pitch |
| Outro | `012` | `012` | Euclidean onset grid + chord-cycle pitch |
| **abstract layer** | `ABS-001` | `ABS-001` | ABS-001 |

## Autonomous decisions
- **method=None** (default): the engine picks a family-diverse method per section
  (`pick_section_methods`), so each section carries a distinct generative family.
- **Form restricted to <=5 unique-name sections**: `compose()` hardcodes
  `num_sections=5` (6-section forms IndexError) and `fill_voice_section` resolves
  by name (first-match), so repeated-name forms collide/truncate.
- **Key `B`** (random, mode-appropriate): accepted — 0/0/0 gate green.

## Voices (GM)
- `Lead` — sitar
- `Pad` — string_ensemble
- `Bass` — fretless_bass
- `Arp` — sitar
- `Drums` — Drum Kit

## Verification (REAL read-back numbers)

| Gate | perfect | humanized |
|---|---|---|
| zero-drift distinct track lengths | 1 | 1 |
| grid off-grid / total (ch9 excluded) | 0 / 396 | 364 / 396 |

Tiered harmony (perfect MIDI, every pitched voice):

| Voice | untagged/nonres/strong |
|---|---|
| track_ch0 (Lead) | 0/0/0 |
| track_ch1 (Pad) | 0/0/0 |
| track_ch2 (Bass) | 0/0/0 |
| track_ch3 (Arp) | 0/0/0 |
| track_ch9 (drums) | — (rhythm) |

Rhythm ramp (lead onsets/bar per section):
- Intro: 3.75
- Verse: 2.5
- Chorus: 7.62
- Bridge: 1.0
- Outro: 0.75

## Renders (mastered to -18.0 LUFS, -1 dBTP ceiling)
- perfect: LUFS=-18.0 dBTP=-2.68 dur=60.83s sil=0.0794 wav=10730284B ogg=431749B
- humanized: LUFS=-18.0 dBTP=-2.02 dur=60.83s sil=0.0794 wav=10730028B ogg=440808B
- phase1: LUFS=-18.0 dBTP=-7.75 dur=58.0s sil=0.1495 wav=10231596B ogg=512027B

## Files
- MIDI/: -phase1.mid / -perfect.mid / -humanized.mid (+ provenance)
- Audio/: -phase1 / -perfect / -humanized .ogg (+ master_stats.json)
- Analysis/: audit.json / summary.json / grid_visualization.txt
- README.md / index.html / REPORT.md

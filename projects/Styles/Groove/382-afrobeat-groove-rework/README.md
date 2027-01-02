# 382-afrobeat-groove-rework

Autonomous nightly **rework + extension** of `020-afrobeat-groove` (a hand-rolled
2-bar music21 Afrobeat groove loop). Produced through the generic engine entry
point `compose_nightly()` — no bespoke fill loop.

## Identity preserved

| Axis | Source (020) | This (382) |
|---|---|---|
| Genre | Afrobeat / funk groove | Afrobeat → **funk** engine flavour (`afrobeat` aliases to `funk` instrumentation/rhythm/humanize/LUFS) |
| Key | C minor (Cm–F–Bb–Eb vamp) | **C minor** (`"Cm"`, natural-minor resolve) |
| Tempo | 110 BPM | **110 BPM** |
| Form | 2-bar loop | **intro–break–drop–outro**, 4+8+8+4 = **24 bars** |

## Method + realisation

- **Composition method** `002` Markov Probabilistic Transitions (concrete
  `CellMethod` adapter). Pitch walks attracted to per-bar chord tones; density
  follows the bar-scoped **intensity arc** (form-derived) → real rise/fall.
- **Harmoniser** `functional` (seeded tonal-gravity walk, seed 382) → per-bar
  chord plan in C minor.
- **Variation** `style-per-bar` + `intensity="form"` + `swing="form"`.
- **Dual export** grid-locked `-perfect.mid` + humanized `-humanized.mid`,
  plus the phase-1 raw single-voice draft `-phase1.mid`.

## Voices (funk palette)

| Voice | Instrument | GM | Role |
|---|---|---|---|
| Lead | Clavi (Clavinet) | 7 | Markov melody, chord-tone snapped |
| Pad | Rhodes (Electric Piano) | 4 | harmonised pad (functional voice) |
| Bass | Slap Bass | 36 | Markov bass, chord-tone snapped |
| Arp | Clean Electric Guitar | 27 | Markov counterline |
| Drums | Drum Kit | ch9 | funk groove (16th hats, snare 2&4, kick 1&3-and) |

## Verification

- zero-drift: all 5 voice tracks equal length (perfect + humanized). PASS.
- grid: perfect **0** off-grid / humanized **190** off-grid (jitter ran). PASS.
- tiered pitch discipline: **0 / 0 / 0** (untagged out-of-scale / tagged
  non-resolving / strong violations). PASS.
- intensity arc: section-avg onsets/bar rise into the middle and release in the
  outro (see `REPORT.md` §4).

## Artifacts

```
MIDI/afrobeat-002-phase1.mid      + provenance (raw Euclidean-free Markov draft)
MIDI/afrobeat-002-perfect.mid     + provenance (grid-locked)
MIDI/afrobeat-002-humanized.mid   + provenance (funk humanize profile)
Audio/afrobeat-002-*.wav / .ogg   (FluidR3_GM → master() → -13 LUFS)
Analysis/summary.json  audit.json  grid_visualization.txt  render_stats.json
README.md  REPORT.md  index.html
```

Render via `discover_soundfont()` → FluidR3_GM.sf2 (never hardcoded TimGM6mb).

# 375 - PCFG Clarinet Variations

Rework of `046-pcfg-clarinet` (Method 034 PCFG Recursion). Bb Major, 100 BPM,
24 bars (6 sections), 5 voices, seeded tonal-gravity harmony, dual
perfect/humanized render.

## Voices
| Voice | Instrument | Program | Channel |
|---|---|---|---|
| Lead | Clarinet | 71 | 0 |
| Pad | Warm Pad | 89 | 1 |
| Bass | Acoustic Bass | 32 | 2 |
| Arp | Flute | 73 | 3 |
| Drums | Drum Kit | 0 | 9 |

## Methods
- **034** Probabilistic Context-Free Grammar (PCFG) Recursion — hierarchical
  phrase grammar (BAR → motif → 8th note), probabilistic branching.
- **SP-001** FluidSynth render + LUFS master.

## Run
```bash
/opt/data/micromamba/envs/musicom/bin/python compose.py
/opt/data/micromamba/envs/musicom/bin/python render_master.py
```

## Files
- `MIDI/` — phase1 (raw), perfect (grid-locked), humanized (jittered) `.mid`
- `Audio/` — mastered `.wav` + `.ogg` per variant
- `Analysis/` — grid visualization, verification JSON
- `index.html` — VoltAgent dashboard

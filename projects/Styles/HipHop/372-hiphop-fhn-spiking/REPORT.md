# REPORT -- 372-hiphop-fhn-spiking

- **Project:** 372-hiphop-fhn-spiking (372)
- **Style:** hiphop (boom-bap / trap-leaning groove) | **Method:** 037 -- FitzHugh-Nagumo Neural Spiking (FHN) (Layer: **concrete**, Paradigm: Nature-Led)
- **Generative signature:** Noisy FitzHugh-Nagumo neuron -> bursty spike train -> inter-spike interval rank-normalized into a [0,1] pitch contour (shorter ISI = higher pitch); phase 2 snaps to A minor + 16th grid + per-bar chord tones, then octave-displacement variation (nature paradigm). Sawtooth lead over a warm pad harmony block, synth sub-bass, offbeat Rhodes keys, boom-bap drum kit (kick 1&3, snare 2&4, 8th/16th hats).
- **Form:** 4 sections = 24 bars (Intr:4, Break:8, Drop:8, Outro:4) [pick_form('hiphop') = intro-break-drop-outro]
- **Harmoniser:** `abstract`, compose_order=harmony-first
- **Key:** A minor (aeolian) (pcs [9, 11, 0, 2, 4, 5, 7]) | **BPM:** 92 | 4/4
- **Seed:** 20261228 | **Hz seed:** 372

## Method 037 -- FitzHugh-Nagumo Neural Spiking
- Noisy FitzHugh-Nagumo neuron (dv/dt = v - v^3/3 - w + I, dw/dt = (v + a - bw)/tau, a=0.7 b=0.8 tau=12.5 I=0.4) -> bursty, self-exciting spike train. Inter-spike interval rank-normalized into a [0,1] pitch contour (shorter ISI = higher pitch) -- NOT the threshold voltage (the documented monophonic-bug fix).
- Phase 1 raw = unquantized 8th-grid residues; phase 2 snaps to A minor + 16th grid + chord tones of per-bar harmonic regions.
- Per-section register arc {'Intro': (57, 76), 'Break': (60, 81), 'Drop': (64, 84), 'Outro': (57, 76)} and density gate {'intro': 0.45, 'verse': 0.62, 'drop': 0.8, 'outro': 0.4}.

## Why this differs from last night
- Last night (371) was method 002 Markov over a Cuban son guajira montuno. This is method 037 FitzHugh-Nagumo: a nature-led neural-spike contour (bursty/aperiodic) instead of a tonic-biased degree walk, driving a hiphop sawtooth lead over a boom-bap groove -- different paradigm (Nature-Led vs Rules-Based), different style (hiphop vs cuban), different audible output (self-exciting burst melody vs clave montuno).
- Form is intro-break-drop-outro (24 bars), not the 10-section Cuban extension from last night.

## Voices (instrument registry)
- **Lead** -- Lead 2 (sawtooth) (program 81)
- **Pad** -- Pad 2 (warm) (program 89)
- **Bass** -- Synth Bass 1 (program 38)
- **Keys** -- Electric Piano 1 (program 4)
- **Drums** -- Drum Kit (channel 9, GM percussion)

## Chord progression (`abstract` harmoniser) -- per-bar
- NOTE: `abstract` harmoniser = subset-network walk (rules.subset_network), so chords
  carry pattern IDs, not roman-numeral degree labels (degree column left blank).
  The walk resolved entirely to A-minor diatonic triads: [0,4,7]=C (III),
  [0,5,9]=F (VI), [0,4,9]=A (i), [2,5,9]=D (iv) -- i/III/VI/iv cycling.
- bar  0:     root= 48 [0, 4, 7] (tones [48, 52, 55])
- bar  1:     root= 48 [0, 5, 9] (tones [48, 53, 57])
- bar  2:     root= 48 [0, 4, 9] (tones [48, 52, 57])
- bar  3:     root= 50 [2, 5, 9] (tones [50, 53, 57])
- bar  4:     root= 48 [0, 5, 9] (tones [48, 53, 57])
- bar  5:     root= 48 [0, 4, 7] (tones [48, 52, 55])
- bar  6:     root= 50 [2, 5, 9] (tones [50, 53, 57])
- bar  7:     root= 48 [0, 4, 9] (tones [48, 52, 57])
- bar  8:     root= 50 [2, 5, 9] (tones [50, 53, 57])
- bar  9:     root= 48 [0, 4, 9] (tones [48, 52, 57])
- bar 10:     root= 48 [0, 5, 9] (tones [48, 53, 57])
- bar 11:     root= 48 [0, 4, 7] (tones [48, 52, 55])
- bar 12:     root= 48 [0, 4, 9] (tones [48, 52, 57])
- bar 13:     root= 48 [0, 4, 7] (tones [48, 52, 55])
- bar 14:     root= 50 [2, 5, 9] (tones [50, 53, 57])
- bar 15:     root= 48 [0, 5, 9] (tones [48, 53, 57])
- bar 16:     root= 48 [0, 4, 7] (tones [48, 52, 55])
- bar 17:     root= 48 [0, 5, 9] (tones [48, 53, 57])
- bar 18:     root= 48 [0, 4, 7] (tones [48, 52, 55])
- bar 19:     root= 48 [0, 4, 9] (tones [48, 52, 57])
- bar 20:     root= 50 [2, 5, 9] (tones [50, 53, 57])
- bar 21:     root= 48 [0, 4, 7] (tones [48, 52, 55])
- bar 22:     root= 48 [0, 5, 9] (tones [48, 53, 57])
- bar 23:     root= 50 [2, 5, 9] (tones [50, 53, 57])

## Verification
- **Grid (perfect):** off-16th = 0/854 (must be 0)
- **Grid (humanized):** off-16th = 731/854 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Pad [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Keys [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**  seed=372

## Renders (mastered)
- 372-hiphop-fhn-spiking-phase1: LUFS=-9.83 dBTP=-1.00 silence=33.3% dur=65.6s (target -9.0 LUFS)
- 372-hiphop-fhn-spiking-perfect: LUFS=-9.89 dBTP=-1.00 silence=6.8% dur=67.6s (target -9.0 LUFS)
- 372-hiphop-fhn-spiking-humanized: LUFS=-9.87 dBTP=-1.00 silence=4.5% dur=65.0s (target -9.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`

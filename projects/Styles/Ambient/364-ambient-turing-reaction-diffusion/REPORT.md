# REPORT -- 364-ambient-turing-reaction-diffusion

- **Project:** 364-ambient-turing-reaction-diffusion (364)
- **Style:** ambient (ambient / generative field)
- **Method:** 030 -- Reaction-Diffusion Turing Patterns (Layer: **concrete**, Paradigm: Nature-Led)
- **Generative signature:** Reaction-Diffusion Turing Patterns (Gray-Scott): a 1-D activator/inhibitor field (U feeds, V catalyzes U*V^2) self-organizes into traveling Turing spots, stripes and solitons. One 8th-note slot = one simulation window; each V hotspot emits a note whose CELL POSITION sets pitch height and whose concentration sets velocity. Per-section (feed, kill) parameters trace a narrative arc: emergence -> replication -> stripe transition -> soliton peak -> dissolve. D-natural-minor celesta shimmer @ 8th over a bowed-pad wash and a field-modulated fretless bass.
- **Form:** cinematic-build -- 5 sections = 32 bars (Intro:4, Build:8, Rise:8, Peak:8, Resolve:4)
- **Harmoniser:** `abstract`, compose_order=harmony-first (source: template)
- **Key:** D natural minor ([2, 4, 5, 7, 9, 10, 0]) | **BPM:** 72
- **Seed:** 20261224 | **Hz seed:** 20261224

## Method 030 -- Reaction-Diffusion Turing Patterns
- A 1-D Gray-Scott reaction-diffusion field (activator U, inhibitor V) self-organizes into traveling Turing spots / stripes / solitons. Each 8th-note slot advances the field; the field's V hotspots emit notes whose CELL POSITION sets pitch height and whose V concentration sets velocity -- so register, density and bass velocity all evolve FROM the biochemical field, not from an external envelope.
- Per-section regime [[0.04, 0.062], [0.032, 0.06], [0.028, 0.058], [0.028, 0.055], [0.026, 0.05]] traces emergence -> replication -> stripe transition -> soliton peak -> dissolve.
- Field activity [0.038, 0.037, 0.038, 0.171, 0.241], hotspots/slot [1, 2, 2, 3, 1], density arc [0.45, 0.6, 0.75, 1.0, 0.35].
- Off-grid + aperiodic in phase 1 (jittered onsets); snapped to D natural minor + the 8th grid + strength-tiered chord tones by the realize spine in phase 2.

## Voices (instrument registry)
- **Lead** -- Celesta (program 8)
- **Pad** -- Pad 5 (bowed) (program 92)
- **Bass** -- Fretless Bass (program 35)

## Chord progression (`abstract` harmoniser) -- per-bar
- bar  0:    C root= 48 [0, 4, 7]  (tones [48, 52, 55])
- bar  1:    C root= 48 [0, 4, 9]  (tones [48, 52, 57])
- bar  2: Csus4 root= 48 [0, 5, 9]  (tones [48, 53, 57])
- bar  3:    C root= 48 [0, 4, 9]  (tones [48, 52, 57])
- bar  4:   Dm root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar  5: Csus4 root= 48 [0, 5, 9]  (tones [48, 53, 57])
- bar  6:    C root= 48 [0, 4, 9]  (tones [48, 52, 57])
- bar  7:    C root= 48 [0, 4, 7]  (tones [48, 52, 55])
- bar  8: Csus4 root= 48 [0, 5, 9]  (tones [48, 53, 57])
- bar  9:   Dm root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 10: Csus4 root= 48 [0, 5, 9]  (tones [48, 53, 57])
- bar 11:   Dm root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 12:    C root= 48 [0, 4, 7]  (tones [48, 52, 55])
- bar 13:    C root= 48 [0, 4, 9]  (tones [48, 52, 57])
- bar 14:   Dm root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 15:    C root= 48 [0, 4, 7]  (tones [48, 52, 55])
- bar 16:    C root= 48 [0, 4, 9]  (tones [48, 52, 57])
- bar 17:    C root= 48 [0, 4, 7]  (tones [48, 52, 55])
- bar 18:    C root= 48 [0, 4, 9]  (tones [48, 52, 57])
- bar 19:   Dm root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 20: Csus4 root= 48 [0, 5, 9]  (tones [48, 53, 57])
- bar 21:    C root= 48 [0, 4, 9]  (tones [48, 52, 57])
- bar 22: Csus4 root= 48 [0, 5, 9]  (tones [48, 53, 57])
- bar 23:   Dm root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 24:    C root= 48 [0, 4, 7]  (tones [48, 52, 55])
- bar 25:   Dm root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 26: Csus4 root= 48 [0, 5, 9]  (tones [48, 53, 57])
- bar 27:   Dm root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 28:    C root= 48 [0, 4, 7]  (tones [48, 52, 55])
- bar 29:   Dm root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 30:    C root= 48 [0, 4, 7]  (tones [48, 52, 55])
- bar 31: Csus4 root= 48 [0, 5, 9]  (tones [48, 53, 57])

## Verification
- **Grid (perfect):** off-16th = 0/308 (must be 0)
- **Grid (humanized):** off-16th = 265/308 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Pad [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=20261224
  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):
    - Lead: 6.0ms / 5.0 / layback 0.0ms -- mean 2.446 max 7 ticks, vel-delta 3.871
    - Pad: 6.0ms / 4.0 / layback 0.0ms -- mean 2.135 max 8 ticks, vel-delta 3.021
    - Bass: 5.0ms / 4.0 / layback 8.0ms -- mean 5.188 max 11 ticks, vel-delta 3.0

## Renders (mastered)
- 364-ambient-turing-reaction-diffusion-phase1: LUFS=-18.00 dBTP=-1.29 silence=11.8% dur=110.6s (target -18.0 LUFS)
- 364-ambient-turing-reaction-diffusion-perfect: LUFS=-18.00 dBTP=-2.38 silence=8.6% dur=117.3s (target -18.0 LUFS)
- 364-ambient-turing-reaction-diffusion-humanized: LUFS=-18.00 dBTP=-1.67 silence=8.7% dur=117.3s (target -18.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`

# REPORT -- 374-lorenz-cinematic

- **Style:** cinematic (cinematic / film-score tension arc)
- **Method:** 043 -- Strange Attractor Trajectory Mapping (SATM) (Layer **concrete**, Paradigm Nature-Led (chaotic dynamical system))
- **Generative signature:** Lorenz strange attractor (sigma=10, rho=28, beta=8/3): a bounded aperiodic two-winged orbit integrated one 16th-slot at a time; z height -> pitch_index, orbit speed |dx|+|dy| -> velocity. Wing switches create macro-sectional register contrast. Phase 2 snaps the D-minor scale+chord on a 16th grid and applies style variation (octave lift). Violin lead over a tremolo-strings pad, double bass, celesta shimmer, sparse cinematic kit.
- **Form:** cinematic-build -- 5 sections = 32 bars (Intro:4, Build:8, Rise:8, Peak:8, Resolve:4)
- **Form note:** `pick_form` drew an occasional loop on the first roll; loops were deferred (`loop_prob=0.0`) because a cinematic Lorenz arc wants a sectioned tension form, and `cinematic` style-hints `cinematic-build`.
- **Harmoniser:** `chordarp` (via select_harmonizer), compose_order=harmony-first
- **Key:** D minor (aeolian) (pcs [0, 2, 4, 5, 7, 9, 10]) | **BPM:** 78 | 4/4
- **Seed:** 20261230 | **Hz seed:** 374

## Method 043 -- Strange Attractor Trajectory Mapping
- Lorenz attractor (sigma=10, rho=28, beta=8/3, dt=0.01) integrated over the whole piece with 6 Euler sub-steps per 16th slot (decimated after a 120-step transient warmup), so each 16th-slot = one orbit sample. z-height -> pitch_index, orbit speed (|dx|+|dy|) -> velocity; wing switches (sign of x) drive macro register + density contrast, so the two-winged attractor becomes the piece's tension arc.
- Phase 2 snaps strong beats to D-minor chord tones and weak beats to the D-minor scale on a 16th grid; style variation resolves per section (octave lift / octave displace; pitch-class-preserving).
- Register arc {'Intro': (55, 72), 'Build': (58, 77), 'Rise': (62, 82), 'Peak': (62, 81), 'Resolve': (55, 72)}; density gate {'Intro': 0.36, 'Build': 0.537, 'Rise': 0.714, 'Peak': 0.689, 'Resolve': 0.36}.

## D minor (aeolian) harmony -- per bar
- bar  0:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]
- bar  1:  VI maj root= 58 tones [58, 62, 65] pcs [2, 5, 10]
- bar  2: III maj root= 53 tones [53, 57, 60] pcs [0, 5, 9]
- bar  3: VII maj root= 60 tones [60, 64, 67] pcs [0, 4, 7]
- bar  4:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]
- bar  5:  VI maj root= 58 tones [58, 62, 65] pcs [2, 5, 10]
- bar  6: III maj root= 53 tones [53, 57, 60] pcs [0, 5, 9]
- bar  7: VII maj root= 60 tones [60, 64, 67] pcs [0, 4, 7]
- bar  8:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]
- bar  9:  VI maj root= 58 tones [58, 62, 65] pcs [2, 5, 10]
- bar 10: III maj root= 53 tones [53, 57, 60] pcs [0, 5, 9]
- bar 11: VII maj root= 60 tones [60, 64, 67] pcs [0, 4, 7]
- bar 12:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]
- bar 13:  VI maj root= 58 tones [58, 62, 65] pcs [2, 5, 10]
- bar 14: III maj root= 53 tones [53, 57, 60] pcs [0, 5, 9]
- bar 15: VII maj root= 60 tones [60, 64, 67] pcs [0, 4, 7]
- bar 16:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]
- bar 17:  VI maj root= 58 tones [58, 62, 65] pcs [2, 5, 10]
- bar 18: III maj root= 53 tones [53, 57, 60] pcs [0, 5, 9]
- bar 19: VII maj root= 60 tones [60, 64, 67] pcs [0, 4, 7]
- bar 20:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]
- bar 21:  VI maj root= 58 tones [58, 62, 65] pcs [2, 5, 10]
- bar 22: III maj root= 53 tones [53, 57, 60] pcs [0, 5, 9]
- bar 23: VII maj root= 60 tones [60, 64, 67] pcs [0, 4, 7]
- bar 24:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]
- bar 25:  VI maj root= 58 tones [58, 62, 65] pcs [2, 5, 10]
- bar 26: III maj root= 53 tones [53, 57, 60] pcs [0, 5, 9]
- bar 27: VII maj root= 60 tones [60, 64, 67] pcs [0, 4, 7]
- bar 28:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]
- bar 29:  VI maj root= 58 tones [58, 62, 65] pcs [2, 5, 10]
- bar 30: III maj root= 53 tones [53, 57, 60] pcs [0, 5, 9]
- bar 31: VII maj root= 60 tones [60, 64, 67] pcs [0, 4, 7]

## Voices (instrument registry)
- **Lead** -- Violin (program 40)
- **Pad** -- Tremolo Strings (program 44)
- **Bass** -- Double Bass (program 43)
- **Counter** -- Celesta (program 8)
- **Drums** -- Drum Kit (channel 9, GM percussion)

## Variation (style -> method paradigm)
- Intro: transpose
- Build: octave_displace
- Rise: transpose
- Peak: transpose
- Resolve: octave_displace

## Verification
- **Grid (perfect):** off-16th = 0/1451 (must be 0)
- **Grid (humanized):** off-16th = 1317/1451 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Pad [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Counter [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:** seed=374, per-voice profiles={'Lead': {'seed': 37774, 'profile': {'timing_sigma_ms': 7.0, 'velocity_sigma': 6.0, 'duration_scale': 1.0, 'duration_sigma': 0.03, 'layback_ms': 1.0, 'phrase_corr': 0.6, 'velocity_min': 20, 'velocity_max': 127, 'couple_thresh': 15.0}, 'n_notes': 310, 'mean_abs_shift_ticks': 3.058, 'max_abs_shift_ticks': 13, 'mean_abs_vel_delta': 4.707, 'timing_sigma_ticks': 4.368}, 'Pad': {'seed': 37775, 'profile': {'timing_sigma_ms': 7.0, 'velocity_sigma': 6.0, 'duration_scale': 1.0, 'duration_sigma': 0.03, 'layback_ms': 1.0, 'phrase_corr': 0.6, 'velocity_min': 20, 'velocity_max': 127, 'couple_thresh': 15.0}, 'n_notes': 932, 'mean_abs_shift_ticks': 3.547, 'max_abs_shift_ticks': 12, 'mean_abs_vel_delta': 4.756, 'timing_sigma_ticks': 4.368}, 'Bass': {'seed': 37776, 'profile': {'timing_sigma_ms': 10.0, 'velocity_sigma': 6.0, 'duration_scale': 1.0, 'duration_sigma': 0.03, 'layback_ms': 8.0, 'phrase_corr': 0.6, 'velocity_min': 20, 'velocity_max': 127, 'couple_thresh': 15.0}, 'n_notes': 50, 'mean_abs_shift_ticks': 5.96, 'max_abs_shift_ticks': 16, 'mean_abs_vel_delta': 4.78, 'timing_sigma_ticks': 6.24}, 'Counter': {'seed': 37777, 'profile': {'timing_sigma_ms': 7.0, 'velocity_sigma': 5.0, 'duration_scale': 1.0, 'duration_sigma': 0.015, 'layback_ms': 1.0, 'phrase_corr': 0.6, 'velocity_min': 20, 'velocity_max': 127, 'couple_thresh': 15.0}, 'n_notes': 100, 'mean_abs_shift_ticks': 3.2, 'max_abs_shift_ticks': 12, 'mean_abs_vel_delta': 3.96, 'timing_sigma_ticks': 4.368}, 'Drums': {'seed': 37778, 'profile': {'timing_sigma_ms': 2.0, 'velocity_sigma': 4.0, 'duration_scale': 1.0, 'duration_sigma': 0.008, 'layback_ms': 0.0, 'phrase_corr': 0.6, 'velocity_min': 20, 'velocity_max': 127, 'couple_thresh': 15.0}, 'n_notes': 59, 'mean_abs_shift_ticks': 0.763, 'max_abs_shift_ticks': 3, 'mean_abs_vel_delta': 3.373, 'timing_sigma_ticks': 1.248}}

## Renders (mastered)
- 374-lorenz-cinematic-phase1: LUFS=-14.01 dBTP=-2.16 silence=19.0% dur=101.4s (target -14.0 LUFS)
- 374-lorenz-cinematic-perfect: LUFS=-14.00 dBTP=-1.00 silence=4.4% dur=101.8s (target -14.0 LUFS)
- 374-lorenz-cinematic-humanized: LUFS=-14.00 dBTP=-1.00 silence=5.0% dur=102.4s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`

# REPORT — 329-lounge-pso-swarm

**Nightly composition job (ID 1fc3fd65d359) · 2026-12-06 · Method 117 (concrete layer).**

| Field | Value |
|---|---|
| Style | **Lounge** (random over genre folders; Axel + Kinderlied + recent Jazz/Trap excluded) |
| Method | **117 — Particle Swarm Optimization Composition (PSOC)** (Stochastic / metaheuristic) |
| Layer | **concrete** (weekly abstract cadence ~1/7; this draw was concrete) |
| Form | **blues-12** → `Blues(12)` = **12 bars** (from `pick_form("lounge")` — no style hint matched, full non-loop palette fallback) |
| Key | **F major** (ionian) — pc {C, D, E, F, G, A, Bb} = {0, 2, 4, 5, 7, 9, 10} |
| BPM | 90 | 4/4 | 480 TPB | BAR = 1920 |
| Harmoniser | **chordarp** (template source) → I–V–vi–IV in F (F–C–Dm–Bb); `compose_order = harmony-first` |
| Voices | Lead (Tenor Sax), Harmony (Rhodes), Bass (Double Bass), Drums (Drum Kit, ch 9) |

Methods excluded (used last ~7 days): 007, 011, 019, 023, 025, 026, 035, 036, 037, 042, 053, 060, 067, 069, 075, 077, 086, 126, 132, 134, 136, 139, 141, 144.

Method 117 (PSOC) carries **no harmonic phase-1 reading** — its phase-1 signal
is a converged melodic contour (a global-best particle position vector), not a
chord grammar — so the harmoniser was drawn from the template pool (chordarp),
source = template.

## 1. Method — Particle Swarm Optimization (117, Stochastic, concrete)

A swarm of `P=40` candidate melodies ("particles") explores a `D=24`-dimension
lead space (2 notes/bar × 12 bars; each dimension = a continuous MIDI pitch in
[54, 78], the tenor-sax register). Each particle flies by the canonical PSO
update:

```
v_i ← w·v_i + c1·r1·(pbest_i − x_i) + c2·r2·(gbest − x_i)
x_i ← x_i + v_i   (clamped to [54, 78])
```

with inertia `w=0.72`, cognitive/social weights `c1=c2=1.5`, `I=80` iterations.

**Fitness** (maximised) is a weighted melodic-energy functional:
1. **Chord-tone gravity** (−1.0 × |pitch − nearest chord tone|) — pulls every
   note toward the bar's active chord tone.
2. **Tonal pull** (−0.3 × min distance to F/C/G) — biases toward tonic-orbit PCs.
3. **Interval smoothness** (−0.6 × excess above a 12-semitone step) — rewards
   conjunct motion, penalises wide leaps.

The converged **global best** (`gbest_fit = −7.99`) is the raw lead contour:
Phase 1 emits it unquantised (float pitches, off-grid onsets); Phase 2 snaps it
to chord tones + the 8th grid. This is the mandated **two-phase architecture** —
PSO supplies the algorithmic material, musicom's rules layer (chordarp harmony,
chord-tone quantisation, voice-leading/audit) imposes the harmonic grammar.

## 2. MUSICAL DNA

- **Key** F major (ionian), tonic F=5. Scale pcs {0,2,4,5,7,9,10}.
- **Progression** (chordarp template): I–V–vi–IV cycled 3× = 12 bars:
  `F — C — Dm — Bb` (root midi 53 — 60 — 62 — 58).
- **Voices / instruments** (registry): Tenor Sax (lead), Rhodes electric piano
  (harmony, voiced by the chordarp harmoniser), Double Bass (walking), Drum Kit
  (ch 9, brushed lounge feel).
- **Texture**: 90 BPM laid-back lounge = soft brushed snare on 2&4, ride
  quarter pulse, walking root-fifth-octave-third bass, PSO-optimised tenor-sax
  melody over the Rhodes chord pad.

## 3. Two-phase results

### Phase 1 (raw)
Single tenor-sax voice (`RawPSO`), 24 events, **off-grid 16/24** (unquantized
float contour), chromatic. Zero-drift gate passed.

### Phase 2 (rules)
Four voices, chord-tone snapped + 8th-grid quantised. Harmony voice is voiced by
the chordarp harmoniser's `voice()` (not a hand-rolled pad).

## 4. Grid audit (perfect layer)

| Grid | Off-grid / total (pitched) |
|---|---|
| 8th (240) | **0 / 205** |
| 16th (120) | **0 / 205** |

Perfect layer is grid-locked: **0 off-grid on both 8th and 16th**.

## 5. Harmony audit (tiered pitch discipline)

`workflows.pitch_audit.audit_voice` per pitched voice (chord-pcs per bar, strong
grid = downbeat):

| Voice | audible | strong_ok | weak_in_scale | untagged_out_of_scale | tagged_non_resolving | strong_violations | PASS |
|---|---|---|---|---|---|---|---|
| Lead | 24 | 12 | 12 | 0 | 0 | 0 | ✅ |
| Harmony | 133 | 47 | 86 | 0 | 0 | 0 | ✅ |
| Bass | 48 | 12 | 36 | 0 | 0 | 0 | ✅ |

**0 untagged out-of-scale / 0 non-resolving / 0 strong violations** across all
pitched voices. No tagged chromatic ornaments used (lead/counter permitted but
not needed — every note is diatonic + chord-tone).

## 6. Humanization + dual-version export

`export_dual` (seed `hz_seed = 25127`), style=lounge (falls back to the default
organic profile: timing 7 ms, velocity 6.0, phrase_corr 0.40, layback 1.0 ms),
per-voice instrument DNA from the registry.

| Voice | seed | n_notes | mean_abs_shift (ticks) | max_abs_shift | mean_abs_vel_delta |
|---|---|---|---|---|---|
| Lead (Tenor Sax) | 2537827 | 24 | 2.79 | 6 | 4.96 |
| Harmony (Rhodes) | 2537828 | 133 | 4.47 | 14 | 3.68 |
| Bass (Double Bass) | 2537829 | 48 | 6.96 | 17 | 4.67 |
| Drums (Drum Kit) | 2537830 | 96 | 0.94 | 3 | 3.24 |

Role ordering is correct: **drums anchor tightest** (0.94 ticks), **bass lays
back most** (6.96 ticks), lead mid (2.79). Perfect MIDI 0 off-grid; humanized
MIDI **191/205 off-grid** — proves the humanizer ran.

## 7. Zero-drift

All three MIDIs read back with **unique_track_lengths = 1** (every note track
pads to the same absolute tick length). `validate()` passed for both phases.

## 8. Render + mastering (all three)

| Version | dur (s) | silence | integrated LUFS | true peak | MIDI bytes | OGG bytes |
|---|---|---|---|---|---|---|
| phase1 | 34.00 | 59.7% | −17.02 | −1.00 dBTP | 296 | 269 263 |
| perfect | 35.92 | 11.0% | −14.12 | −1.00 dBTP | 2 409 | 243 145 |
| humanized | 35.92 | 12.8% | −14.10 | −1.00 dBTP | 2 414 | 242 558 |

`target_for_style("lounge")` = **−14.0 LUFS** (fallback — lounge not in the
genre map), ceiling −1 dBTP. Perfect / humanized land within 0.12 LUFS of target.
Phase 1's −17.02 LUFS + 59.7% silence are the expected signature of a sparse
single-voice raw draft (24 tenor-sax notes over 12 bars) — not a defect; the
silence is inter-note space, and the master correctly refuses to push a
near-silent signal to −14 LUFS. No mid-track gaps in the perfect/humanized RMS
maps (per-second RMS ≥ 0.05 through the body; the last ~3 s drop to 0 is the
reverb tail).

## 9. Files

```
/opt/data/projects/Styles/Lounge/329-lounge-pso-swarm/
├── compose.py            # PSO two-phase composer
├── render_audio.py       # FluidSynth → master → Opus OGG
├── verify.py             # size / zero-drift / off-grid gate
├── REPORT.md             # this file
├── README.md
├── index.html            # dashboard
├── MIDI/
│   ├── 329-lounge-pso-swarm-phase1.mid      (+ provenance.json)
│   ├── 329-lounge-pso-swarm-perfect.mid     (+ provenance.json)
│   └── 329-lounge-pso-swarm-humanized.mid   (+ provenance.json)
├── Audio/
│   ├── 329-lounge-pso-swarm-phase1.ogg      (wav + render_report.json)
│   ├── 329-lounge-pso-swarm-perfect.ogg
│   └── 329-lounge-pso-swarm-humanized.ogg
└── Analysis/
    ├── summary.json
    ├── grid_visualization.txt
    └── grid_visualization_phase1.txt
```

## 10. Why this differs from last night

Last night (328) was **Arnold Cat Map** (Nature-Led, conservative chaos) — a
deterministic Anosov permutation of a conserved pitch-class bag, harmoniser
chordarp, key D. Tonight is **PSO** (Stochastic, fitness-guided) — a swarm
metaheuristic that *optimises* a lead melody against an explicit
chord-tone/tonal-gravity/smoothness objective rather than permuting a fixed
bag; harmoniser again chordarp (I–V–vi–IV, this time in F), same
harmony-first order. The difference: last night's melody was a theorem of a
conservative map; tonight's is a converged *optimum* of a cost function —
same harmonic grammar, opposite generative engine (Nature-Led vs Stochastic).

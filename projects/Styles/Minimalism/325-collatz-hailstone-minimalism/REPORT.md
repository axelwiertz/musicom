# REPORT — 325-collatz-hailstone-minimalism

**Nightly composition job (ID 1fc3fd65d359) · 2026-12-03 · Method 136 (concrete layer).**

## 1. Selection (LAYERED METHODOLOGY)

Seeded `2026120323` random selection:

| | |
|---|---|
| Style | **Minimalism** (random over genre folders; Axel + Kinderlied excluded) |
| Method | **136 — Collatz Hailstone Composition (CHC)** (Rules-Based) |
| Layer | **concrete** (weekly abstract cadence ~1/7; this draw was concrete) |
| Form | **rondo** → `A(8) B(8) A(8) C(8) A(8)` = **40 bars** (from `pick_form("minimalism")`, sections doubled 4→8 bars for a fuller minimalist pulse piece) |
| Key | **G major** (ionian) — bright process-music convention (1 sharp) |
| Tempo | **100 BPM**, 4/4, 480 TPB |
| Harmoniser | **chordarp** (template source) → I–V–vi–IV in G (G–D–Em–C) |

Methods excluded (used last ~7 days): 007, 011, 019, 023, 025, 026, 035, 036, 037, 042, 053, 067, 069, 075, 077, 086, 126, 132, 134, 139, 144.

### Why this harmoniser differs from last night

Method 136 (Collatz) carries **no harmonic phase-1 reading** — its phase-1 signal
is a parity-driven contour walk (pitch/rhythm), not a chord grammar.
`select_harmonizer("136", rng)` therefore dropped the method source and drew
**chordarp**, which resolves to the same I–V–vi–IV template as last night's
`functional` — but the *latent* difference is the method itself: last night
threaded harmony over an NST content skeleton (Ambient, Ab), tonight over a
number-theoretic trajectory (Minimalism, G). Harmony is threaded **per bar**
through `harmonizer_plan(...)` and snapped to each bar's active chord. Source =
**template**.

## 2. Method 136 — Collatz Hailstone Composition (self-contained)

The piece iterates the Collatz 3n+1 map. Each hailstone trajectory yields:

- **Parity** (even = halving, odd = 3n+1) → contour step: a scale-degree walker
  moves **down** on even steps (descent/decay toward 1) and **up** on odd steps
  (ascent/expansion).
- **Bit-length** → register + velocity: bigger values sit higher and louder (the
  record-holder seeds' climb to 9232 becomes a register climb).
- **Total stopping time σ(n)** → event count per section.
- **Universal 4→2→1 tail** → the HOME cadence: every trajectory ends in the same
  three steps, realized as the Celesta ritornello in every A section (the rondo
  returns to HOME by a *theorem*, not a convention).

**Record-holder ladder** (form dramaturgy): A = seed 7 (16 steps, stable
ritornello), B = seed 27 (the famous 111-step climb), C = seed 97 (record-holder
climb), A returns to seed 7. Echo voice = companion seeds (9 / 15 / 25).

**Phase 1 (raw)** — single Marimba voice: the parity contour walk with float
(off-grid) onsets spreading each trajectory across its section, bit-length
register drift, and ±1 chromatic micro-jitter. No harmony, one voice.

**Phase 2 (minimalism rules)** — the walker's degrees are snapped to each bar's
chord tone (in-scale AND in-chord), onsets are snapped to the steady 8th grid
(240 ticks), and the line is re-voiced into the full 5-voice texture. The
hailstone contour is preserved in pitch; the *steady pulse* is the minimalism
style transferred on top.

## 3. Voices + instruments (from instrument registry)

| Voice | Instrument | Program | Channel | Role |
|---|---|---|---|---|
| Lead | Marimba | 12 | 0 | hailstone contour, steady 8th pulse |
| Echo | Vibraphone | 11 | 1 | companion seed, quarter-note phase-shift (Reich canon) |
| Pad | String Ensemble | 48 | 2 | sustained wide triads (whole bar) |
| Bass | Double Bass | 43 | 3 | steady pulse root/fifth (beats 1–4) |
| Bell | Celesta | 8 | 4 | 4→2→1 cadence ritornello (A sections only) |

## 4. Harmony (per-bar functional)

`chordarp` harmoniser → **I–V–vi–IV**, repeated over 40 bars:

```
G  D  Em  C   (x10)
```

Degree/quality names (from the `HarmonyPlan` chord objects): I(G maj),
V(D maj), vi(Em min), IV(C maj).

## 5. Grid audit (pre-humanization)

| Voice | off-8th | off-16th | total |
|---|---|---|---|
| All pitched (perfect) | **0** | **0** | 673 |

Phase-1 raw draft is off-grid **by construction** (342/388 off-8th) — that is
the un-quantized character preserved before the rules layer.

## 6. Harmony audit (tiered pitch discipline, `workflows.pitch_audit`)

| Voice | audible | strong_ok | weak_in_scale | untagged_out | tagged_non_resolving | strong_viol | PASS |
|---|---|---|---|---|---|---|---|
| Lead | 179 | 22 | 157 | 0 | 0 | 0 | ✓ |
| Echo | 102 | 0 | 102 | 0 | 0 | 0 | ✓ |
| Pad | 160 | 160 | 0 | 0 | 0 | 0 | ✓ |
| Bass | 160 | 40 | 120 | 0 | 0 | 0 | ✓ |
| Bell | 72 | 0 | 72 | 0 | 0 | 0 | ✓ |

**0 untagged out-of-scale, 0 non-resolving ornaments, 0 strong violations**
across all five voices. No chromatic ornaments were authored (all roles
chromatic-free — lead included), so the strict-discipline readback is exact.

## 7. Humanization (style-derived, seeded)

`hz_seed = 90440` (md5 of style+key+bpm+bars+project). Style profile =
`profile_for_style("minimalism")` (5 ms timing σ, 3 velocity σ, 0 layback,
phrase_corr 0.55); per-instrument DNA from the registry (bass keeps its 8 ms
layback DNA — rhythm-section role).

| Voice | seed | mean \|shift\| (ticks) | max \|shift\| (ticks) | mean \|vel Δ\| | timing σ (ticks) |
|---|---|---|---|---|---|---|
| Lead | 9134440 | 2.635 | 10.0 | 4.296 | 4 |
| Echo | 9134441 | 2.742 | 8.0 | 3.339 | 4 |
| Pad | 9134442 | 2.812 | 9.0 | 4.187 | 4 |
| Bass | 9134443 | **7.042** | 21.0 | 4.386 | **8** |
| Bell | 9134444 | 2.667 | 8.0 | 4.542 | 4 |

Bass lays back hardest (mean shift 7.0 ticks vs ~2.7 for the pitched/melodic
voices) — the rhythm-section DNA winning over the style profile, exactly as the
timing-authority rule prescribes.

## 8. Two versions (perfect vs humanized)

| | off-8th | off-16th | total notes |
|---|---|---|---|
| phase1 (raw) | 342 | 342 | 388 |
| perfect (grid-locked) | **0** | **0** | 673 |
| humanized | **609** | **609** | 673 |

The perfect layer is byte-exactly on-grid (0 off 8th/16th); the humanized twin
is off-grid on 609/673 notes (the other 64 land on a grid point by chance) —
this proves the humanizer ran while the note *set* is identical (673 = 673).

## 9. Zero-drift

`validate()` passed for both phase-1 and phase-2 composers. Readback of the
padded track length (terminal landmark included, NOT last note_off):

```
phase1     padded lengths = [76800]              distinct = 1
perfect    padded lengths = [76800 ×5]           distinct = 1
humanized  padded lengths = [76800 ×5]           distinct = 1
```

All note tracks pad to exactly 76800 ticks (40 bars × 1920). No drift.

## 10. Silence / RMS profile

| | silence ratio | rms_mean | rms_max |
|---|---|---|---|
| phase1 | 22.24% | 0.0951 | 0.2126 |
| perfect | 4.82% | 0.0811 | 0.1582 |
| humanized | 4.81% | 0.0809 | 0.1448 |

Phase 1's 22% is a single un-sustained marimba voice (natural decay gaps +
tail padding), not a mid-track defect. The textured perfect/humanized layers
sit at ~4.8% (dense pad + bass sustain). No mid-track gaps > 30%.

## 11. Post-master loudness

Target for minimalism: `target_for_style("minimalism")` = **−18 LUFS**, ceiling −1 dBTP.

| | integrated LUFS | true peak dBTP | target |
|---|---|---|---|
| phase1 | −18.03 | −1.35 | −18.0 |
| perfect | −18.00 | −2.62 | −18.0 |
| humanized | −18.00 | −2.73 | −18.0 |

True peak sits below the −1 ceiling (the limiter is a ceiling, not a target —
correct for a sparse/percussive dynamic at −18 LUFS).

## 12. Files

| Artifact | Size |
|---|---|
| `MIDI/…-phase1.mid` | 3165 B |
| `MIDI/…-perfect.mid` | 6048 B |
| `MIDI/…-humanized.mid` | 5890 B |
| `Audio/…-phase1.ogg` | 969 707 B |
| `Audio/…-perfect.ogg` | 681 761 B |
| `Audio/…-humanized.ogg` | 685 890 B |

All > 40 B. One provenance sidecar per MIDI, plus root `provenance.json`,
`Analysis/compose_summary.json`, `render_report.json`, `verification.json`,
and both grid visualizations. SoundFont = FluidR3_GM.sf2 (`discover_soundfont()`).

## 13. Fixes applied

The repeated **"A"** rondo section (A–B–A–C–A) collided in
`fill_voice_section`, which looks up sections by **first name match** — the 2nd
and 3rd "A" fills overwrote column 0, leaving the C and final-A sections empty
(phase-1 audible notes collapsed to bars 0–23). Fixed by giving each rondo
section a **unique composer name** (`section_uniq(name, si)` → `A_0, B_1, A_2,
C_3, A_4`) while preserving the logical A/B/A/C/A form in metadata, seeds, and
the bell's ritornello section trigger. Post-fix readback spans all 40 bars.

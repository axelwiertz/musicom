# REPORT — 327-trap-s4-state-space

**Nightly composition job (ID 1fc3fd65d359) · 2026-12-04 · Method 060 (concrete layer).**

## 1. Selection (LAYERED METHODOLOGY)

Seeded `2026120423` random selection:

| | |
|---|---|
| Style | **Trap** (random over genre folders; Axel + Kinderlied + recent Folk/Rock/Balfolk/Ambient/Minimalism excluded) |
| Method | **060 — Structured State-Space Sequence Composition (S4SC)** (AI-Driven) |
| Layer | **concrete** (weekly abstract cadence ~1/7; this draw was concrete) |
| Form | **intro-verse-chorus-bridge-outro** → `Intro(4) Verse(8) Chorus(8) Bridge(4) Outro(4)` = **28 bars** (from `pick_form("trap")`) |
| Key | **D minor** (aeolian) — trap convention (flat-side dark) |
| Tempo | **155 BPM**, 4/4, 480 TPB |
| Harmoniser | **abstract** (template source) → ABS-002 subset walk; `compose_order = harmony-first` |

Methods excluded (used last ~7 days): 007, 011, 019, 023, 025, 026, 035, 036, 037, 042, 053, 067, 069, 075, 077, 086, 126, 132, 134, 139, 144, 136.

### Why this harmoniser differs from last night

Method 060 (S4SC) carries **no harmonic phase-1 reading** — its phase-1 signal
is a scalar readout of a latent state recurrence (pitch/register contour), not a
chord grammar. `select_harmonizer("060", rng)` therefore dropped the method
source and drew **abstract** (ABS-002 subset walk). Unlike the last two nights
(`chordarp` I–V–vi–IV on 325, a fixed template on 324), the **abstract**
harmoniser walks 12TET subsets (*{C,E,G}, {D,F,A}, {C,E,A}, {C,F,A}*) under a
tension curve — a modal, drift-y trap harmony rather than a functional loop.
Crucially, tonight the harmony/pad voice is **voiced by the harmoniser's
`voice()`** (register-spread subset block), not a hand-rolled pad — this is the
2026-12-04 `voice()` wiring (see §3). `compose_order = harmony-first` means the
`HarmonyPlan` is established first, then lead/bass/arp are snapped onto it.

## 2. Method 060 — Structured State-Space Sequence (self-contained)

The piece iterates a selective state-space recurrence (Mamba/HiPPO lineage):

- **Latent state** `h ∈ R⁴` with a HiPPO-like decay spectrum `A = [-0.3,-0.7,-1.1,-1.6]`.
- **Selective gates**: discretization `Δ = softplus(−0.4 + x)` and input
  projection `B = w_B·x` are *input-driven*, so the model chooses what to
  persist vs decay — chord-function/motif memory at O(N) cost.
- **Recurrence**: `h ← exp(Δ·A)·h + Δ·B`; scalar readout `y = C·h`.
- **Mapping**: `tanh(y)` → scale-degree index (walk of the D-minor pc set),
  `|y|` → state-energy register (the "loud" climbs), all at float off-grid onsets.

**Phase 1 (raw)** — single square lead: the S4SC contour with float (off-grid)
onsets spreading each trajectory across its section, register drift, and ±1
chromatic jitter. No harmony, one voice.

**Phase 2 (trap rules)** — degrees snap to each bar's subset chord tone
(in-scale AND in-chord), onsets snap to the 8th grid (240), re-voiced into the
5-voice trap texture. The latent contour is preserved in pitch; the *grid-locked
half-time groove* is the trap style transferred on top.

## 3. Harmony (abstract harmoniser, `voice()` wired live)

`abstract` harmoniser → ABS-002 subset walk (anchor maj0/min9/maj5/min2/dom70/maj70):

```
{C,E,G} {D,F,A} {C,E,A} {C,F,A} {D,F,A} {C,E,G} ...  (28 bars, walked subsets)
```

All subset tones sit inside **D natural minor** (union {C,D,E,F,G,A} ⊂
{0,2,4,5,7,9,10}), so every voiced note is in-scale **and** in-chord by
construction. The **pad/harmony voice is filled from
`AbstractHarmonizer.voice()`** — a register-spread subset block (root in the
bass octave, upper tones spread 60–84), NOT the old sustained-pad filler. This
is the distinguishing change: the harmony *texture* now comes from the
harmoniser, not a static block.

## 4. Voices + instruments (from instrument registry)

| Voice | Instrument | Program | Channel | Role |
|---|---|---|---|---|
| Lead | Lead 1 Square | 80 | 0 | S4SC latent contour, 8th pulse |
| Pad | Polysynth Pad | 90 | 1 | abstract harmoniser `voice()` subset block |
| Bass | Synth Bass 1 | 38 | 2 | deep 808 root, half-time |
| Arp | Lead 2 Sawtooth | 81 | 3 | fast descending chord-tone riff |
| Drums | Drum Kit | 0 | 9 | kick / half-time snare / 8th hats |

## 5. Grid audit (pre-humanization)

| Voice | off-8th | off-16th | total |
|---|---|---|---|
| All pitched (perfect) | **0** | **0** | 432 |

Phase-1 raw draft is off-grid **by construction** (120/142 off-8th, 88/142
off-16th — float onsets, not even 16th-aligned) — the un-quantized character
preserved before the rules layer.

## 6. Harmony audit (tiered pitch discipline, `workflows.pitch_audit`)

| Voice | audible | strong_ok | weak_in_scale | untagged_out | tagged_non_resolving | strong_viol | PASS |
|---|---|---|---|---|---|---|---|
| Lead | 124 | 12 | 112 | 0 | 0 | 0 | ✓ |
| Pad | 84 | 84 | 0 | 0 | 0 | 0 | ✓ |
| Bass | 112 | 28 | 84 | 0 | 0 | 0 | ✓ |
| Arp | 112 | 28 | 84 | 0 | 0 | 0 | ✓ |

**0 untagged out-of-scale, 0 non-resolving ornaments, 0 strong violations**
across all four pitched voices. No chromatic ornaments were authored — every
role is chromatic-free, and the abstract subset walk lies entirely inside the
D-minor scale, so the strict-discipline readback is exact.

## 7. Humanization (style-derived, seeded)

`hz_seed = 9279` (md5 of style+key+bpm+bars+project). Per-voice child seeds
`hz_seed*101 + row` → 937179…937183. Style profile = `profile_for_style("trap")`
(~4 ms timing σ); instrument DNA from the registry (drums anchor 2 ms / 0
layback, synth bass lays back +8 ms).

| Voice | seed | mean \|shift\| (ticks) | max \|shift\| (ticks) | mean \|vel Δ\| | timing σ (ticks/ms) |
|---|---|---|---|---|---|---|
| Lead | 937179 | 8.274 | 18.0 | 2.927 | 4.96 / 4.0 |
| Pad | 937180 | 9.512 | 16.0 | 2.917 | 4.96 / 4.0 |
| Bass | 937181 | 9.455 | 20.0 | 3.000 | 6.20 / 5.0 |
| Arp | 937182 | 7.411 | 15.0 | 3.429 | 4.96 / 4.0 |
| Drums | 937183 | **1.607** | 7.0 | 3.321 | 2.48 / 2.0 |

Drums anchor hardest (mean shift 1.6 ticks, 2.0 ms σ) while the bass carries
the 8 ms layback DNA (+ tighter 5 ms timing) — rhythm-section DNA winning over
the style profile, exactly as the timing-authority rule prescribes.

## 8. Two versions (perfect vs humanized)

| | off-8th | off-16th | total notes |
|---|---|---|---|
| phase1 (raw) | 120 | 88 | 142 |
| perfect (grid-locked) | **0** | **0** | 432 |
| humanized | **425** | **425** | 432 |

The perfect layer is byte-exactly on-grid (0 off 8th/16th); the humanized twin
is off-grid on 425/432 notes (the other 7 land on a grid point by chance) —
this proves the humanizer ran while the note *set* is identical (432 = 432).

## 9. Zero-drift

`validate()` passed for both phase-1 and phase-2 composers (`export_dual`
re-validates both twins). Readback of PADDED track length (terminal landmark
included, NOT last note_off):

```
phase1     padded lengths = [53760]              distinct = 1
perfect    padded lengths = [53760 ×5]           distinct = 1
humanized  padded lengths = [53760 ×5]           distinct = 1
```

All tracks pad to exactly 53760 ticks (28 bars × 1920). No drift.

## 10. Silence / RMS profile

| | silence ratio | rms_mean | rms_max |
|---|---|---|---|
| phase1 | 26.13% | 0.2303 | 0.3461 |
| perfect | 8.08% | 0.1828 | 0.2176 |
| humanized | 8.25% | 0.1867 | 0.2345 |

Phase 1's 26% is a single un-sustained square lead (natural decay gaps + tail
padding), not a mid-track defect. The textured perfect/humanized layers sit at
~8% (dense pad + bass + drum sustain). No mid-track gaps > 30%.

## 11. Post-master loudness

Target for trap: `target_for_style("trap")` = **−8 LUFS**, ceiling −1 dBTP.

| | integrated LUFS | true peak dBTP | target |
|---|---|---|---|
| phase1 | −8.21 | −1.00 | −8.0 |
| perfect | −9.64 | −1.00 | −8.0 |
| humanized | −9.67 | −1.00 | −8.0 |

The dense trap mix hits the −1 dBTP **true-peak ceiling** (all three at exactly
−1.00): the LUFS normalise pushes peaks above the ceiling, and the limiter
clamps them back, pulling the integrated LUFS ~1.6 dB below target. This is the
documented "true-peak is a ceiling, not a target" behaviour for loud/percussive
genres — the peak is correctly bounded, and the loudness lands a touch quiet
rather than clipping. True peak ≤ −1 everywhere ✓.

## 12. Files

| Artifact | Size |
|---|---|
| `MIDI/…-phase1.mid` | 1393 B |
| `MIDI/…-perfect.mid` | 6468 B |
| `MIDI/…-humanized.mid` | 6353 B |
| `Audio/…-phase1.ogg` | 455 713 B |
| `Audio/…-perfect.ogg` | 337 037 B |
| `Audio/…-humanized.ogg` | 341 277 B |

All > 40 B. One provenance sidecar per MIDI, plus root `provenance.json`,
`Analysis/compose_summary.json`, `render_report.json`, `verification.json`, and
both grid visualizations. SoundFont = FluidR3_GM.sf2 (`discover_soundfont()`).

## 13. Fixes applied

- **`voice()` wiring (2026-12-04 contract)**: the harmony/pad voice is filled
  from `AbstractHarmonizer.voice()` (register-spread subset block), not the
  legacy `_fill_pad`. First nightly composition to ship the live
  harmoniser-voiced texture.
- **`compose_order` threading**: `compose_order_for("abstract")` →
  `harmony-first`; the `HarmonyPlan` is established before lead/bass/arp, which
  snap to each bar's active subset chord.
- **Form/harmoniser RNG ordering**: `pick_form(style, rng)` is called *before*
  `select_harmonizer(id, rng)` on the same seeded `Random(raw_seed)`, so the
  deterministically-selected form (`intro-verse-chorus-bridge-outro`) and
  harmoniser (`abstract`) are self-consistent with the selection contract
  (an earlier draft drew the harmoniser first and got `chordarp`, whose 16th-lane
  voice is off-8th — mismatch caught and corrected).
- **Abstract-harmony in-scale guarantee**: verified the ABS-002 walk's subset
  union ({0,2,4,5,7,9}) is a strict subset of D natural minor, so the voiced pad
  passes the tiered pitch discipline with 0 violations (no chromatic pad notes).

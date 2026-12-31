# REPORT — 376-samba-euclidean-batucada

Autonomous nightly composition (two-phase architecture). 2026-12-30.

## Summary

| Field | Value |
|---|---|
| Project | `376-samba-euclidean-batucada` |
| Style | **samba** (batucada) |
| Method | **012 — Euclidean Groove Locking** (Layer **concrete**, Paradigm **Rules-Based**) |
| Generative signature | `Euclidean onset grid + chord-cycle pitch` |
| Key / meter / tempo | D major / 4-4 / 104 BPM (BAR = 1920, 480 TPB) |
| Form | **through-composed** (samba batucada vamp, 6 sections × 4 bars = 24 bars) |
| Harmoniser | **chordarp** (source: template; `compose_order` = harmony-first) |
| Seed | 376 |

## Method + why it differs from recent nights

Method 012 distributes `k` onsets evenly over `n` slots via the Bjorklund
algorithm (`(i * pulses) % steps < pulses`, first hit at slot 0). The lead is
driven by **E(7,16)** — 7 hits per 16-sixteenth bar — and each hit cycles
through the active bar's chord tones (ascend-then-descend mirror arpeggio):
the literal "Euclidean onset grid + chord-cycle pitch" signature.

Recent 7 nights exercised PCFG (034 ×2), Lorenz/SATM (043), FHN (037), Markov
(002), Tintinnabuli (079), RBNCC (082), Reed-Solomon (167) — all *contour /
grammar / nature / algebraic* generators. Euclidean (012) is a **rhythm-first,
grid-locked Rules-Based** method: the identity lives in the onset lattice, not
the pitch walk. Different paradigm family (rhythm rules), different style
(samba — a dense Latin groove that is idiomatic for Euclidean distribution),
different audible output (a batucada vamp, not a melodic contour).

## Generative pipeline

```
select_harmonizer("012") -> "chordarp" (template source; the 4 template
harmonisers, no method:<id> for a rhythm-template method)
  -> harmonizer_plan -> seeded functional walk in D major
  -> Phase 1: E(7,16) Bjorklund onsets x chord-cycle pitch -> RawNote stream
     (single voice, unquantized character) -> -phase1.mid
  -> Phase 2: realize() spine -> tiered snap (strong=scale+chord, weak=scale)
     -> grid-lock (lead 240) -> style/method variation -> zero-drift fill
  -> supporting texture (harmoniser-voiced pad + comp + bass + drums)
  -> export_dual -> -perfect.mid + -humanized.mid
```

## Voices + instruments (registry source of truth)

| Voice | Instrument | GM prog | ch | register | role |
|---|---|---|---|---|---|
| Lead | Trumpet | 56 | 0 | 64–90 | lead (E(7,16) chord-cycle) |
| Comp | Acoustic Guitar | 25 | 1 | 55–74 | offbeat 8th chord stabs (batida) |
| Bass | Double Bass | 43 | 2 | 33–52 | surdo root/5th quarter pulse |
| Pad | Marimba | 12 | 3 | 62–88 | chordarp-voiced harmony |
| Drums | Drum Kit | — | 9 | — | batucada kit (surdo 2&4, caixa, shaker 16ths) |

## Progression (D major, seeded functional walk, per bar)

```
Intro    : I   IV  ii  V
GrooveA  : I   vi  ii  V
GrooveB  : I   V   I   IV
Feature  : ii  V   I   V
GrooveA2 : I   V   vi  V
Outro    : I   V   V   I   (cadence-closed V->I)
```

## Variation (style -> method paradigm)

Section ops (explicit, all pitch-class- or time-preserving; drawn from the
"rules" paradigm family):
- `GrooveA` — density_scale 0.80
- `GrooveB` — transpose +12 (octave lift)
- `Feature` — raw-level melodic **retrograde** (rules crab; applied BEFORE the
  spine so it stays diatonic and re-locks clean)
- `GrooveA2` — density_scale 0.85
- `Outro` — transpose −12 (octave drop)

Why different from last night: last night (374, Lorenz/SATM = nature paradigm)
used octave-displacement/rotation; tonight the rules paradigm drives
retrograde + thinning + octave transpose — structural crab, not emergent
motion, and on the **lead** (rhythm-grid identity) rather than a register warp.

## Grid audit (pre-humanization, perfect == 0)

| Version | off-16th (120) | off-8th (240) | total notes |
|---|---|---|---|
| perfect | **0** | 24 (16th-note chord arpeggio, on fine grid by design) | 478 |
| humanized | 449 | 449 | 478 |
| phase1 | — (raw) | — | 154 lead |

Per-voice off-16th (perfect): Lead 0, Comp 0, Bass 0, Pad 0, Drums 0.
The 24 off-8th notes are the chordarp marimba 16th arpeggiation (legitimate
16th-note material); every onset sits on the 16th grid. Humanized > 0 proves
the humanizer ran.

## Harmony audit (tiered pitch discipline)

| Voice | mode | audible | untagged_out_of_scale | tagged_non_resolving | strong_violations | PASS |
|---|---|---|---|---|---|---|
| Lead | in-scale-only (varied) | 154 | 0 | 0 | 0 | ✅ |
| Comp | in-chord | 96 | 0 | 0 | 0 | ✅ |
| Bass | in-chord | 96 | 0 | 0 | 0 | ✅ |
| Pad | in-chord | 132 | 0 | 0 | 0 | ✅ |

Drums (ch 9) are rhythm, excluded from the pitch audit. Lead is audited
in-scale-only because variation (octave/time transforms) moves notes across
beats — the "counterline" contract. No chromatic ornaments (0 tagged).

## Humanization (always-on, style-derived, seeded 376)

Per-voice DNA (mean/max abs shift in ticks, velocity delta):

| Voice | timing σ ms | layback ms | mean shift | max shift | vel delta |
|---|---|---|---|---|---|
| Lead (Trumpet) | 7.0 | 2.0 | 3.83 | 16 | 5.63 |
| Comp (Acoustic Guitar) | 7.0 | 2.0 | 3.62 | 12 | 4.46 |
| Bass (Double Bass) | 10.0 | 8.0 | 7.84 | 22 | 4.59 |
| Pad (Marimba) | 7.0 | 2.0 | 4.76 | 13 | 3.80 |
| Drums (Drum Kit) | 2.0 | 0.0 | 1.01 | 4 | 3.28 |

Drums anchor the grid (tightest, 2 ms / 0 layback); bass lays back (+8 ms,
largest mean shift 7.84) — exactly the role-DNA contract. Zero-drift safe:
forward-clamp + boundary-clamp + terminal landmark pinned.

## Zero-drift

`track_len_eq = True`, all 5 voice tracks = **46080 ticks** (24 bars × 1920).
`validate()` PASS on phase-1, phase-2 (both perfect + humanized).

## Audio (render + master)

Soundfont: FluidR3_GM via `discover_soundfont()`; FluidSynth SP-001 → WAV →
`master()` (high-pass 30 Hz → glue → mono-safe → LUFS normalize → −1 dBTP limiter)
→ Opus OGG.

Target LUFS: `target_for_style("samba")` = **−14.0** (samba ∉ GENRE_LUFS map;
not substring-matched by "latin" → fallback).

| Variant | integrated LUFS | true peak dBTP | silence | duration |
|---|---|---|---|---|
| perfect | −14.06 | −1.0 | 0.1466 | 66.83 s |
| humanized | −14.05 | −1.0 | 0.1442 | 66.83 s |
| phase1 | −14.46 | −1.0 | 0.0534 | 57.54 s |

Silence ratios are tail-dominated (post-final-note reverb release), no
mid-track gaps. Peak RMS ~0.18; no digital clipping.

## Files

| File | Size |
|---|---|
| MIDI/376-samba-euclidean-batucada-phase1.mid | — |
| MIDI/376-samba-euclidean-batucada-perfect.mid | — |
| MIDI/376-samba-euclidean-batucada-humanized.mid | — |
| Audio/*-perfect.wav / .ogg | 11.79 MB / 511 KB |
| Audio/*-humanized.wav / .ogg | 11.79 MB / 507 KB |
| Audio/*-phase1.wav / .ogg | 10.15 MB / 488 KB |
| Analysis/grid_visualization.txt, verification.json | — |
| provenance.json (+ per-MIDI sidecars) | — |

## Fixes applied this night

1. **Retrograde clamp off-grid (1 note at 7679)** — the raw-level retrograde
   mirrored onsets as `section_len − s − 120`, which snapped one note to
   exactly `section_len` and the spine clamp pulled it to `section_len − 1`
   (7679 = off every grid). Fixed to `− 240` (mirror the 240-tick note
   duration), so reversed onsets land on the 240 grid strictly below the
   boundary. Result: perfect off-16th 1 → **0**.
2. **phase1 master re-run** — first render pass was killed by a foreground
   timeout mid-phase-1-master, leaving phase1 unmastered (−23 LUFS). Re-ran
   render_master in the background (notify-on-complete); all three variants
   now mastered to ≈−14 LUFS @ −1 dBTP.

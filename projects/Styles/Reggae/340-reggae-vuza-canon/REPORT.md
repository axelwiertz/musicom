# REPORT — 340-reggae-vuza-canon

**Project:** 340-reggae-vuza-canon
**Nightly composition job (ID 1fc3fd65d359), 2026-12-12.** Selection seed `2026121223`.

---

## 1. Selection (seeded, deterministic)

| Field | Value |
|---|---|
| Style | **Reggae** (48-genre pool) |
| Method | **111 — Vuza Tiling Canon Composition (VTCC)** · Layer **concrete** · Paradigm **Rules-Based** |
| Form | **strophic** (4 × Verse, 8 bars each = 32 bars) |
| Harmoniser | **functional** (`compose_order` = **harmony-first**) |
| Key | **Bb natural minor (aeolian)** — tonic Bb (pc 10), pc set `{0,1,3,5,6,8,10}` |
| BPM | 120 (4/4, ska-flavoured reggae) · 480 TPB · BAR 1920 · 8th 240 · 16th 120 |

Method 111 has **no CellMethod adapter** (spec-only in `generator_registry`), so the
raw generator is a bespoke `canon_raw_for_role()` emitting `RawNote(pitch_index,
onset, velocity)` — the exact "spec-only method → bespoke generate()" contract.
**Realization** is NOT hand-rolled: every method-driven voice routes through the
shared spine `workflows.realize_spine.realize(..., variation="style", method_id="111")`.

---

## 2. The Vuza canon (the method's core)

A rhythmic tiling canon: inner rhythm `A ⊂ Z_72` played by `|B|` entry voices so
that the translates `A + b` **partition** `Z_72` exactly (perfect hocket — every
beat struck once, no collisions, no gaps).

- `n = 72` (≥3 distinct prime factors ⇒ capable of aperiodicity).
- `A = {0, 1, 5, 6, 12, 25, 29, 36, 42, 48, 49, 53}` — `|A| = 12` (Vuza motif:
  pairs, singles, long silences).
- `B = {0, 8, 18, 26, 40, 58}` — `|B| = 6` (found by exact-cover search).
- **Verified in code:** `A ⊕ B = Z_72` (72/72 coverage, zero overlap), and **both
  A and B are aperiodic** (no nonzero shift fixes either set) ⇒ a genuine
  **Regular Complementary Canon of Maximal Category (RCMC) / Vuza canon**, not a
  trivial "zoom" of a smaller periodic canon.

**Entry-voice → role map** (6 canon voices → 3 method-driven roles):

| Canon entry | Residues owned | Musical role | Instrument (program) |
|---|---|---|---|
| `b_0 = 0` | `A + 0` | **Bass** | Electric Bass (33) |
| `b_1,b_2,b_3 = 8,18,26` | `A + 8/18/26` | **Skank** (texture) | Acoustic Guitar (25) |
| `b_4,b_5 = 40,58` | `A + 40/58` | **Lead** (melody) | Trumpet (56) |

The canon runs on the **8th-note grid** (slot = 240 ticks); its 9-bar period
(72 slots) is deliberately **out of phase with the 8-bar verse**, so the
aperiodic hocket drifts against the bar lines — form-without-repetition.

**5-voice texture:** Lead (trumpet) · Harmony (Rhodes, harmoniser-voiced) · Bass
(electric bass) · Skank (acoustic guitar) · Drums (reggae **one-drop**, ch9).

---

## 3. Harmony (functional harmoniser, harmony-first)

Style `"reggae"` has **no `PROGRESSIONS` flavour**, so the functional harmoniser
falls through to a **seeded tonal-gravity degree walk** in Bb **minor**
(cadence-closed, plagal `iv → i`). 32 chords, one per bar:

```
i  VI  v  VI  iv  v  III  VI  v  III  VI  v  VI  v  VI  iv
v  i   v  i   VI  iv i    III iv  v   III iv i   iv iv i
```

(The strong `i–VI–v` alternation is the classic aeolian/dorian-flavoured reggae
minor vamp; `iv`/`III` act as passing subdominant/relative-major colour, resolved
by the terminal plagal cadence `iv → i`.)

`compose_order = harmony-first`: the plan is built first, then lead/skank/bass
snap to the chord active in **each bar** (`ctx.harmony_plan = plan_slice`).

---

## 4. Two-phase architecture

**Phase 1 (`-phase1.mid`)** — raw, single trumpet voice. The *composite hocket*
(one onset per 8th slot = 256 onsets over 32 bars) with **chromatic** pitch
(±1-semitone detune) and off-grid jittered onsets. 249/256 onsets off the 16th
grid — the honest pre-rules Vuza signature (no scale/chord snap).

**Phase 2 (`-perfect.mid` / `-humanized.mid`)** — 5-voice rules post-process:
- Lead/Bass/Skank realized via `realize_spine.realize(...)` → tiered snap
  (**strong** beat = scale **then** chord, **weak** = scale only), 16th grid-lock,
  `(start,pitch)` dedup, zero-drift terminal landmark.
- Harmony = `FunctionalHarmonizer.voice(plan_slice)` — sustained per-bar triad.
- Drums = one-drop (kick + snare on **beat 3**, 8th hats, crash at bar 1).

---

## 5. Method/style-dependent variation (spine, 2026-12-12)

`variation="style"` resolves via `resolve_variation(style, method_id, seed)`:
`"reggae"` has **no `VARIATION_BY_STYLE` entry** and method 111 no paradigm tag,
so it resolves to the conservative **pitch-class-preserving** default
`{transpose +12, octave_displace +1}`. Per-section (seeded):

| Section | Resolved op |
|---|---|
| Verse 1 | `octave_displace +1` |
| Verse 2 | `octave_displace +1` |
| Verse 3 | `transpose +12` |
| Verse 4 | `transpose +12` |

Both ops are time/octave-only ⇒ the lead/bass/skank stay **0 out-of-scale** and
**0 out-of-chord** on strong beats (the counterline in-scale contract). This
gives a register lift across the four verses (verses 3–4 an octave brighter).

---

## 6. Verification (real numbers)

### Grid audit (mido readback)

| Layer | pitched onsets | off-16th | off-8th |
|---|---|---|---|
| phase1 | 256 | 249 (raw) | 249 |
| **perfect** | 352 | **0** | **0** |
| **humanized** | 352 | **340** (>0 ⇒ jitter ran) | 340 |

### Zero-drift

All three MIDIs: every note-bearing track measures the **same** length
(`distinct_lens == 1`). ✓

### Tiered pitch audit (`workflows.pitch_audit.audit_voice`, chord-pinned)

| Voice | audible | strong_ok | weak-in-scale | untagged-out | non-resolving | strong_viol | PASS |
|---|---|---|---|---|---|---|---|
| Lead | 84 | 21 | 63 | 0 | 0 | 0 | ✓ |
| Harmony | 96 | 96 | 0 | 0 | 0 | 0 | ✓ |
| Bass | 44 | 15 | 29 | 0 | 0 | 0 | ✓ |
| Skank | 128 | 28 | 100 | 0 | 0 | 0 | ✓ |

All four pitched voices: **0 untagged out-of-scale / 0 non-resolving / 0 strong
violations.** (Drums = ch9, excluded from pitch audit — rhythm, not harmony.)

### Humanization (export_dual, seed 29743)

| Voice | n | mean\|shift\| (ticks) | max shift | mean\|Δvel\| |
|---|---|---|---|---|
| Lead | 84 | 6.07 | 20 | 5.55 |
| Harmony | 96 | 6.79 | 20 | 3.87 |
| Bass | 44 | 7.52 | 17 | 3.48 |
| Skank | 128 | 6.21 | 19 | 5.06 |
| Drums | 321 | **1.29** | 7 | 3.35 |

Drums anchor the grid tightest (1.29 ticks), bass lays back (7.52), melodic
voices breathe — the expected role-derived profile. `timing_sigma_ticks` matches
the style/instrument DNA (drums 1.92, melodic 7.68).

---

## 7. Files

- `MIDI/340-reggae-vuza-canon-phase1.mid` (+ provenance)
- `MIDI/340-reggae-vuza-canon-perfect.mid` (+ provenance)
- `MIDI/340-reggae-vuza-canon-humanized.mid` (+ provenance)
- `Audio/*-perfect.ogg` · `Audio/*-humanized.ogg` · `Audio/*-phase1.ogg`
  (FluidSynth → `master()` → Opus; see `Audio/render_report.json`)
- `Analysis/grid_visualization.txt` · `grid_visualization_phase1.txt` ·
  `summary.json` · `verify.json`
- `compose.py` · `verify.py` · `render_master.py`

Post-master loudness target `target_for_style("reggae")` applied to all three
renders (values in `Audio/render_report.json`).

---

## 8. What changed vs. last night (338, method 070 CML-C)

- **Method**: group-theoretic **rhythmic tiling canon** (exact `A ⊕ B = Z_72`,
  verified aperiodic) instead of a spatiotemporal chaos lattice.
- **Realization**: routed through the **shared spine** `realize_spine.realize`
  (`variation="style"`, `method_id=111`) — no bespoke snap/grid code.
- **Harmoniser**: `functional` (harmony-first) instead of `satb` (lead-first),
  so the harmony is plan-derived (sustained triad) rather than melody-derived.
- **Style/colour**: reggae one-drop drums + Rhodes/trumpet/guitar palette in a
  minor-key aeolian vamp, vs. a major-key flute/strings hybrid.

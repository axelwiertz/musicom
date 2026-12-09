# 334-rock-braid-group — Nightly Composition Report

**Job:** composition (ID `1fc3fd65d359`) · **Date:** 2026-12-09 · **Seed:** `2026120923`

---

## 1. Selection

| | |
|---|---|
| **Style** | Rock |
| **Method** | **129 — Artin Braid Group Composition (ABGC)** · **Layer: concrete** (Rules-Based, non-abelian group theory) |
| **Form** | verse-chorus → Intro(4) · Verse(8) · Chorus(8) · Verse2(8) · Chorus2(8) · Outro(4) = **40 bars** |
| **Harmoniser** | **chordarp** (template source; method 129 has no harmonic phase-1 profile → method-source dropped, template drawn) · `compose_order = harmony-first` |
| **Key / meter / tempo** | A major (ionian) · 4/4 · 120 BPM · 480 TPB · BAR = 1920 |

**Why this differs from last night:** last night (332) exercised 112 Costas-Array
(combinatorial pitch-permutation) over Ambient with the *functional* harmoniser.
Tonight exercises 129 Braid-Group (non-abelian *strand* permutation, Stimmtausch)
over Rock with the *chordarp* harmoniser — a distinct Rules-Based geometry and a
distinct harmony texture.

---

## 2. Method interpretation (129 → engine)

The 3 pitch-carrying strands (**Lead** = distortion gtr, **Gtr2** = overdrive,
**Keys** = electric piano) are the 3 strands of the braid group
B₃ = ⟨σ₁, σ₂ | σ₁σ₂σ₁ = σ₂σ₁σ₂⟩.

- **Pitch follows position, identity follows strand.** Each strand has a fixed
  register *position* (0=top `76–88`, 1=mid `64–76`, 2=low `52–64`). Each bar's
  chord supplies a 3-note ladder (5th/top, 3rd/mid, root/low). A syllable σᵢ
  swaps the positions of two adjacent strands = **Stimmtausch** (voice
  exchange). Every vertical slice is therefore a complete sonority; the pc-set
  cycles through its three registrations.
- **Writhe = tension.** Σ(crossing sign) drives the velocity curve. Total
  writhe this piece = **7** (4 accumulated on the verse/chorus random walk +
  3 from the outro Δ₃ half-twist).
- **Δ₃ = cadential reversal cascade.** The outro (bars 36–38) applies
  σ₁σ₂σ₁ = Δ₃, which reverses the strand order `[a,b,c] → [c,b,a]`
  (verified in-code: `Δ₃([0,1,2]) == [2,1,0]`), closing the braid back on the
  tonic I chord at bar 39.

**Braid word** (per bar, `(generator, sign)`; `None` = identity/hold): 4
identity bars (intro) → 32 random σ₁/σ₂ crossings → Δ₃ (σ₁ σ₂ σ₁) → hold.

---

## 3. Harmony (chordarp plan, A major)

I–V–vi–IV tiled over all bars, **forced V → I cadence** on the last two bars:

```
I V vi IV | I V vi IV | … | I V vi IV | V  I
(A  E  F#m  D …)                        E  A
```

- degree → (root_midi, quality): `I(57,maj) V(64,maj) vi(66,min) IV(62,maj)`.
- Chord tones per bar drive the braid ladder, the bass roots/fifths, and the
  chordarp-voiced Harmony pad.

---

## 4. Voices (registry source of truth)

| Voice | Instrument | GM program | channel | Role |
|---|---|---|---|---|
| Lead | Distortion Guitar | 30 | 0 | braid strand 0 (top) |
| Gtr2 | Overdriven Guitar | 29 | 1 | braid strand 1 (mid) |
| Keys | Electric Piano 2 | 5 | 2 | braid strand 2 (low) |
| Harmony | String Ensemble | 49 | 3 | chordarp-voiced pad |
| Bass | Pick Bass | 34 | 4 | driving 8th rock line |
| Drums | Drum Kit | 0 (perc) | **9** | rock backbeat |

Drums on **channel 9** (GM percussion) — fixed from a first pass that placed
them on ch 5 (would have rendered as pitched piano). Rock backbeat: kick 1&3,
snare 2&4, 8th hi-hats, crash fill at section ends; hats-only intro.

---

## 5. Two-phase architecture

- **Phase 1 (raw):** single `RawBraid` voice = the top-strand pitch walk, 4
  notes/bar with off-grid onset jitter (±30 ticks) + writhe-scaled float pitch.
  No harmony, no rules. → `-phase1.mid`.
- **Phase 2 (rules):** 3 braid strands + chordarp Harmony + Bass + Drums;
  chord-tone snap, 8th-grid snap, register enforcement, terminal landmarks.
  Dual-version export → `-perfect.mid` + `-humanized.mid`.

---

## 6. Grid audit (pre-humanization, perfect layer)

| Voice | off-8th | off-16th |
|---|---|---|
| Lead | 0 | 0 |
| Gtr2 | 0 | 0 |
| Keys | 0 | 0 |
| Harmony | 0 | 0 |
| Bass | 0 | 0 |

**Perfect layer: 0 off-grid (8th AND 16th), 1201 pitched onsets.**
Humanized twin: **1149/1201** off-8th (proves the humanizer ran — see §8).

---

## 7. Harmony audit (tiered pitch discipline, `workflows.pitch_audit.audit_voice`)

| Voice | audible | strong_ok | weak_in_scale | untagged_out | non_resolving | strong_viol | VERDICT |
|---|---|---|---|---|---|---|---|
| Lead | 160 | 80 | 80 | 0 | 0 | 0 | PASS |
| Gtr2 | 160 | 80 | 80 | 0 | 0 | 0 | PASS |
| Keys | 160 | 80 | 80 | 0 | 0 | 0 | PASS |
| Harmony | 401 | 159 | 242 | 0 | 0 | 0 | PASS |
| Bass | 320 | 80 | 240 | 0 | 0 | 0 | PASS |

**0 untagged out-of-scale, 0 non-resolving ornaments, 0 strong violations** on
every pitched voice. All material is diatonic chord-tone (the braid trades
*registrations* of a chord, never leaves the pc-set).

---

## 8. Humanization + dual version (always-on, seeded)

- **Seed:** `94436` (md5 of style+key+bpm+bars+project → mod 100000). Per-voice
  child seed = `seed*101 + row`.
- **DNA / stats** (mean/max absolute onset shift in ticks; mean velocity delta):

| Voice | mean shift | max shift | mean vel Δ |
|---|---|---|---|
| Lead | 5.56 | 16 | 4.69 |
| Gtr2 | 5.98 | 19 | 5.41 |
| Keys | 4.89 | 15 | 3.60 |
| Harmony | 6.40 | 20 | 4.60 |
| Bass | 7.93 | 19 | 2.97 |
| Drums | **1.30** | **6** | 3.19 |

Rhythm-section honesty: drums anchor the grid (1.3 tick mean shift), bass lays
back (+8 ms → 7.9 ticks). Melodic voices sit in between. All profiles within
the style-derived bounds (`rock` in `STYLE_HUMANIZE`).

---

## 9. Zero-drift

All three files read back with **1 unique track length** across note tracks
(all voices padded to the section spans via terminal landmark pitch-0 →
equal absolute length). `validate()` returned True for both phase 1 and phase 2.

---

## 10. Render + master (FluidSynth → `master()` → Opus)

Genre loudness target: **rock → −11 LUFS** (`target_for_style`). Ceiling −1 dBTP.

| Label | integrated LUFS | true-peak dBTP | duration | silence | OGG bytes |
|---|---|---|---|---|---|
| phase1 | −11.32 | −1.00 | 82.00 s | 41.0% | 735 997 |
| perfect | −11.03 | −1.00 | 84.19 s | 4.5% | 662 384 |
| humanized | −11.04 | −1.00 | 84.33 s | 4.8% | 675 463 |

- Silence ~4.5% on full-mix renders (healthy; drums + braid chug keep the field
  dense). Phase-1 at 41% is expected — it is a *solo* top-strand line by design.
- All integrated LUFS within ±0.32 of the −11 target; true peak at the −1.0
  ceiling exactly (limiter engaged, not over).

---

## 11. Files

| File | Size |
|---|---|
| `MIDI/…-phase1.mid` | 1 654 B |
| `MIDI/…-perfect.mid` | 13 762 B |
| `MIDI/…-humanized.mid` | 13 606 B |
| `Audio/…-phase1.ogg` | 735 997 B |
| `Audio/…-perfect.ogg` | 662 384 B |
| `Audio/…-humanized.ogg` | 675 463 B |
| provenance sidecars (per `.mid`) + `Analysis/summary.json`, `grid_visualization*.txt`, `render_report.json`, `verify_report.json` | — |

---

## 12. Fixes applied this pass

1. **Drums → channel 9.** First pass assigned drums to channel 5 (the generic
   6-voice channel list), which would render kick/snare/hat as pitched piano
   notes. Fixed to ch 9 (GM percussion map), re-verified.
2. **Writhe bookkeeping.** The outro Δ₃ (3 over-crossings, +3 writhe) was
   excluded from the reported total; corrected so the tension curve reads the
   true total **writhe = 7**.

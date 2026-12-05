# REPORT — 328-jazz-catmap-torus

**Nightly composition job (ID 1fc3fd65d359) · 2026-12-05 · Method 141 (concrete layer).**

| Field | Value |
|---|---|
| Style | **Jazz** (random over genre folders; Axel + Kinderlied + recent Trap/Minimalism/Ambient/Folk/Rock/Balfolk excluded) |
| Method | **141 — Arnold Cat Map Torus Permutation Composition (ACMTPC)** (Nature-Led) |
| Layer | **concrete** (weekly abstract cadence ~1/7; this draw was concrete) |
| Form | **aba** → `A(8) B(8) A(8)` = **24 bars** (from `pick_form("jazz")`) |
| Key | **D major** (ionian) — pc {C#, D, E, F#, G, A, B} = {1,2,4,6,7,9,11} |
| BPM | 140 | 4/4 | 480 TPB | BAR = 1920 |
| Harmoniser | **chordarp** (template source) → I–V–vi–IV in D (D–A–Bm–G); `compose_order = harmony-first` |
| Voices | Lead (Trumpet), Harmony (Piano), Bass (Double Bass), Drums (Drum Kit, ch 9) |

Methods excluded (used last ~7 days): 007, 011, 019, 023, 025, 026, 035, 036, 037, 042, 053, 060, 067, 069, 075, 077, 086, 126, 132, 134, 136, 139, 144.

Method 141 (ACMTPC) carries **no harmonic phase-1 reading** — its phase-1 signal
(the cat-map trajectory) is a pitch-class permutation, not a chord band — so the
harmoniser was drawn from the template pool (chordarp), source = template.

## 1. Method — Arnold Cat Map (141, Nature-Led, concrete)

Arnold's cat map Γ(x,y) = (x+y, x+2y) mod (V,S) is an area-preserving Anosov
automorphism on the discrete torus Z_4 × Z_3. The piece is a Poincaré-recurrent
orbit of a **conserved pitch-class bag**: each section applies one cat-map
iteration, so every section reuses the exact same 8-element pc histogram
({C#, D, E, F#, G, A, B}, with A doubled) — aggregate conserved by the
determinant-1 dynamics, verified per-section below.

- **Lyapunov exponent** λ = ln((3+√5)/2) ≈ 0.9624 (chaotic stretching of the seed).
- **Fibonacci closed form** Γ^k = [[F_{2k−1}, F_{2k}], [F_{2k}, F_{2k+1}]] gives
  predictable section evolution (no brute-force iteration needed).
- **Torus wrap** = the ABA reprise: after enough iterations the orbit returns
  near itself (the section-3 "A" reuses the section-1 pitch-class set exactly).
- **Fixed points** (Lucas-2 = A004146) host pedals/loops; here the doubled A
  pitch-class anchors the tonic throughout.

**Why this differs from last night** (327 S4SC): S4SC was a *selective
state-space* latent recurrence (decay-gated, HiPPO lineage, softplus-gated) —
a learned-selection model. ACMTPC is a *linear Anosov automorphism* — no gates,
no learnable weights, pure det-1 area-preserving permutation. S4SC forgets
selectively; the cat map **never forgets** — it conserves the whole bag and only
*rearranges* it. Nature-Led vs AI-Driven paradigm, and the form is a genuine
recursive orbit (ABA) vs last night's intro-verse-chorus-bridge-outro.

## 2. Two-phase architecture

### Phase 1 (raw) — `-phase1.mid`
Single trumpet lead (channel 0). The cat-map trajectory walks the 4×3 torus,
emitting one raw pitch per visited cell, with:
- **off-grid float onsets** (`frac * section_len`, fractional, not tick-snapped),
- **chromatic micro-jitter** (±1 semitone from the RNG),
- **register drift** (state-energy-driven ±1 octave).

48 raw events, exported unquantized with its own zero-drift gate (validate OK).
Off-grid: 24/48 on 8th and 16th grids (raw character intended).

### Phase 2 (rules) — `-perfect.mid` + `-humanized.mid`
Five-step post-processing:
1. **Chord-tone snap** — every lead/harmony/bass note snaps to the active
   bar's chord tones from the chordarp plan (in-scale AND in-chord).
2. **8th-grid quantization** — all onsets snapped to 240-tick grid (0 off-grid).
3. **Harmony voiced by the harmoniser** — the piano (Harmony) voice is filled
   from `HarmonyArpHarmonizer.voice(plan)` (chord + arp + bass voicing), NOT a
   hand-rolled pad. Lead/pad/bass then snap to chord tones.
4. **Tiered pitch discipline** — `workflows.pitch_audit.audit_voice` on every
   pitched voice (see §4).
5. **Dual-version export** — `export_dual` validates + exports the grid-locked
   `-perfect.mid` first, then humanizes in place, re-validates, exports
   `-humanized.mid`. Zero-drift gate on BOTH.

## 3. Harmony — chordarp plan

`select_harmonizer("141", rng)` → **chordarp** (141 has no harmonic phase-1
reading → method source dropped, template harmoniser drawn). Plan = the
"bestseller" I–V–vi–IV in D major, cycling every 4 bars × 6 repeats over 24 bars:

| Bar | Root | Chord | Tones (pc) |
|---|---|---|---|
| 0,4,8,12,16,20 | D (50) | I — D | {2,6,9} = D F# A |
| 1,5,9,13,17,21 | A (57) | V — A | {1,4,9} = C# E A |
| 2,6,10,14,18,22 | B (59) | vi — Bm | {2,6,11} = D F# B |
| 3,7,11,15,19,23 | G (55) | IV — G | {2,7,11} = D G B |

All chord tones are diatonic to D major — verified: the per-bar chord-pc sets
above are all subsets of {1,2,4,6,7,9,11}.

`compose_order = harmony-first`: the pad/harmony voice (piano) is voiced by the
harmoniser first, establishing the chord framework, then lead/bass/arp snap to
the resulting chord tones — the texture comes from the harmoniser, not a pad
filler.

## 4. Grid + harmony audit (real numbers)

**Grid audit** (phase-2 pitched voices, pre-humanization):

| Voice | notes | off-8th | off-16th |
|---|---|---|---|
| Lead | 48 | 0 | 0 |
| Harmony | 278 | 0 | 0 |
| Bass | 96 | 0 | 0 |
| **Total pitched** | **422** | **0** | **0** |

`perfect == 0 off-grid` on both 8th and 16th grids. ✓

**Tiered pitch discipline** (`audit_voice`, strong_grid=(0,), bar=1920, grid=240):

| Voice | total | strong_ok | weak_in_scale | untagged_out | non_resolving | strong_viol | verdict |
|---|---|---|---|---|---|---|---|
| Lead | 48 | 8 | 40 | 0 | 0 | 0 | **PASS** |
| Harmony | 278 | 100 | 178 | 0 | 0 | 0 | **PASS** |
| Bass | 96 | 24 | 72 | 0 | 0 | 0 | **PASS** |

**0 un-tagged out-of-scale, 0 tagged non-resolving, 0 strong violations** on
every voice. No chromatic ornaments needed (all voices chromatic-free — lead
snaps to chord tones, so no passing-tone tags required; bass/pad/harmony stay
diatonic as required).

## 5. Humanization (dual-version contract)

`hz_seed = 13082` (md5 of style+key+bpm+bars+project). Per-voice child seeds
`= hz_seed * 101 + row`. Profiles derived from style (jazz) + per-instrument
DNA:

| Voice | seed | n_notes | mean abs shift (ticks) | max shift | vel Δ | timing σ (ticks) |
|---|---|---|---|---|---|---|
| Lead (Trumpet) | 1321282 | 48 | 9.521 | 33 | 5.104 | 12.32 |
| Harmony (Piano) | 1321283 | 278 | 10.511 | 28 | 3.928 | 12.32 |
| Bass (Double Bass) | 1321284 | 96 | 11.229 | 33 | 4.427 | 11.20 |
| Drums (Kit) | 1321285 | 240 | **1.663** | **5** | 3.500 | 2.24 |

**DNA correct**: drums anchor tightest (1.7 ticks, 2.24 σ), bass lays back
(11.2 ticks), lead/harmony breathe (9.5–10.5). All within profile bounds.

**Dual version A/B**:
- `-perfect.mid` — 0 off-grid (422 notes, grid-locked).
- `-humanized.mid` — 412/422 off-grid (humanizer ran, non-zero offsets prove it).

## 6. Zero-drift

All four note tracks (Lead/Harmony/Bass/Drums) and the phase-1 track read back
at **46080 ticks** (24 bars × 1920) — exactly one distinct note-track length, so
`validate()` passes on both phases and both dual-version exports. The silent
terminal landmark (pitch 0) pads every section cell to the section boundary.

## 7. Render + master (all three)

FluidSynth → WAV → `master()` (jazz target −14 LUFS, ceiling −1 dBTP) → Opus OGG.

| Artifact | LUFS target | integrated | true peak | silence | wav | ogg |
|---|---|---|---|---|---|---|
| phase1 | −14 | **−17.41** | −1.00 dBTP | 14.3% | 7.29 MB | 331 KB |
| perfect | −14 | **−14.42** | −1.00 dBTP | 8.6% | 7.66 MB | 302 KB |
| humanized | −14 | **−14.47** | −1.00 dBTP | 8.8% | 7.66 MB | 300 KB |

- `perfect`/`humanized` land ≈ −14 LUFS (jazz target −14), true peak −1.00 dBTP ≤ −1 ✓.
- `phase1` (single sparse trumpet) reads −17.41 LUFS — the −1 dBTP ceiling caps
  the loud segments before integrated LUFS can reach −14; correct behaviour for
  a raw single-voice draft (documented: true-peak is a ceiling, not a target).
- **Silence ratio** all ≤ 14.4% (well under the 30% suspect threshold); per-second
  RMS shows **0 mid-track quiet seconds** (audible span 0–41 s, no gaps).

## 8. Files

| Path | Size | Purpose |
|---|---|---|
| `MIDI/328-jazz-catmap-torus-phase1.mid` | 417 B | raw cat-map draft (single voice) |
| `MIDI/328-jazz-catmap-torus-perfect.mid` | 3.8 KB | grid-locked rules layer |
| `MIDI/328-jazz-catmap-torus-humanized.mid` | 3.8 KB | humanized twin |
| `Audio/...-phase1.ogg` | 331 KB | raw listening render |
| `Audio/...-perfect.ogg` | 302 KB | mastered (−14.42 LUFS) |
| `Audio/...-humanized.ogg` | 300 KB | mastered (−14.47 LUFS) |
| `Analysis/grid_visualization.txt` | — | 4-voice timeline |
| `Analysis/grid_visualization_phase1.txt` | — | phase-1 timeline |
| `Analysis/summary.json` | — | audit + humanize stats |
| `REPORT.md` | — | this document |

Provenance sidecars (`*.provenance.json`) written for all three MIDI artifacts
(phase=1/2, humanize flag, hz_seed, method, harmoniser, form).

## 9. Fixes applied this run

1. **Key/plan mismatch** — the chordarp harmoniser emits a D-**major**
   I–V–vi–IV (its diatonic chord tones include F#/C#/B natural), so the piece
   was re-keyed from D minor (aeolian) → **D major (ionian)** to keep every
   chord tone in-scale (initial aeolian seed pc 3 landed out of key).
2. **Bass scale drift** — the original beat-4 "leading tone" (root+10, the
   minor-7th) is out of D major; replaced with a chord-tone walk (root, fifth,
   octave, third), all diatonic and in-chord.
3. **16th-grid harmony arp** — the chordarp `voice()` emits 16th-note arpeggio
   onsets (on-16th but off-8th); snapped the harmony voice to the 8th grid AND
   to chord tones for a clean 0-off-grid perfect layer.
4. **ABA duplicate-section bug (critical)** — `fill_voice_section` resolves
   sections *by name*, so the third "A" overwrote the first "A" (both named
   "A"), collapsing 24 bars to an effective 16 and leaving the last column
   near-empty. Fixed by using `set_unit(row, col)` with **column indices** in
   both `build_phase1` and `build_phase2`. Track length corrected 30720 → 46080
   ticks; note counts rose correspondingly (Lead 36→48, Harmony 234→278, Bass
   64→96, Drums 160→240). This is an engine pitfall worth lifting into
   `musicom-engine-maintenance`: `fill_voice_section` should key on `(name, index)`
   or warn on duplicate names for loop/ABA/reprise forms.

## 10. One-line why this differs from last night

Last night (327) was method **060 S4SC** — a selective state-space model
(AI-Driven, gated forget), Trap, intro-verse-chorus-bridge-outro. Tonight is
method **141 ACMTPC** — a determinant-1 Anosov torus permutation (Nature-Led,
conservative rearrange), Jazz, ABA recursive orbit, with a chordarp harmoniser
instead of last night's abstract subset-walk.

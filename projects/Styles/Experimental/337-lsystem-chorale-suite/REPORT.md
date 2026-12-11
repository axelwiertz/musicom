# 337-lsystem-chorale-suite — Rework Report

Nightly rework job — 2026-12-11.

## Source

- **Chosen**: `Experimental/068-lsystem-chorale` (Method 019 L-System, A minor).
- **Genre**: Experimental.

## Audit result

| # | Standard | Result |
|---|----------|--------|
| 1 | Engine (UnitMatrixComposer) | PASS |
| 2 | Zero-drift (all voice tracks equal length) | PASS (4 tracks × 15360) |
| 3 | Rhythm-grid sync (onsets = 120/240) | PASS (off-grid = 0) |
| 4 | ≥4 voice tracks | PASS (SATB, 4 tracks) |
| 5 | Two-phase artifacts (.mid + -phase1.mid) | PASS |
| 6 | provenance.json + index.html | **PARTIAL** — provenance OK, `index.html` missing |

**Decision: EXTENSION** (not from-scratch redesign). Every *musical* standard
passed; the sole gap was a missing `index.html` dashboard sidecar (a
non-musical deliverable that is recreated fresh in any new project). The
compliant L-system material is reused as the DNA seed rather than discarded.

## Source identity (preserved)

- Fibonacci-word L-system: axiom `A`, rules `{A: AB, B: A}`, 6 iterations →
  word `ABAABABAABAABABAABABA` (21 symbols, self-similar fractal).
- Symbol semantics: `A` → pitch +2 semitones / quarter; `B` → −2 / eighth.
- A natural minor (aeolian), 76 BPM, 4/4, SATB block chorale.
- Original harmony: i – VI – v – i (Am – F – Em – Am), 4 sections × 2 bars.

## What changed (longer + more varied)

- **Form**: 4 → **8 sections** × 2 bars = **16 bars** (source was 8 bars).
- **Instrumentation**: SATB + a light ch9 percussion layer (kick/claves) for
  structural punctuation — 5 voices vs source's 4.
- **Harmony**: per-section harmonic regions (16-bar progressional arc), never
  collapsing to tonic:
  `Intro i·i → VerseA i·v → VerseB iv·i → Chorus III·VI → Bridge VI·iv →
   Dev ii°·v → Chorus2 III·VII → Coda v·i`.
- Chord *quality* derived per bar from its scale degree (dim ii° gets +6
  fifth via `QUALITY_IV`, never a hardcoded `+7`).

## Variation techniques (7 across the piece)

| Section | Technique |
|---------|-----------|
| Intro   | statement (identity motif, Fibonacci symbol walk A:+2 / B:−2) |
| VerseA  | statement continuation |
| VerseB  | **pitch INVERSION** (A:−2 / B:+2, contour mirror) |
| Chorus  | **register TRANSPOSE +12** (tessitura lift) |
| Bridge  | **RETROGRADE** (Fibonacci word reversed) |
| Dev     | **DIMINUTION** (durations halved) + 8th-note alto/tenor density pulse |
| Chorus2 | **AUGMENTATION** (durations doubled) + **+7 voicing shift** |
| Coda    | **register −12 + sparse whole/half-note texture** (decay) |
| (all)   | bass root→fifth half-note countermotion |

## Two-phase architecture

- **Phase 1** (`-phase1.mid`): raw Fibonacci-word chromatic walk, off-grid
  jittered onsets, unquantized pitch, single voice. Includes the expected
  non-diatonic leak from a chromatic +2/−2 walk at scale degrees B/E.
- **Phase 2** (`-perfect.mid` + `-humanized.mid`): per-bar chord-tone
  quantization (`floor t//BAR`), rhythm-grid snap to 120/240, register
  enforcement, dedup, then `export_dual` humanization (classical profile).

## Dual-version (perfect + humanized)

Both phase-2 layers exported via `workflows.humanize.export_dual`.
Humanize seed derived from the project name (md5). Humanization stats
(mean/max abs onset shift in ticks, mean |velocity| delta, per voice):

- Soprano: 3.962 / 14 / 5.308
- Alto:    2.600 / 8  / 3.433
- Tenor:   2.634 / 7  / 5.134
- Bass:    5.700 / 11 / 4.733
- Drums:   0.714 / 2  / 2.929

## Verification (read-only mido + numpy)

| Artifact | size | voices | zero-drift | off-grid | scale viol | chord viol |
|----------|------|--------|------------|----------|-----------|-----------|
| phase1    | 709 B  | 1 | OK (30720) | 79 (raw) | 27 (raw) | 57 (raw) |
| perfect   | 1866 B | 5 | OK (30720) | **0** | **0** | **0** |
| humanized | 1806 B | 5 | OK (30720) | 143 (jitter) | **0** | 4 (boundary) |

- `perfect` off-grid = 0, scale = 0, chord = 0 → compositional truth clean.
- `humanized` off-grid = 143 > 0 → humanization jitter ran.
- The 4 humanized "chord violations" are **boundary artifacts**: humanizer
  does NOT change pitch (scale = 0 confirms), but 4 onset ticks jitter to
  within ~30 ticks of a bar boundary, so `floor(t//BAR)` attributes the same
  pitch to the neighbouring bar whose chord differs. All 4 sit at
  onset % 1920 ∈ {1912…1919}. Not a real harmonic error.

Audio renders + LUFS/silence numbers are recorded in the audio provenance
sidecars and reported in the delivery summary.

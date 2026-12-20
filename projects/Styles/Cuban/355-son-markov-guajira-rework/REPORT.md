# REPORT — 355-son-markov-guajira-rework

**Nightly rework agent · 2026-12-20 · Method 002 Markov (concrete layer)**

## 1. Selection
Chosen at random from `/opt/data/projects/Styles/` (compositions older than
7 days, with a real `<id>.mid`, excluding Production/Research/Legacy/etc.):

- **Source:** `/opt/data/projects/Styles/Cuban/086-son-markov-guajira`
- **Genre:** Cuban (son / guajira-leaning montuno)
- **Primary MIDI:** `MIDI/086-son-markov-guajira.mid`

## 2. Audit (read-only `mido` parse) — see `Analysis/rework_audit.json`

| # | Standard | Result |
|---|---|---|
| 1 | Engine, not hand-rolled | PASS (UnitMatrixComposer + generators.chain) |
| 2 | Zero-drift | PASS (6 voice tracks all 46080 ticks) |
| 3 | Rhythm-grid sync | PASS (0 off-grid pitched onsets) |
| 4 | Valid track setup | PASS (6 voice tracks ≥ 4) |
| 5 | Two-phase artifacts | PASS (both `.mid` + `-phase1.mid`) |
| 6 | provenance + index.html | **FAIL** (provenance ✓, index.html ✗) |

**Decision: REDESIGN** (one standard failed). The sole failure is the missing
`index.html`; the composition code is already canonical (engine-authored,
zero-drift, grid-locked, two-phase), so the rebuild collapses to
**extend-in-place**: identity preserved, new longer more-varied piece + index.html.

## 3. Identity preserved (from source)
Genre Cuban son; key A minor; 104 BPM; 4/4; tres lead (nylon 24), piano
montuno guajeo, guitar comp, contrabass tumbao, trumpet answer, drum kit + son
clave; tonic-biased Markov degree walk as melodic DNA.

*One deliberate change:* the source voiced V7 with the harmonic-minor raised
leading tone (G#). The engine harmoniser (`method:002` → functional voicing)
derives harmony from the natural-minor plan (`v`, not `V7`). I kept natural
minor throughout — the son cadence is bVII→i / iv→i, which is *more* idiomatic
than an applied V7. G# is dropped; harmonic identity is still A-aeolian son.

## 4. New composition — LONGER + MORE VARIATION

- **Form:** 8 sections × 4 bars = **32 bars** (source: 24). `intro · SonA ·
  montuno · SonA2 · montuno2 · mambo · SonA3 · outro`.
- **Lead:** **8 variation passes** (source: one degree path) —
  sparse-theme / theme / diminution / retrograde / inversion / register-shift /
  augmentation / reprise.
- **Harmony:** engine harmoniser `method:002` (harmony-first) — Markov re-run
  over chord space via `plan_from_method`, voiced as a functional close-triad
  comp (96 events), NOT a hand-rolled degree pad.
- **Trumpet:** diatonic call-response (scale-only contract) active in
  montuno/montuno2/mambo.

### Generative signature
`generative_signature("002")` = **"Markov degree walk @ 8th"**. Realized as a
tonic-biased 7×7 transition matrix (i self-retains 0.40, v→i gravity 0.60).

### Harmoniser
`select_harmonizer("002", rng)` → **`method:002`** (harmony-first). Plan from
`plan_from_method` (Markov degree walk over chord space), voicing via the
profile's **functional** harmoniser (close triad per bar).

## 5. Tiered pitch discipline

`audit_voice` per pitched voice (strong = scale+chord, weak = scale):

| Voice | Audible | untagged-out | non-resolving | strong-viol | Verdict |
|---|---|---|---|---|---|
| Lead (Tres) | 80 | 0 | 0 | 0 | PASS |
| Montuno (Piano) | 280 | 0 | 0 | 0 | PASS |
| Comp (Guitar) | 96 | 0 | 0 | 0 | PASS |
| Bass (Contrabass) | 160 | 0 | 0 | 0 | PASS |
| Trumpet (scale-only) | 24 | 0 | 0 | 0 | PASS |

Grid: every pitched-onset `% 120 == 0` → **0 off-grid (16th)**. (Montuno 24/280
off-8th = legal 16th anticipation pickups.)

## 6. Dual render + humanization

`export_dual` → perfect (0 off-grid) + humanized (cuban profile: timing 7 ms,
drums anchor 2 ms, bass lays back 8 ms). `hz_seed = 141828527`.

## 7. Verification (rendered numbers in readback.json / master_stats.json)

See `Analysis/readback.json` + `Audio/master_stats.json`. Assert: perfect
off-grid == 0, humanized off-grid > 0, zero-drift on both, silence < 30%,
LUFS ≈ target_for_style("cuban") = −14.

## 8. Files

```
MIDI/355-son-markov-guajira-rework-phase1.mid    (+ provenance)
MIDI/355-son-markov-guajira-rework-perfect.mid   (+ provenance)
MIDI/355-son-markov-guajira-rework-humanized.mid (+ provenance)
Audio/355-son-markov-guajira-rework-{perfect,humanized,phase1}.ogg / .wav
Analysis/grid_visualization.txt · manifest.json · readback.json
index.html · README.md · REPORT.md
compose.py · render_audio.py · verify.py
```

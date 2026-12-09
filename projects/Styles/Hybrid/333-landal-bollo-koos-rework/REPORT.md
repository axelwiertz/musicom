# 333 — Landal Bollo & Koos: Folk × Minidisco Hybrid (Rework)

## Concept
Dutch Children / Minidisco-Folk hybrid. Bb major, 110 BPM, 4/4. Grows the
16-bar source `018-landal-bollo-koos-hybrid` into a **32-bar, 8-section**
piece with six documented variation techniques. Folk "forest" foundation
(acoustic guitar + walking bass + flute) welded to "Roompot/Koos" minidisco
energy (four-on-floor kick, clap 2&4, anthemic synth hook).

## Source identity (preserved)
- Key **Bb major**, 110 BPM.
- **Polo Beer motif** 1-3-5-4-2 (scale degrees) → seeded random-walk seed.
- **Root-fifth walking bass** (Bb-F).
- **Euclidean kick + clap on 2 & 4**.
- **Anthemic synth hook**.

## Audit result (source 018)
4 of 6 standards failed → **redesign required**:
1. ❌ not authored via `UnitMatrixComposer` (hand-rolled `sys.path.insert('/root/musicom')` + music21)
2. ✅ zero-drift (5 tracks, 30720 ticks)
3. ❌ 16 off-grid guitar onsets
4. ✅ ≥4 tracks (5 voices)
5. ❌ no `-phase1.mid`
6. ❌ no `provenance.json`

Decision: rebuild from scratch through the engine, keep only the identity.

## Form (32 bars, 8 sections)
| Section | Bars | Harmony (1/bar) | Variation / role |
|---|---|---|---|
| Intro | 0-3 | I I I I | sparse forest, pad+bass+hats |
| FolkA | 4-7 | I IV V I | Polo Beer motif (flute) |
| FolkA2 | 8-11 | IV ii V I | **transposition +2°** + **register shift +12** |
| DiscoB | 12-15 | vi IV I V | synth hook, four-on-floor |
| DiscoB2 | 16-19 | I V vi IV | **inversion** of hook |
| Bridge | 20-23 | ii V iii vi | **mode/harmonic shift** + **16th-hat density rise** |
| HybridD | 24-27 | I vi IV V | both themes **woven** (V7 finale) |
| Outro | 28-31 | V V I I | **retrograde** motif, cadence |

## Variation techniques (6)
1. **Transposition** — FolkA2 lead +2 scale degrees.
2. **Register shift** — FolkA2 lead +12 (octave) on top of transposition.
3. **Inversion** — DiscoB2 synth hook mirrored around its first note.
4. **Retrograde** — Outro reverses the section's melodic contour.
5. **Harmonic/mode shift** — Bridge ii-V-iii-vi reaches the relative-minor
   (vi) region; per-section midpoint roots vary (never all-degree-i).
6. **Density rise** — Bridge 16th hats; HybridD full six-voice texture.

## Two-phase architecture
- **Phase 1** (`-phase1.mid`): seeded random walk over scale degrees, jittered
  onsets (125 off-grid), single flute voice, unquantized. Raw algorithmic draft.
- **Phase 2** (`-perfect.mid`): rules post-process — per-bar chord-tone
  quantization (octave-independent pc snap), 16th-grid snap, dedup collided
  (start,pitch) keeping longest, register/range cull, voice-leading check
  (0 violations after seam-reset).

## Dual-version (always-on humanization)
- `-perfect.mid`: grid-locked compositional truth (0 off-grid).
- `-humanized.mid`: style-derived + per-instrument DNA jitter (seeded).
  `humanize_seed = 2702264955`; drums anchor (~2 ms), bass lays back (8 ms).

## Verification (real numbers)
| metric | phase1 | perfect | humanized |
|---|---|---|---|
| tracks | 1 | 6 | 6 |
| zero-drift | ✅ 61440 | ✅ 61440×6 | ✅ 61440×6 |
| off-grid pitched | 125 (raw) | **0** | 708 (>0 = jitter ran) |
| scale violations | 0 | **0** | 0 |
| chord violations | 74 (raw) | **0** | 27 (bar-boundary jitter bleed) |
| voice-leading (>12 semitones, intra-section) | — | 0 | — |

## Files
- `MIDI/333-landal-bollo-koos-rework-phase1.mid`
- `MIDI/333-landal-bollo-koos-rework-perfect.mid`
- `MIDI/333-landal-bollo-koos-rework-humanized.mid`
- `Audio/333-landal-bollo-koos-rework-perfect.ogg`
- `Audio/333-landal-bollo-koos-rework-humanized.ogg`
- `Analysis/grid_visualization.txt`, `Analysis/rework_audit.json`,
  `Analysis/compose_summary.json`

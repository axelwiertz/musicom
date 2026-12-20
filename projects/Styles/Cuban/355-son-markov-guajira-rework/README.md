# 355-son-markov-guajira-rework

Cuban son (guajira-leaning montuno) — **Method 002 Markov Probabilistic
Transitions**, two-phase architecture, dual-version render. Rework of
`086-son-markov-guajira`.

## Audited source
`086-son-markov-guajira` — engine-compliant, zero-drift clean, grid-locked,
two-phase. **Only failure: `index.html` missing** → `redesign_required` flagged,
but code already canonical, so rebuild == extend-in-place (identity preserved).

## Concept
A-minor Cuban son. Tonic-biased Markov degree walk drives the tres lead, now
spread over **8 lead variation passes**. Contrabass tumbao, piano montuno
guajeo, engine-harmonised guitar comp, 3-2 son clave + drum kit, trumpet
call-response in the montuno/mambo. 104 BPM, 4/4.

## Key & Tempo
- Key: A minor (aeolian) — son cadences via bVII→i and iv→i (no raised leading tone; idiomatic)
- Tempo: 104 BPM · Meter 4/4 · 480 TPB

## Form (32 bars = 8 sections × 4 bars) — LONGER + MORE VARIATION
| Section | Bars | Lead op |
|---|---|---|
| Intro | 0–3 | sparse-theme |
| SonA | 4–7 | theme |
| Montuno | 8–11 | diminution (2×) |
| SonA2 | 12–15 | retrograde |
| Montuno2 | 16–19 | inversion |
| Mambo | 20–23 | register-shift (+12) |
| SonA3 | 24–27 | augmentation (½ speed) |
| Outro | 28–31 | theme-reprise |

## Voices
| Voice | Instrument | Program | Channel |
|---|---|---|---|
| Lead | Tres (nylon-guitar stand-in) | 24 | 0 |
| Montuno | Piano | 1 | 1 |
| Comp | Steel Acoustic Guitar | 25 | 2 |
| Bass | Contrabass | 43 | 3 |
| Trumpet | Trumpet | 56 | 4 |
| Drums | GM kit + woodblock son clave | — | 9 |

## Harmoniser
`method:002` (harmony-first) — the Markov method re-run over chord space
(`plan_from_method`) voices a functional close-triad pad per bar; minor-correct.

## Verification
- Grid: 0 off-grid (16th) for all pitched voices.
- Tiered harmony: 0 untagged-out-of-scale / 0 non-resolving / 0 strong-violations.
- Zero drift: all voice tracks equal length (validate() OK, both phases).
- Dual render: perfect (0 off-grid) + humanized (jitter > 0).

## Files
```
MIDI/355-son-markov-guajira-rework-phase1.mid
MIDI/355-son-markov-guajira-rework-perfect.mid
MIDI/355-son-markov-guajira-rework-humanized.mid
Audio/…-perfect.ogg / -humanized.ogg / -phase1.ogg
Analysis/grid_visualization.txt · manifest.json · readback.json
index.html · REPORT.md
```

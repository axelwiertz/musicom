# 323-folk-fhn-neural-spiking

**Folk via FitzHugh-Nagumo Neural Spiking (method 037).**

Nightly composition (2026-12-01) · two-phase architecture · strophic form,
D major, 108 BPM, 32 bars.

| | |
|---|---|
| Style | Folk |
| Method | 037 FHNS (concrete, Nature-Led) |
| Form | strophic (Verse ×4, 8 bars) |
| Key / tempo | D major (ionian) / 108 BPM |
| Harmoniser | chordarp (template → I–V–vi–IV) |
| Voices | Violin, Acoustic Guitar, Double Bass, Accordion, Drum Kit |

## Concept

A FitzHugh-Nagumo neuron fires — each spike is a fiddle note. The recovery
coupling `eps` sweeps across the verses (0.05 → 0.08 → 0.13 → 0.08), driving
the firing rate from sparse to dense and back: verse 1 is sparse, verse 3 is a
fast burst, verse 4 resolves. Spike reset voltage adds chromatic jitter in the
raw phase-1 draft, removed by the phase-2 chord snap.

## Files

- `MIDI/*-phase1.mid` — raw FHN spike draft (off-grid, chromatic)
- `MIDI/*-perfect.mid` — grid-locked phase-2 (5 voices, 0 off-grid)
- `MIDI/*-humanized.mid` — humanized twin
- `Audio/*.ogg` — mastered renders (perfect + humanized + phase1)
- `Analysis/` — grid visualizations, summary, verification
- `REPORT.md` — full record

See `REPORT.md` for the full selection, audits, and humanization stats.

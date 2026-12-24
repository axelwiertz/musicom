# 362-klezmer-pfvf-formants

**Genre:** Klezmer
**Method:** 027 — Parallel Filterbank Vowel Formations (PFVF) · concrete · Rules-Based
**Key:** Em (E Phrygian dominant / Ahava Rabboh)
**Tempo:** 121 BPM
**Form:** loop4 (4-bar loop)

## Concept

Klezmer study built around the **Ahava Rabboh mode** (Phrygian dominant: E F G# A B C D),
realised through Method 027 PFVF: four **vowel formants** (a/e/i/o) drive four bars of
the loop. Each vowel is a pitch-cluster region with its own register and "resonance"
(note density + velocity). A filter-sweep melody (clarinet) glides between formant
regions while accordion holds formant dyads/triads, acoustic bass walks root–fifth, and
violin adds accented rhythmic color.

## Voices

| Role | Instrument | GM Program | Channel |
|------|-----------|-----------|---------|
| lead | Clarinet | 71 | 0 |
| harmony | Accordion | 21 | 1 |
| bass | Acoustic Bass | 32 | 2 |
| rhythm | Violin | 40 | 3 |

## Progression (per bar)

`i — ♭VI — ♭VII — i` = `Em — C — D — Em`

## Files

- `MIDI/362-klezmer-pfvf-formants-{phase1,perfect,humanized}.mid`
- `Audio/362-klezmer-pfvf-formants-{phase1,perfect,humanized}.{wav,ogg}`
- `Analysis/grid_visualization.txt`, `Analysis/summary.json`, `Analysis/render_stats.json`
- `REPORT.md` (full record)

## Verification

- Grid: perfect = **0 off-grid** (0/90); humanized = all off-grid (humanizer ran)
- Harmony: **0 out-of-scale** (0/90) on both perfect + humanized
- Zero-drift: engine `validate()` = True on all three exports
- Mastered: −14.0 LUFS, true peak ≤ −1 dBTP

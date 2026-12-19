# 353-hiphop-ostinato-rework

HipHop · Method 015 Ostinato Constraint Writing · A natural minor · 92 BPM · aabbcc (24 bars)

Rework of `291-hiphop-ostinato-loop` (senior rework agent, 2026-12-19).
Source was engine-compliant (5/6 standards) — extension, not redesign. New:
longer form (16→24 bars), six lead variation passes (added inversion +
augmentation), a trumpet counterline (5th voice), and harmony voiced by the
engine harmoniser (chordarp) instead of a hand-rolled pad.

## Files

| Path | Purpose |
|---|---|
| `MIDI/*-phase1.mid` | raw generative draft (single-voice ostinato) |
| `MIDI/*-perfect.mid` | grid-locked concrete layer (0 off-grid) |
| `MIDI/*-humanized.mid` | style+instrument humanized |
| `Audio/*.ogg` | mastered Opus renders (Telegram) |
| `Audio/*.wav` | mastered PCM (render-from-MIDI) |
| `Analysis/grid_visualization.txt` | █/░ density timeline |
| `Analysis/manifest.json` | full params + audits |
| `index.html` | dashboard |

## Voices

Flute (lead variations) · Trumpet (counterline) · Synth Bass 1 (ostinato) ·
Rhodes (harmony pad) · Drum Kit (boom-bap).

## Regenerate

```bash
$MUSICOM_PYTHON compose.py        # MIDI (phase1/perfect/humanized)
$MUSICOM_PYTHON render_audio.py   # WAV + OGG (mastered)
$MUSICOM_PYTHON verify.py         # readback audits
```

# 339 — FHN Neural Spiking Rework

Rework of **055-neural-spiking-delay** (Experimental). Preserves the
FitzHugh-Nagumo neural-spiking identity (independent neuron per voice) while
fixing the audit defects: stale `ai.*` imports, 100% off-grid onsets, missing
phase-1 artifact, no drums.

- **Key:** E natural minor · **BPM:** 100 · **Method:** 037 FHNS
- **Form:** 24 bars / 8 sections (source 16 / 3)
- **Voices:** Lead (Flute), Tenor (Piano), Bass (Electric Bass), Pad (Strings),
  Drums (ch9)

## Files

| Path | Purpose |
|------|---------|
| `MIDI/*-phase1.mid` | raw FHN draft (single voice, pre-rules) |
| `MIDI/*-perfect.mid` | grid-locked phase-2 (compositional truth) |
| `MIDI/*-humanized.mid` | style+instrument humanized |
| `Audio/*.ogg` | mastering renders |
| `REPORT.md` | full audit + verification numbers |
| `Analysis/grid_visualization.txt` | timeline grid |

See `REPORT.md` for the audit detail, variation map, and verify numbers.

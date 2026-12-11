# 337-lsystem-chorale-suite

Engine extension of `068-lsystem-chorale` — a longer (16-bar), more varied
(7 techniques) rework of the Fibonacci-word L-system chorale.

- **Genre**: Experimental (Experimental chorale)
- **Method**: Method 019 L-System (Fibonacci word: axiom `A`, rules `{A:AB, B:A}`)
- **Key**: A natural minor (aeolian) · **Tempo**: 76 BPM · **Meter**: 4/4
- **Form**: 8 sections × 2 bars = 16 bars (Intro / VerseA / VerseB / Chorus /
  Bridge / Dev / Chorus2 / Coda)
- **Voices**: Soprano (Flute), Alto (Strings), Tenor (Strings), Bass, Drums (ch9)

## Files

```
MIDI/337-lsystem-chorale-suite-phase1.mid    raw generative draft (pre-rules)
MIDI/337-lsystem-chorale-suite-perfect.mid   phase-2 grid-perfect (truth)
MIDI/337-lsystem-chorale-suite-humanized.mid phase-2 humanized (classical)
Audio/*.wav  *.ogg                            mastered renders (perfect + humanized)
Analysis/grid_visualization.txt               rhythm DNA grid
```

## Harmony (per-bar degree map)

`i i | i v | iv i | III VI | VI iv | ii° v | III VII | v i`

## Variation techniques

inversion · retrograde · register transposition (+12 / +7 / −12) ·
diminution · augmentation · sparse texture · bass countermotion.

## Verification

zero-drift OK (5 voice tracks × 30720) · perfect off-grid 0 / scale 0 /
chord 0 · humanized off-grid 143 (jitter) · scale 0.

See `REPORT.md` for the full audit and numbers.

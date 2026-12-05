# 328-jazz-catmap-torus

**Jazz** via **Arnold Cat Map Torus Permutation (ACMTPC)** — Method 141.

Nightly composition job (2026-12-05). Two-phase architecture.

## DNA
- **Style**: Jazz (140 BPM, 4/4, D major / ionian)
- **Method**: 141 ACMTPC (concrete layer, Nature-Led paradigm)
- **Form**: ABA (8+8+8 = 24 bars)
- **Harmoniser**: chordarp (template source, harmony-first)
- **Key**: D major — pc {C#, D, E, F#, G, A, B} = {1,2,4,6,7,9,11}
- **Voices**: Lead (Trumpet), Harmony (Piano), Bass (Double Bass), Drums (Drum Kit, ch 9)

## Method
Arnold's cat map Γ(x,y) = (x+y, x+2y) mod (V,S) — an area-preserving Anosov
automorphism (Lyapunov λ ≈ 0.9624). The piece is a Poincaré-recurrent orbit on
the 4×3 torus: each section is one cat-map iteration of a conserved pitch-class
bag (aggregate histogram preserved across all sections). Fibonacci closed form
Γ^k = [[F_{2k-1}, F_{2k}], [F_{2k}, F_{2k+1}]] gives predictable section
evolution; torus wrap = natural ABA reprise.

## Files
- `MIDI/` — `-phase1.mid` (raw), `-perfect.mid` (grid-locked), `-humanized.mid`
- `Audio/` — `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (mastered −14 LUFS)
- `Analysis/` — grid visualizations + summary.json
- `REPORT.md` — full audit report
- `compose.py`, `render_audio.py` — generators

See `REPORT.md` for the complete audit (grid/harmony/humanization/loudness).

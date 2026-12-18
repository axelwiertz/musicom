# Report: SP-168 — Shepard-Risset Glissando / Endless Tone Synthesis (SRG-ETS)

## Method Information

| Field | Value |
|---|---|
| **Method ID** | SP-168 |
| **Full Name** | Shepard-Risset Glissando / Endless Tone Synthesis |
| **Acronym** | SRG-ETS |
| **Layer** | absolute |
| **Category** | Post-Processing / DSP |
| **Subcategory** | Psychoacoustic Perpetual Motion Illusion |
| **Candidate Code Path** | `sound/effects/shepard_glissando.py` |

## One-Line Description

Generates the auditory illusion of endlessly ascending/descending pitch by stacking octave-spaced sine waves under a fixed bell-shaped loudness window, where each component fades in at the bottom and fades out at the top as all glide together logarithmically.

## Summary Table Row (Added)

```
|||| **SP-168** | Shepard-Risset Glissando / Endless Tone Synthesis (SRG-ETS) | **Post-Processing / DSP** | Psychoacoustic Perpetual Motion Illusion / Endless Pitch Ascent/Descent | Stacks $K$ octave-spaced sine waves under a fixed bell-shaped loudness window (raised cosine or Gaussian, 4–8 octave span). All layers glide/step together logarithmically; each fades in at the window bottom and fades out at the top, creating the illusion of endless ascent/descent (Shepard 1964, Risset 1969). $\mathcal{O}(K)$ per sample per voice, deterministic per seed, zero-drift safe. Supports discrete Shepard scale (chromatic steps) and continuous Shepard-Risset glissando. Candidate: `sound/effects/shepard_glissando.py`. |
```

## Line Counts

| Metric | Value |
|---|---|
| Before append | 37,791 lines |
| After append + summary row | 37,894 lines |
| Delta | +103 lines |
| Detailed section lines | 102 lines (temp file) |

## Standalone File

`/opt/data/projects/Research/CompositionMethods/sound_method_SP-168_SRG-ETS.md`
Contains: extended math, Python/NumPy implementation sketch (shepard_glissando and shepard_scale functions), three canonical forms table, UnitMatrix integration, pitfalls, and distinctions from similar methods.

## Report File

`/opt/data/projects/Research/CompositionMethods/report_SP-168.md`
(This file.)

## Detailed Section Text (Appended to methods_db.md)

The full detailed section was appended to the Sound Production Methods Framework section at the end of methods_db.md. It includes:

1. **Source** — Shepard (1964), Risset (1969), Deutsch (1986), Tenney (1971), Patricio (2012), and modern references.
2. **Layer** — absolute (Sound Production / Post-Processing / DSP).
3. **Description** — Three canonical forms: discrete Shepard scale, continuous Shepard-Risset glissando, perpetual melody.
4. **Technical Mechanics** — Octave-stacked sine wave sum equation, raised-cosine and Gaussian spectral envelope, discrete scale and continuous glissando equations, phase continuity derivation, layer count and window placement, computational complexity.
5. **Musical Elements Framework** — PITCH (chroma/height separation), RHYTHM (independent), HARMONY (absent in pure form), STRUCTURE (glissando arc), TEXTURE (spectral envelope width).
6. **UnitMatrix Integration** — Per-voice independent glissandi, section-controlled macro-form, waveform substitution, window envelope morphing, cross-voice coupling.
7. **Pitfalls** — 10 pitfalls covering window width, sweep type, layer levels, phase continuity, pitch range, articulation, auditory fatigue, bit depth, and distinctions from SP-055 (FSHT) and SP-157 (TZFL).

## Technical Mechanics Summary

- **Core algorithm**: sum of $K$ octave-spaced sine waves ($K \approx 7$–11) weighted by a spectral envelope $w(f)$ (raised cosine or Gaussian, 4–8 octave span).
- **Frequency evolution**: logarithmic (exponential) sweep $f(t) = f_{\text{start}} \cdot (f_{\text{end}}/f_{\text{start}})^{t/T}$.
- **Phase**: continuous phase accumulation $\phi_k(t) = 2\pi \int f(\tau) \cdot 2^k d\tau$ prevents clicks.
- **Complexity**: $\mathcal{O}(K)$ per sample per voice.
- **Determinism**: deterministic per seed (random initial phases).
- **Zero-drift**: sample-count preserving (no buffering or variable-rate processing).

## Quirks / Pitfalls Hit

1. **Double-backslash LaTeX encoding**: The patch tool double-escapes `\mathcal{O}` to `\\mathcal{O}` — this is actually the correct markdown representation for LaTeX math, consistent with all existing rows in the file. No fix needed.
2. **Row prefix consistency**: The initial patch added SP-168 with `|||||` (5 pipes) prefix, but the existing SP-166 and earlier rows used `||||` (4 pipes). A second patch corrected both SP-167 (which was also changed from `||` to `|||` by the first patch) and SP-168 to `||||` (4 pipes), matching the convention.
3. **Symlink resolution**: The write_file tool resolved `/opt/data/projects/Research/CompositionMethods/` to `/opt/data/repos/musicom/projects/Research/CompositionMethods/` via the symlink, which is the correct ONE-TREE behavior.
4. **No sound/effects/shepard_glissando.py exists yet**: The candidate code path is documented but the module has not been implemented. It can be created from the Python/NumPy sketch in the standalone file.

## Next Free SP ID

The next available Sound Production method ID is **SP-169**.

## Verification

```
$ wc -l methods_db.md
37894 methods_db.md

$ grep -c "SP-168" methods_db.md
2
(One in summary table, one in detailed section.)
```
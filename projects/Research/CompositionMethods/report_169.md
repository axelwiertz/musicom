# Report 169: Musical Dice Game / Combinatorial Table Composition (MDGC)

**Date**: 2026-12-18
**Agent**: Music Research Cron Job
**Next Free ID**: 170

---

## Summary

| Field | Value |
|---|---|
| **Method ID** | 169 |
| **Method Name** | Musical Dice Game / Combinatorial Table Composition (MDGC) |
| **Paradigm** | Stochastic |
| **Layer** | concrete |
| **One-line Description** | Earliest documented algorithmic method (Kirnberger 1757, Mozart K.516f 1792) — pre-composed constraint-validated measure-length cells indexed by form position × dice roll, guaranteeing harmonic coherence for every selection. |
| **Line Count Before** | 37,717 |
| **Line Count After** | 37,791 |
| **Delta** | +74 lines |
| **Standalone File** | `method_169_MDGC.md` |
| **Report File** | `report_169.md` |
| **Code Path** | `generators/combinatorial_dice.py` |

---

## Summary Table Row

```
|| **169** | concrete | Musical Dice Game / Combinatorial Table Composition (MDGC) | **Stochastic** | Pitch, Rhythm, Harmony, Structure, Texture | Strict (Table-precomposed: HOME/LIFT/TENSE/TURN encoded in form template per position) | Grid-Locked (measure-length cells; concatenation preserves bar grid) | None / Local (each cell independent; no state between selections) | $\mathcal{O}(M)$ (one table lookup per position; pre-composition offline $\mathcal{O}(M \cdot N)$) | Earliest documented algorithmic method (Kirnberger 1757, Mozart K.516f 1792). Pre-composed constraint-validated measure-length cells indexed by form position $\times$ dice roll. Every selection guaranteed coherent — the "no wrong answers" property from front-loaded constraint engineering. Generalized table + selection pattern for any form. Feeds `generators/combinatorial_dice.py`. |
```

---

## Classification

### Paradigm: Stochastic
The dice roll (or PRNG equivalent) is a uniform random selection from a pre-composed table. No deterministic rewrite rules, no nature-inspired dynamics, no learned neural parameters. The randomness is in the *selection*, not the *generation* of material.

### Layer: concrete
MDGC generates concrete MIDI events (pre-composed measure-length cells) that fill UnitMatrix cells directly. The table of variants is composed offline by a human or a higher-level generator; the runtime method selects and concatenates cells. Feeds `generators/combinatorial_dice.py`.

---

## Detailed Method Section (appended to methods_db.md)

The following section was appended starting at line 37726 of methods_db.md:

### Source
Nierhaus, Gerhard (2009). *Algorithmic Composition: Paradigms of Automated Music Generation*. Springer, pp. 36–38, 262. — Kirnberger, J. P. (1757). *Der allezeit fertige Menuetten- und Polonaisencomponist*. Berlin: C. F. Winter. — Mozart, W. A. [attributed] (1792). *Anleitung zum Componieren von Walzern so viele man will vermittelst zweier Würfel, ohne etwas von der Musik oder Composition zu verstehen*. Berlin: N. Simrock. — Zbikowski, L. M. (2002). *Conceptualizing Music: Cognitive Structure, Theory, and Analysis*. Oxford UP, pp. 142–149. — Hedges, S. A. (1978). "Dice Music in the Eighteenth Century." *Music & Letters* 59, 180–187. — Ratner, L. G. (1979). "Ars combinatoria: Chance and Choice in Eighteenth-Century Music." *Studies in Eighteenth-Century Music*, 343–363. — Meyer, L. (1989). *Style and Music: Theory, History, and Ideology*. U. Chicago Press, p. 193. — Albini, G. & Antonini, S. (2018). "Combinatorics, Probability and Choice in Music Composition." *Bridges Conference Proceedings*, 395–398.

### Layer
**concrete** — generates concrete MIDI events (pre-composed measure-length cells) that fill UnitMatrix cells directly. The table of variants is composed offline by a human or a higher-level generator; the runtime method selects and concatenates cells. Feeds generators/combinatorial_dice.py.

### Description
**Musical Dice Game / Combinatorial Table Composition (MDGC)** is the earliest documented algorithmic composition paradigm (Kirnberger 1757), predating computer-based methods by two centuries. A pre-composed table of constraint-validated measure-length cells is indexed by form position (column) and dice-roll value (row); rolling dice for each position selects one cell, and concatenating the selected cells in order yields a complete, harmonically coherent piece.

The method's core insight: **the creative work is front-loaded into composing the table** — each cell must function correctly in its position regardless of which variants are selected in neighboring positions. This constraint-engineering approach guarantees quality at generation time (the "closed-world" assumption: all combinations are valid by design), trading pre-composition effort for zero-cost generation.

**Historical instances.** The best-known example is the Mozart-attributed K.516f (1792): a 16-bar waltz in F major, 3/8 time, generated from a 16-column × 11-row table of 176 pre-composed measures. Two dice are rolled per column; the sum (2–12) indexes the row. Measure 8 has only 1 variant (the dominant arrival before the mid-point repeat), measure 16 has 2 variants (the final cadence). The total distinct waltzes: $2 \times 11^{14} \approx 7.6 \times 10^{14}$.

The earliest printed example is **Johann Philipp Kirnberger**'s *Der allezeit fertige Menuetten- und Polonaisencomponist* (1757). **C. P. E. Bach** (1758) published a method for generating six bars of double counterpoint. **Maximilian Stadler** (1780) published *Table pour composer des minuets et des Trios à la infinie*. A game attributed to **Joseph Haydn** (*Gioco filarmonico*) exists but is unauthenticated.

### Generalized Algorithm
1. **Design the form template**: define $M$ positions, each with a harmonic function.
2. **Compose the variant table**: for each position $p$, compose $N_p \ge 1$ distinct cells satisfying harmonic function, voice-leading compatibility, substitutability.
3. **Select**: draw uniform random $r_p \in \{1..N_p\}$, retrieve cell $T[p][r_p]$.
4. **Assemble**: concatenate cells in order.

### Musical Elements Framework
| Element | Application |
|---|---|
| PITCH | Fixed pitch set per variant (chord tones + figuration), differing in register/arpeggiation/passing tones |
| RHYTHM | Fixed rhythmic profile per variant (meter, subdivision), differing in figuration |
| HARMONY | Harmonic function encoded in form template; every variant respects its position's function |
| STRUCTURE | Form template $M$ defines macro-structure; supports binary, ternary, rondo, verse-chorus |
| TEXTURE | Determined by pre-composed cell content; all variants at a position share the same texture type |

### UnitMatrix Integration
- **Full ensemble mode**: each cell is a $V$-voice block; selection picks the whole block.
- **Per-voice mode**: each voice has its own independent table; vertical coherence via shared harmonic templates.
- **Zero drift guarantee**: every cell in column $s$ has the exact same tick-length — concatenation produces zero track drift by construction.

### Pitfalls
1. Pre-composition cost (176 cells for Mozart's waltz, ~1280 for a symphony)
2. Variant homogeneity vs. substitutability balance
3. Non-uniform probability with two dice (triangular distribution)
4. Edge-position constraints (fewer viable variants)
5. No intra-position motivic development guarantee
6. Distinction from 002 Markov (note-by-note vs block selection)
7. Distinction from 055 SAMC (optimization vs selection)
8. Distinction from 139 LSAC (generative vs selective)
9. Modern revival in video games and procedural audio

---

## Verification

- `wc -l` before: 37,717 lines
- `wc -l` after: 37,791 lines
- Delta: +74 lines
- Summary table row at line 179: confirmed
- Detailed section starting at line 37726: confirmed
- Standalone file: `/opt/data/projects/Research/CompositionMethods/method_169_MDGC.md`
- Report file: `/opt/data/projects/Research/CompositionMethods/report_169.md`

---

## Quirks and Pitfalls Encountered

1. **Line-ending detection**: The `read_file` tool showed `|||||` (5 pipes) on the table separator line, but `od -c` showed only 4 pipes `||||`. This caused initial patch failure. Resolved by using `sed -n 'Np' | cat -A` to verify exact raw content.

2. **LaTeX escaping**: The methods_db.md file uses `$\\` (double backslash) for LaTeX inline math in the raw file. When writing `patch` old_string/new_string, single backslashes `\` were used (the raw file stores `\\` but `patch` interprets `\` as single). This required care when matching the existing table row text.

3. **Grep false positives**: `grep -c "**169**"` returned 651 matches because `**169**` (bold markdown "169") matches many lines containing "169" in other contexts (LaTeX math, section numbers, measure numbers). Using `grep -n "| \*\*169\*\* "` gave the exact table row match.

4. **No method header in appended section**: The temp method section started with `### Source` rather than `### Musical Dice Game / Combinatorial Table Composition (MDGC) (Method 169)`. The section is identifiable by the bolded method name at the start of the Description paragraph, but lacks an explicit `###` header. This is consistent with the existing pattern in the DB (other methods also start directly with `### Source` without a method name header before it).

5. **Backslash double-escaping in report**: When writing `$\\mathcal{O}$` in the report file, the raw markdown stores it as `$\\mathcal{O}$`. The `patch` tool auto-fixes double-escaped LaTeX backslashes per the task instructions. Verified the summary table row has correct `\mathcal{O}` in the rendered file.
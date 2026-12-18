# Method 169: Musical Dice Game / Combinatorial Table Composition (MDGC)

**Paradigm**: Stochastic
**Layer**: concrete
**Acronym**: MDGC
**Next Free ID**: 170

---

## Source

- Nierhaus, Gerhard (2009). *Algorithmic Composition: Paradigms of Automated Music Generation*. Springer, pp. 36–38, 262.
- Kirnberger, J. P. (1757). *Der allezeit fertige Menuetten- und Polonaisencomponist*. Berlin: C. F. Winter.
- Mozart, W. A. [attributed] (1792). *Anleitung zum Componieren von Walzern so viele man will vermittelst zweier Würfel, ohne etwas von der Musik oder Composition zu verstehen*. Berlin: N. Simrock.
- Zbikowski, L. M. (2002). *Conceptualizing Music: Cognitive Structure, Theory, and Analysis*. Oxford UP, pp. 142–149.
- Hedges, S. A. (1978). "Dice Music in the Eighteenth Century." *Music & Letters* 59, 180–187.
- Ratner, L. G. (1979). "Ars combinatoria: Chance and Choice in Eighteenth-Century Music." *Studies in Eighteenth-Century Music*, 343–363.
- Meyer, L. (1989). *Style and Music: Theory, History, and Ideology*. U. Chicago Press, p. 193.
- Albini, G. & Antonini, S. (2018). "Combinatorics, Probability and Choice in Music Composition." *Bridges Conference Proceedings*, 395–398.

---

## Description

**Musical Dice Game / Combinatorial Table Composition (MDGC)** is the earliest documented algorithmic composition paradigm (Kirnberger 1757), predating computer-based methods by two centuries. A pre-composed table of constraint-validated measure-length cells is indexed by form position (column) and dice-roll value (row); rolling dice for each position selects one cell, and concatenating the selected cells in order yields a complete, harmonically coherent piece.

The method's core insight: **the creative work is front-loaded into composing the table** — each cell must function correctly in its position regardless of which variants are selected in neighboring positions. This constraint-engineering approach guarantees quality at generation time (the "closed-world" assumption: all combinations are valid by design), trading pre-composition effort for zero-cost generation.

### Historical Instances

**Mozart K.516f (attributed, 1792).** A 16-bar waltz in F major, 3/8 time, generated from a 16-column × 11-row table of 176 pre-composed measures. Two dice are rolled per column; the sum (2–12) indexes the row. Measure 8 has only 1 variant (the dominant arrival before the mid-point repeat), measure 16 has 2 variants (the final cadence). Total distinct waltzes: $2 \times 11^{14} \approx 7.6 \times 10^{14}$.

**Johann Philipp Kirnberger (1757).** *Der allezeit fertige Menuetten- und Polonaisencomponist* (The Ever-Ready Minuet and Polonaise Composer) — the earliest printed musical dice game. Offers pre-composed minuet and polonaise tables.

**C. P. E. Bach (1758).** *Einfall, einen doppelten Contrapunct in der Octave von sechs Tacten zu machen, ohne die Regeln davon zu wissen* — a method for generating six bars of double counterpoint at the octave by selecting from tables.

**Maximilian Stadler (1780).** *Table pour composer des minuets et des Trios à la infinie; avec deux dez à jouer*.

**Joseph Haydn (attributed).** *Gioco filarmonico o sia maniera facile per comporre un infinito numero de minuetti e trio anche senza sapere il contrappunto* — unauthenticated.

---

## Musical Elements Framework

| Element | Application |
|---|---|
| **PITCH** | Each variant cell has a fixed pitch set (chord tones + non-chord tones) appropriate to its position's harmonic function. The pre-composition process ensures all variants at a given position share the same chord tones, differing only in register, arpeggiation, or passing tones. |
| **RHYTHM** | Each variant cell has a fixed rhythmic profile (meter, subdivision pattern) determined by the form template. Variants within a position differ in figuration (e.g., eighth-note vs triplet arpeggiation, dotted rhythms vs straight) while preserving the metrical framework. |
| **HARMONY** | The harmonic plan is encoded in the form template: position $p$ is assigned a specific harmonic function (tonic, dominant, subdominant, cadential six-four, etc.). Every variant at that position respects that function. The result is a guaranteed functional progression regardless of selection. |
| **STRUCTURE** | The form template $M$ defines macro-structure. In Mozart's waltz: 16 measures with a mid-point repeat (m. 8) and final cadence (m. 16). The binary-form template (A: mm. 1–8, B: mm. 9–16) is hard-coded in the table layout. Generalized forms (ternary, rondo, verse-chorus, through-composed) are supported by changing the template. |
| **TEXTURE** | Texture is determined by the pre-composed cell content: solo melody, melody + accompaniment, polyphonic, chordal, etc. All variants at a given position share the same texture type, differing in surface detail. |

---

## Generalized Algorithm

For any musical form with $M$ positions (sections/measures) and $N$ variants per position:

1. **Design the form template**: define $M$ positions, each with a harmonic function (HOME, LIFT, TENSE, TURN) and a slot in the form (e.g., mm. 1–4 = tonic statement, mm. 5–8 = dominant preparation, mm. 9–12 = development, mm. 13–16 = reprise + cadence).
2. **Compose the variant table**: for each position $p \in \{1..M\}$, compose $N_p \ge 1$ distinct measure-length cells, each satisfying:
   - The harmonic function of position $p$
   - Voice-leading compatibility with the harmonic functions of positions $p-1$ and $p+1$ (at the boundaries)
   - Internal coherence (consistent key, meter, style)
   - All variants at position $p$ are *substitutable*: same harmonic function, same length, same opening/closing chord, differing only in figuration, register, ornamentation, or rhythmic detail.
3. **Select**: for each position $p$, draw a uniform random integer $r_p \in \{1..N_p\}$ (dice roll or PRNG), and retrieve cell $T[p][r_p]$ from the table.
4. **Assemble**: concatenate cells in order $p=1..M$ to form the complete piece.

### Table Size and Combinatorial Space

For a form with $M$ positions and $N_p$ variants at position $p$, the total number of distinct compositions is:

$$\text{Total} = \prod_{p=1}^{M} N_p$$

For Mozart's waltz: $N_8 = 1$, $N_{16} = 2$, $N_p = 11$ for all other $p$:

$$\text{Total} = 2 \times 11^{14} \approx 7.6 \times 10^{14}$$

If using two dice (sums 2–12), the probability distribution over rows is triangular, not uniform:

$$P(r = s) = \frac{6 - |s-7|}{36}, \quad s \in \{2,3,\dots,12\}$$

Row 7 is six times more likely than row 2 or 12. For uniform selection, use a single die (1–6) or a PRNG with uniform output.

---

## UnitMatrix Integration

### Voices (rows)

In the original Würfelspiele, each pre-composed cell is a **multi-voice block**: the cell encodes all voices simultaneously. A table cell $T[p][r]$ is a complete $V$-voice unit (one `MusicUnit` per voice), pre-composed and pre-validated for zero-drift.

Two modes:
- **Full ensemble mode**: each cell is a $V$-voice block; selection picks the whole block. All voices change together at cell boundaries.
- **Per-voice mode**: each voice has its own independent table; selections per voice are independent, with vertical coherence enforced by shared harmonic templates.

### Sections (columns)

Each section $s$ corresponds to one form position $p$ in the template. Section length = 1 measure (or $k$ measures) of $B$ beats at $T$ ticks. The table maps section index $s \in \{1..M\}$ to a set of $N_s$ pre-composed `MusicUnit` arrays (one per voice). Selection fills section $s$ with the chosen variant.

### Cells (MusicUnit)

Each cell is pre-composed offline with:
- Fixed pitch content (chord tones + figuration)
- Fixed duration (exactly one section length in ticks — zero drift guaranteed by pre-composition)
- Fixed velocity/articulation profile
- Fixed harmonic function label (HOME/LIFT/TENSE/TURN)

The pre-composition guarantee: **every cell in column $s$ has the exact same tick-length as every other cell in column $s$**, so concatenation produces zero track drift by construction — no padding, no validation gate needed at generation time.

---

## Python Implementation Sketch

```python
"""
combinatorial_dice.py — Musical Dice Game / Combinatorial Table Composition

Composes by selecting pre-composed measure-length cells from a constraint-
validated table indexed by form position × dice roll. Every selection is
guaranteed coherent — the "no wrong answers" property.
"""

import random
from typing import List, Dict, Any
from structures import MusicUnit, MusicEvent, UnitMatrix
from workflows.unitmatrix_composer import UnitMatrixComposer, create_note_unit

class CombinatorialDiceTable:
    """A pre-composed table of constraint-validated cells."""

    def __init__(self, positions: int, variants_per_position: List[int],
                 seed: int = None):
        """
        Args:
            positions: Number of form positions (M).
            variants_per_position: List of length M, N_p variants per position.
            seed: Random seed for reproducibility.
        """
        self.M = positions
        self.N = variants_per_position  # N_p per position
        self.table: Dict[int, List[Any]] = {}  # {position: [variant_0, ...]}
        self.rng = random.Random(seed)

    def compose_cell(self, position: int, variant_idx: int,
                     harmonic_function: str, section_ticks: int,
                     key: str = "C", meter: str = "4/4") -> MusicUnit:
        """
        Compose a single cell for the table. In practice this is done
        offline by a human composer or a higher-level generator.
        Returns a MusicUnit.
        """
        # This is a stub — real implementation would call a generator
        # (e.g., 056 SCCC, 064 MRFCC) or load pre-composed MIDI.
        # For illustration, creates a single sustained chord tone.
        pitch_map = {"C": 60, "G": 67, "F": 65, "D": 62, "A": 69, "E": 64}
        root = pitch_map.get(key[0], 60)
        pitch = root + [0, 4, 7, -5][variant_idx % 4]  # chord tones
        return create_note_unit(pitch, section_ticks)

    def generate(self, harmonic_template: List[str],
                 section_ticks: int, key: str = "C") -> UnitMatrix:
        """
        Generate a composition by selecting cells from the table.

        Args:
            harmonic_template: List of length M, harmonic function per position.
            section_ticks: Tick length of each section (cell).
            key: Tonal key.

        Returns:
            UnitMatrix filled with selected cells.
        """
        # Create matrix
        composer = UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
        composer.create_matrix(num_voices=1, num_sections=self.M)
        composer.add_voice("Melody", program=0, channel=0)

        for p in range(self.M):
            section_name = f"S{p+1:02d}"
            composer.add_section(section_name, bars=section_ticks // 1920)

            # Roll dice (uniform random)
            r = self.rng.randint(1, self.N[p])
            variant_idx = r - 1  # 0-indexed

            # Select cell from table or compose on-the-fly
            cell = self.compose_cell(p, variant_idx,
                                     harmonic_template[p],
                                     section_ticks, key)

            # Fill the cell
            composer.set_unit(0, p, cell)

        ok, msg = composer.validate()
        assert ok, f"Validation failed: {msg}"
        return composer

    def save_table(self, filepath: str):
        """Serialize the table to JSON."""
        import json
        # Serialization logic here
        pass

    def load_table(self, filepath: str):
        """Deserialize the table from JSON."""
        import json
        # Deserialization logic here
        pass


# Example usage
if __name__ == "__main__":
    # Mozart-style 16-bar waltz
    harmonic_template = [
        "HOME", "HOME", "LIFT", "LIFT",      # mm. 1-4: tonic → subdominant
        "TENSE", "TENSE", "TURN", "TURN",     # mm. 5-8: dominant → half cadence
        "HOME", "LIFT", "TENSE", "TENSE",     # mm. 9-12: tonic → development
        "LIFT", "TENSE", "TURN", "HOME"       # mm. 13-16: pre-dominant → V → I
    ]

    variants = [11]*16
    variants[7] = 1   # measure 8: only 1 variant
    variants[15] = 2  # measure 16: 2 variants

    mdgc = CombinatorialDiceTable(
        positions=16,
        variants_per_position=variants,
        seed=42
    )

    composer = mdgc.generate(
        harmonic_template=harmonic_template,
        section_ticks=1920,  # 1 bar at 4/4, 480 tpb
        key="F"
    )

    composer.to_midi("/opt/data/projects/Research/outputs/mdgc_waltz.mid")
    print("Waltz generated: mdgc_waltz.mid")
```

---

## Pitfalls

1. **Pre-composition cost**: Composing $M \times \max(N_p)$ variants is labor-intensive. For $M=16$, $N=11$, that's 176 cells. For a full symphony (say $M=256$, $N=5$), that's 1280 cells — manageable for a human composer or a higher-level generator.

2. **Variant homogeneity**: If variants at a given position are too similar, the output lacks variety. If too different, substitutability breaks. The pre-composer must balance similarity (for substitutability) with diversity (for creative interest).

3. **Non-uniform probability**: When using two dice (Mozart's method), the sums 2–12 follow a triangular distribution. Correct with single-die or PRNG uniform output.

4. **Edge-position constraints**: Boundary positions (first measure, cadence measures, mid-point arrival) have tighter constraints and fewer viable variants. In Mozart's game, measure 8 has only 1 variant and measure 16 has 2.

5. **No intra-position development**: Because cells are selected independently per position, there is no guarantee of motivic development across the piece. Each selection is independent.

6. **Distinction from 002 Markov**: Markov generates note-by-note from transition probabilities; MDGC selects pre-composed blocks. Markov has no pre-composition cost but no quality guarantee; MDGC has high pre-composition cost but guarantees quality.

7. **Distinction from 055 SAMC**: SAMC optimizes an energy functional; MDGC selects from pre-validated blocks. SAMC can repair broken harmony; MDGC never breaks it.

8. **Distinction from 139 LSAC**: LSAC generates from combinatorial design constraints; MDGC generates from a pre-composed table. LSAC is generative; MDGC is selective.

9. **Modern revival**: The paradigm has been revived in video game music (dynamic music systems), procedural audio middleware (Wwise/FMOD random containers), and AI training data generation.

---

## Code Path

`generators/combinatorial_dice.py`
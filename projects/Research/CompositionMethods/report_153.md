# Fibonacci-Golden Section Composition (FGSC) — Method 153

## Overview
- **ID**: 153
- **Acronym**: FGSC
- **Name**: Fibonacci-Golden Section Composition
- **Paradigm**: Rules-Based
- **Layer**: concrete
- **Line count delta**: 33534 → 33616 (+82 lines: 1 summary row + 81 section lines)
- **Standalone file**: `method_153_FGSC.md`
- **Candidate code path**: `generators/fibonacci_golden.py`
- **Report file**: `report_153.md`

## One-line description
Generates macro-form, pitch, rhythm, and texture from the Fibonacci recurrence and golden ratio φ = (1+√5)/2, following the Bartók–Debussy–Stockhausen–Schillinger proportion tradition.

## Summary table row
`|| **153** | concrete | Fibonacci-Golden Section Composition (FGSC) | **Rules-Based** | Structure, Pitch, Rhythm, Texture | Moderate (Proportion-guided: HOME = φ-anchor/tonic seed; TENSE = Fibonacci interval accumulation; TURN = GS section return/climax; LIFT = Lucas sequence dial) | Grid-Locked / Continuous (Fibonacci durations quantize to tick grid; GS proportions work in continuous time) | Macro/Form (Fibonacci section lengths; GS climax placement at D/φ) | O(N) (Fibonacci recurrence + Schillinger pitch mapping; linear in N events) | Generates macro-form, pitch intervals, durations, and attack densities from the Fibonacci recurrence F_n = F_{n-1}+F_{n-2} and golden ratio φ = (1+√5)/2. Climax at GS point ~61.8% of total duration; section lengths = Fibonacci/Lucas numbers; pitch = Schillinger alternating Fibonacci-semitone mapping; rhythm = Fibonacci-duration notes and attack-count bars; texture density = Fibonacci-numbered active voices. Bartók–Debussy–Stockhausen–Schillinger tradition. Feeds generators/fibonacci_golden.py. |`

## Full method section (as appended to methods_db.md)

```
# Fibonacci-Golden Section Composition (FGSC) (Method 153)

### Source
Lendvai, E. (1971). *Béla Bartók: An Analysis of His Music.* London: Kahn and Averill. — Howat, R. (1983). *Debussy in Proportion: A Musical Analysis.* Cambridge: Cambridge University Press. — Howat, R. (1983). "Bartók, Lendvai and the Principles of Proportional Analysis." *Music Analysis* 2(1), 69–95. — Schillinger, J. (1941). *The Schillinger System of Musical Composition.* New York: Carl Fischer. — Schillinger, J. (1948). *The Mathematical Basis of the Arts.* New York: Philosophical Library. — Kramer, J. (1973). "The Fibonacci Series in Twentieth-Century Music." *Journal of Music Theory* 17(1), 110–148. — Livio, M. (2002). *The Golden Ratio: The Story of Phi.* New York: Broadway Books. — Bachmann, T. (1979). "Music Through Fibonaccian Numbers and The Golden Mean." *The Fibonacci Quarterly* 17.

### Layer
**concrete** — generates concrete bar-lengths, note durations, pitch intervals, and attack densities that fill UnitMatrix cells. The Fibonacci recurrence and golden-section proportion directly produce event-level parameters (pitch, onset, duration, velocity) without requiring an intermediate abstract subset design. Feeds generators/ via generators/fibonacci_golden.py.

### Paradigm
**Rules-Based** — the golden ratio φ = (1+√5)/2 and the Fibonacci recurrence F_n = F_{n-1} + F_{n-2} are deterministic mathematical rules. Every parameter (pitch, duration, density, form placement) is a closed-form function of the Fibonacci/Lucas numbers, with no stochastic element, no nature-inspired dynamics beyond the mathematical—and no learned parameters. The method is a conscious compositional framework in the Bartók–Debussy–Stockhausen–Schillinger tradition.

### Description
**Fibonacci-Golden Section Composition (FGSC)** composes musical structure, pitch material, rhythm, and texture from the Fibonacci sequence and the golden ratio φ. It is historically grounded in the proportional analyses of Bartók's *Music for Strings, Percussion and Celesta* (1936), Debussy's *La Mer* and *Reflets dans l'eau* (Howat 1983), Stockhausen's *Klavierstück IX* and *Adieu* (Kramer 1973), and Schillinger's mathematical system (1941).

The method operates at three levels of musical structure:

**1. Macro-Form (Golden Section proportion)**
The total piece duration D (in bars or ticks) is divided at the golden section point:
- GS ≈ D × 1/φ ≈ D × 0.618 (the "climax point")
- GS' ≈ D × (1 − 1/φ) ≈ D × 0.382 (the complementary division)

Climaxes, recapitulations, and formal pivots are placed at one or both of these points. For multi-section forms, each section length L_s is drawn from the Fibonacci series:
- L_s ∈ {1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, …}
- The Lucas series L_n = L_{n-1} + L_{n-2} (starting 1, 3, 4, 7, 11, 18, 29, 47, 76, 123, …) provides an alternative set of proportional numbers (used by Bartók in his Turkish folk-song transcriptions, per Howat's manuscript evidence).
- Section transitions occur at Fibonacci-numbered bars from the start; the formal arc is a sequence of Fibonacci bar-counts.

**2. Pitch (Schillinger Fibonacci Intervals)**
Schillinger's method maps the Fibonacci sequence to semitone intervals with alternating direction:
- Starting from a seed pitch p_0, the sequence p_{k+1} = p_k ± F_k (mod 12) generates pitch-class trajectories.
- F_k ∈ {1, 1, 2, 3, 5, 8, 13, …} where 13 ≡ 1 (mod 12), so the sequence cycles through the 12 pitch classes.
- Direction alternates: p_{k+1} = p_k + F_k (up), p_{k+2} = p_{k+1} − F_{k+1} (down), alternating continuously.
- The interval vector for a Fibonacci melody is provably non-repeating until the octave equivalence closes the cycle (the sequence is aperiodic within mod 12 until it exhausts available intervals).
- Alternative: map Fibonacci numbers directly to scale degrees within a mode (e.g., C major: 1→C, 2→D, 3→E, 5→G, 8→C, 13→D, …), which naturally weights tonic/dominant over chromatic notes.

**3. Rhythm (Fibonacci Durations and Attack Density)**
- Bar durations (continuous time, grid-quantizable) are Fibonacci-integer multiples of a base unit (e.g., 1, 2, 3, 5, 8, 13 sixteenth-notes).
- Note durations within a bar follow Fibonacci values: Stockhausen's *Klavierstück IX* uses Fibonacci attack counts per bar (1, 2, 3, 5, 8, 13, 21 attack points in coda bars).
- Nono's *Il Canto Sospeso* (second movement) derives individual note lengths from the Fibonacci numbers 1, 2, 3, 5, 8, 13.
- Bartók's xylophone solo in *Music for Strings, Percussion and Celesta* (third movement) uses the palindrome 1–2–3–5–8–5–3–2–1 as a rhythmic duration pattern.

**4. Texture (Fibonacci Density)**
- The number of simultaneous note-ons (texture density) per Fibonacci number is set to the Fibonacci entry itself: F_1 = 1 (monophonic solo), F_3 = 2 (dyads), F_4 = 3 (triads), F_5 = 5 (five-voice cluster), etc.
- Section density follows the golden-section arc: density D(t) = D_max × g(t) where g(t) is a φ-proportional envelope peaking at the GS climax.
- Multi-voice independence: each voice's Fibonacci sequence is seeded with a different starting pitch or Lucas variant, so voices diverge and reconverge at Lucas-period synchronization points.

**Mathematical foundation:**
- Fibonacci: F_0 = 0, F_1 = 1, F_{n+2} = F_{n+1} + F_n (Binet closed form: F_n = (φ^n − ψ^n)/√5, ψ = −1/φ)
- Lucas: L_0 = 2, L_1 = 1, L_{n+2} = L_{n+1} + L_n (Binet: L_n = φ^n + ψ^n)
- Golden ratio: φ = (1+√5)/2 ≈ 1.6180339887, φ^n + φ^{n+1} = φ^{n+2}
- Continued fraction of φ: [1; 1, 1, 1, 1, …] — the "most irrational" number, giving maximal equidistribution

### Musical Elements Framework

**PITCH**: The Fibonacci sequence determines intervals via Schillinger's alternating-direction mapping F_k semitones (mod 12). Interval cycle is provably aperiodic until mod-12 closure. Scale-degree mapping (F_k → diatonic degree) weights tonic (1→I, 3→III, 5→V, 8→I) over chromatic pitches, yielding natural tonal gravity without explicit functional rules. The Lucas sequence provides an alternative interval vocabulary (1, 3, 4, 7, 11, …).

**RHYTHM**: Bar lengths, note durations, and attack points all follow Fibonacci/Lucas numbers. The golden section φ governs the placement of rhythmic climax (maximum event density) at ~61.8% of the bar/section/piece. Bartók's 1-2-3-5-8-5-3-2-1 duration palindrome and Stockhausen's Fibonacci attack-count bars exemplify the rhythmic application. Meter is determined by the base unit (the smallest subdivision); tuplet groups also follow Fibonacci values.

**HARMONY**: Harmony arises indirectly from Fibonacci pitch mapping: vertical simultaneities (chords) aggregate the Fibonacci-generated pitch classes of all active voices at a given time slice. Because Fibonacci intervals cycle through the octave with a non-uniform distribution, chord qualities range from consonant (when several voices land on Fibonacci-indexed scale tones) to dissonant (when the accumulating intervals produce chromatic clusters). The Lucas sequence's different interval profile (includes 3, 4, 7, 11 semitones — major third, major third, perfect fifth, major seventh) gives a contrasting harmonic colour.

**STRUCTURE**: The golden section is the primary structural device. Total duration D is divided at D/φ and D/φ², placing the main climax at 0.618 and a secondary climax at 0.382 of the form. Section lengths are drawn from the Fibonacci/Lucas series. The form trajectory rises to the GS climax (LENDVAI's "tension chromosome"), then falls in mirrored proportion. Multi-movement works can nest GS proportions: each movement has its own GS climax, and the movements' total lengths also follow a Fibonacci progression.

**TEXTURE**: Texture density (active voices per cell) follows the Fibonacci density envelope. Simple sections use low Fibonacci numbers (1–3 voices), climactic sections use high numbers (8–13+ voices). The golden section controls the density gradient: gradual increase toward the GS climax, mirror-image decrease afterward. Voices diverge from unison at the start (F_1 = 1 voice), expand to full texture at the GS point, and converge back to unison at the end. Per-voice independence is seeded by different starting pitches / Lucas variants of the Fibonacci recurrence.

### UnitMatrix Integration (Voices & Sections)

**Voices**: Each voice v is assigned a Fibonacci sequence seed p_v0 (starting pitch class) and a direction vector d_v ∈ {+1, −1} for the Schillinger alternation. Voice v's pitch trajectory at step k is:
- p_{vk} = p_{v0} + d_v · (−1)^{k} · F_k (mod 12)
Duration sequence for voice v uses Fibonacci recurrence independently: τ_{vk} = F_{τseed + k} (in base tick units). This gives each voice its own formal trajectory while the embedding GS structure ensures vertical alignment at section boundaries. Voice count M itself follows a Fibonacci number (1, 2, 3, 5, 8, …), with M chosen per composition.

**Sections**: Each section m has length L_m taken from the Fibonacci/Lucas series. The golden-section proportion determines which sections are "climax" (around GS point) vs "exposition" (before GS) vs "resolution" (after GS). Adjacent sections relate by Fibonacci quotient: the ratio L_m/L_{m+1} ≈ φ for large F values, giving natural accelerando/ritardando across the form. Section boundary at the GS point acts as the TURN (recapitulation or transformation), with material before GS returning in transformed form after GS.

**Cell filling**: For each cell (voice v, section m), the pitch trajectory p_{vk} over the cell's k events is Schillinger-generated from the voice's seed p_v0 plus the section's offset parameter (a transposition term t_m = F_m mod 12). Duration τ_{vk} for event k is F_{k mod 12} in ticks. The resulting event sequence—pitch, onset (cumulative τ_sum), duration (τ_{vk}), velocity (Fibonacci ramp: v_0 + k·F_1)—is packed into a MusicUnit. Zero-drift is maintained by adjusting the last event's duration to exactly match the section length in ticks.

### Pitfalls

1. **Over-systematization**: Forcing every parameter to follow Fibonacci numbers can produce mechanical, predictable music. Only a subset of parameters should be Fibonacci-governed per piece; others should remain free or follow different methods.
2. **Corpus bias**: Historical evidence for conscious GS use in Bartók and Debussy is contested (Griffiths, Livio). The method works as a generative framework regardless of historical authenticity, but claims of "natural beauty" via φ should be tempered.
3. **Octave closure**: Mod-12 reduction of Fibonacci intervals wraps 13→1, 21→9, etc., which may produce unexpected pitch repetitions. The Schillinger alternation mitigates this but does not eliminate clustering.
4. **Fibonacci scarcity**: Only ~8–10 Fibonacci numbers fit within typical composition ranges (1–144 bars/beats). Larger forms require the Lucas series or other φ-derived sequences (Pell, Jacobsthal) for sufficient variety.
5. **GS exactness**: Golden-section placement of climax ±2% is perceptually indistinguishable from exact placement (Howat). Over-precision in GS calculation is wasted effort; rounding to the nearest Fibonacci number is sufficient.
6. **Rhythmic rigidity**: Fibonacci durations (1, 2, 3, 5, 8, 13) are all distinct integers, which produces strictly non-isochronous rhythms with no two equal-length events. This may conflict with the need for regular pulse in dance/groove contexts. Use Lucas (1, 3, 4, 7, 11) or apply a swing/humanization layer for variety.
7. **Combination with other methods**: FGSC works best as a structural/metrical frame (macro-form + bar-grid) onto which other pitch/rhythm generators (002 Markov, 050 OTVL, 012 Euclidean) are layered. Composers should resist the temptation to Fibonacci-everything; the method is strongest as a proportional skeleton.
```

## Classification details
- **Paradigm**: Rules-Based — deterministic mathematical recurrence; no stochastic or learned component
- **Layer**: concrete — directly generates event-level pitch/duration/form parameters for UnitMatrix cells
- **Tonal Gravity**: Moderate (Proportion-guided) — φ-anchor/tonic seed provides tonal center; Schillinger pitch mapping weights tonic/dominant
- **Metric Binding**: Grid-Locked / Continuous — Fibonacci durations quantize to tick grid; GS proportions work in continuous time
- **Memory Depth**: Macro/Form — Fibonacci section proportions govern global formal structure; GS climax placement
- **Time Complexity**: O(N) — closed-form Fibonacci recurrence; linear in N events

## UnitMatrix Integration
- **Voices**: M voices where M ∈ {1, 2, 3, 5, 8, ...} Fibonacci; each voice seeded with its own starting pitch
- **Sections**: Section lengths L_m ∈ {1, 2, 3, 5, 8, 13, ...} Fibonacci or Lucas
- **Cells**: Pitch = Schillinger alternating Fibonacci-semitone intervals (mod 12); onset = cumulative Fibonacci durations; velocity = Fibonacci ramp

## Quirks / Pitfalls hit during implementation
1. The `---` prefix appeared on the appended section heading — possibly from a horizontal rule in the original file or a markdown YAML front-matter separator. Fixed with patch.
2. The `|||` format on rows 151-152 (three pipes prefix) was a known patch issue. My new row was inserted with `||` prefix matching row 150, but sed inserted it matching the `|||` format of 151-152. Verified correct.
3. The summary table column format has 10 columns: Method ID, Layer, Method Name, Paradigm, Primary Elements, Tonal Gravity, Metric Binding, Memory Depth, Time Complexity, Description.
4. The patch tool had a caching issue (file last read with offset/limit pagination prevented patch from matching). Used sed -i instead and it worked.

## Next free ID
154

## Candidate code path
- `generators/fibonacci_golden.py` — new generator module
- Entry point: `fgsc_compose(voices: int, sections: List[int], key: int, bpm: int, fs_golden: bool = True)` returning a populated UnitMatrix
- Helper functions: `fibonacci(n)`, `lucas(n)`, `golden_section(total_duration)`, `schillinger_pitch(seed, steps)`, `fibonacci_density(steps)`
- Uses `from structures import MusicUnit, MusicEvent, UnitMatrix` per musicom conventions
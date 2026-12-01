# Report 152 — Wythoff Nim Beatty Sequence Composition (WNBSC)

## Summary

| Field | Value |
|---|---|
| **Method ID** | 152 |
| **Method Name** | Wythoff Nim Beatty Sequence Composition (WNBSC) |
| **Paradigm** | Rules-Based |
| **Layer** | concrete |
| **One-line description** | Composes from complementary Beatty sequences (Rayleigh's theorem), using the golden-ratio pair (φ, φ²) as the canonical Wythoff case, partitioning ℕ into two disjoint aperiodic streams mapped to pitch and rhythm. |
| **Primary Elements** | Pitch, Rhythm, Harmony, Structure, Texture |
| **Tonal Gravity** | Strong (Golden-ratio anchored: HOME = lower-Wythoff ℬ_φ sequence; TENSE = upper-Wythoff ℬ_{φ²} density; TURN = cold-position dyad (a_k,b_k); LIFT = Beatty-slope dial r) |
| **Metric Binding** | Grid-Locked (onset indices quantize to tick grid; pitch indices to scale degrees) |
| **Memory Depth** | Macro / Beatty Pair (full pair is the complementary infinite word; section = prefix window) |
| **Time Complexity** | O(N) (eval ⌊n·r⌋ once per event; linear in prefix length) |
| **Feeds** | generators/beatty_sequence.py |

## Summary Table Row

```
| **152** | concrete | Wythoff Nim Beatty Sequence Composition (WNBSC) | **Rules-Based** | Pitch, Rhythm, Harmony, Structure, Texture | Strong (Golden-ratio anchored: HOME = lower-Wythoff $\mathcal{B}_\varphi$ sequence; TENSE = upper-Wythoff $\mathcal{B}_{\varphi^2}$ density; TURN = cold-position dyad $(a_k,b_k)$; LIFT = Beatty-slope dial $r$) | Grid-Locked (onset indices quantize to tick grid; pitch indices to scale degrees) | Macro / Beatty Pair (full pair is the complementary infinite word; section = prefix window) | $\mathcal{O}(N)$ (eval $\lfloor n r\rfloor$ once per event; linear in prefix length) | Composes from complementary Beatty sequences (Rayleigh 1894 theorem): $\mathcal{B}_r = \{\lfloor n r\rfloor\}$ for irrational $r>1$, $\mathcal{B}_s = \{\lfloor n s\rfloor\}$ for $s=r/(r-1)$ so $1/r+1/s=1$ partitions $\mathbb{N}$ exactly. The $\varphi/\varphi^2$ pair yields Wythoff's game cold positions $(a_k=\lfloor k\varphi\rfloor,\ b_k=\lfloor k\varphi^2\rfloor=a_k+k)$. Timing axis: sequence order $n$ → event onset index; pitch axis: $a_k, b_k \bmod 12$ → pitch class; macro-form = per-section Beatty slope schedule; complement invariance = dual voice pairs guaranteed disjoint; Sturmian binary gaps (always $\lfloor r\rfloor/\lceil r\rceil$). Feeds `generators/beatty_sequence.py`. |
```

## Line Counts

| Metric | Before | After | Delta |
|---|---|---|---|
| methods_db.md | 33,311 | 33,365 | +54 |
| New method section | — | — | +1 (appended) |
| New summary row | — | — | +1 (inserted) |

## Files Created

| File | Path |
|---|---|
| Standalone method file | /opt/data/projects/Research/CompositionMethods/method_152_WNBSC.md |
| Report file | /opt/data/projects/Research/CompositionMethods/report_152.md |
| Temp file (deleted) | /opt/data/projects/Research/CompositionMethods/_temp_method_152.md (created, appended, removed) |

## Candidate Code Path

```
generators/beatty_sequence.py
```

A concrete-layer generator that takes an irrational slope `r` and a prefix length `N`, evaluates `⌊n·r⌋` for n=1..N, and maps to pitch class (mod 12) and onset position (ticks). A `WythoffPairGenerator` subclass produces two-voice streams from (φ, φ²). A `BeattySlopeSchedule` class manages per-section slope selection.

Relationships:
- Sibling to #125 LDSC (Low-Discrepancy Sequence) — both use deterministic integer-derived streams
- Sibling to #069 CWCC (Christoffel Word) — Beatty sequences generate Sturmian words via the mechanical word construction
- Sibling to #121 IETC (Interval Exchange) — Beatty sequences are a special case of 2-interval exchange (rotation)
- Distinct from #002 Markov (probabilistic), #048 RBMPD (Gaussian diffusion), #040 Perlin (noise)

## Method Section Text (appended)

See the appended section at the end of methods_db.md (starting after the 151 MBEC method section).

## Classification Details

### Why Rules-Based

The method is entirely deterministic: Rayleigh's theorem provides an exact partition of ℕ, and the Beatty sequences are fully specified by the irrational slope r. No randomness, no training, no learned parameters. The only artistic dial is the choice of r (the "slope") and the per-section schedule of slopes.

### Why concrete

The method generates specific, quantized pitch and onset values that directly fill UnitMatrix cells. Unlike abstract-layer methods (which design pitch pools or tension curves), WNBSC produces playable note-level events. The outputs integrate with the generators/ module tree.

### What makes it novel

1. **Complementary partition guarantee**: The 1/r + 1/s = 1 identity proves that two voices will NEVER play the same onset/pitch pair at the same index — a provable no-collision property no stochastic method can offer.
2. **Wythoff Nim cold-position cadences**: Game-theoretic P-positions serve as mathematically rigorous cadence markers, independent of any tonal function.
3. **Beatty slope dial**: A single irrational dial r controls density, gap character, and interval vocabulary continuously over the real line — not a discrete parameter like "Markov order k" or "scale size m."
4. **Fraenkel multi-voice extension**: The n-ary Beatty partition (∑ 1/α_i = 1) provides theoretical backing for any number of voices with guaranteed disjointness.
5. **No existing method**: The DB has no Beatty-sequence or Rayleigh-partition method. 069 CWCC covers Christoffel words (which are the binary encoding of Beatty's mechanical word), but WNBSC's integer-index floor-of-multiple approach, complementary partition guarantee, and Wythoff game connection are entirely absent.

## Quirks and Pitfalls Encountered

1. **Patch double-escape**: The `patch` tool double-escaped LaTeX backslashes (`\mathcal{O}` → `\\mathcal{O}`). Had to re-patch to restore single backslashes.
2. **Pipe-prefix accumulation**: The first patch added an extra `|` to the row prefix (`|| **151** |` became `||| **151** |`). Fixed by targeting the correct prefix in a second patch.
3. **Fuzzy matching confusion**: The `patch` tool's fuzzy matching sometimes matched a shorter segment of the old_string, causing partial replacements. Using `replace_all=false` and matching with surrounding context helped.
4. **read_file display artifact**: Line 161 displayed as `|||` in `read_file` but `rg` confirmed it was actually `||` — the line-number alignment in the read_file display may have been off by one.
5. **Next free ID**: 153 (becomes available after this method).

## Verification

```bash
grep -n "\*\*152\*\*" methods_db.md    # → line 162: row present
grep -c "WNBSC" methods_db.md          # → 1 (summary row)
wc -l methods_db.md                    # → 33365 lines (was 33311)
```

The appended method section starts after "Feeds `rules/subset_network...." in the 151 row and has its own `---` delimiter.
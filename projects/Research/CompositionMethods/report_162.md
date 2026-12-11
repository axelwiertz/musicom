# Method Registration Report — MLFRC (ID 162)

## Method Identity
- **ID:** 162
- **Name:** Mittag-Leffler Fractional Renewal Composition
- **Acronym:** MLFRC
- **Paradigm:** Stochastic
- **Layer:** concrete
- **One-line Description:** Generates event timings from a fractional renewal process with Mittag-Leffler survival $P(W{>}t)=E_\alpha(-\lambda t^\alpha)$, where $\alpha\in(0,1]$ interpolates between Poisson steady stream ($\alpha=1$) and extreme bursty clustering ($\alpha\to 0$), matching the $1/f^\alpha$ rhythm spectra observed in real music.

## Summary Table Row
```
|| **162** | concrete | Mittag-Leffler Fractional Renewal Composition (MLFRC) | **Stochastic** | Pitch, Rhythm | Moderate ($\alpha$-clustering-guided: HOME = $\alpha{\to}1$ Poisson steady, LIFT = $\alpha{\downarrow}$ burst buildup, TENSE = $\alpha{\to}0$ extreme cluster, TURN = $\alpha$ reset to steady) | Continuous / Fluid (ML waiting times in continuous time; quantized to tick grid) | None / Infinite (Power-law $t^{-\alpha}$ correlation tail, no Markov order) | $\mathcal{O}(N \cdot K)$ series ($K \approx 50$), $\mathcal{O}(N)$ subordination | Generates event timings from a fractional renewal process with Mittag-Leffler survival $P(W{>}t)=E_\alpha(-\lambda t^\alpha)$. Order $\alpha{\in}(0,1]$ interpolates Poisson steady ($\alpha=1$) and extreme burst clusters ($\alpha{\to}0$), matching the $1/f^\alpha$ rhythm spectra of real music (Levitin 2012). Per-section $(\alpha_s, \lambda_s)$ schedule = macro-form. Multi-voice coupling via shared $\alpha$-stable subordinator. Feeds generators/fractional_renewal.py. |
```

## Classification Details

| Attribute | Value | Notes |
|:---|:---|---:|
| Tonal Gravity | Moderate ($\alpha$-clustering-guided) | HOME = $\alpha\to1$ Poisson steady; LIFT = $\alpha\downarrow$ burst buildup; TENSE = $\alpha\to0$ extreme cluster; TURN = $\alpha$ reset to steady |
| Metric Binding | Continuous / Fluid | ML waiting times are continuous-time; quantized to tick grid for UnitMatrix |
| Memory Depth | None / Infinite | Power-law correlation tail $t^{-\alpha}$ — never decays exponentially, no Markov order |
| Time Complexity | $\mathcal{O}(N \cdot K)$ series ($K \approx 50$), $\mathcal{O}(N)$ subordination | Series: each ML evaluation requires K terms; subordination: linear in N |
| Primary Elements | Pitch, Rhythm | Primary output = event times (rhythm); pitch as marks |

## Method Section Text (appended to methods_db.md)
The complete method section containing ### Source, ### Layer, ### Description, ### Musical Elements Framework, ### UnitMatrix Integration, and ### Pitfalls was appended to methods_db.md as 142 lines of Markdown. Full content is in the appended section at lines 35791–35932 of the file.

## File Inventory

| File | Path | Status |
|:---|:---|---:|
| methods_db.md | `/opt/data/projects/Research/CompositionMethods/methods_db.md` | Updated: summary table row + method section appended |
| Standalone method file | `/opt/data/projects/Research/CompositionMethods/method_162_MLFRC.md` | Created |
| Report file | `/opt/data/projects/Research/CompositionMethods/report_162.md` | Created (this file) |

## Line Counts

| Metric | Before | After | Delta |
|:---|---:|---:|---:|
| methods_db.md lines | 35790 | 35933 | +143 (1 summary row + 142 section lines) |

## Verification Results

- [x] Summary table row added: `grep "**162**" methods_db.md` returns the new row
- [x] Method section appended: `grep "Mittag-Leffler" methods_db.md` finds the section
- [x] Standalone file written: `method_162_MLFRC.md` exists and is non-empty (15085 bytes)
- [x] Temp file cleaned: `_temp_method_162.md` deleted
- [x] Max ID confirmed: 161 was the previous max, 162 is the next free

## Candidate Code Path
`generators/fractional_renewal.py` — new module housing the `FractionalRenewalGenerator` class.

## Classification
- **Paradigm:** Stochastic — waiting times are random draws from a heavy-tailed distribution; no deterministic rewrite rules, no nature-inspired dynamics, no learned neural parameters.
- **Why not another paradigm:** Not Rules-Based (the ML function is not a rewrite rule), not Nature-Led (the process is abstract probability, not a physical/biological simulation), not AI-Driven (no training, no neural network).
- **Layer: concrete** — generates concrete event onsets and pitch marks that fill UnitMatrix cells. Not abstract (pitch pools are resolved to concrete events) and not absolute (no sound production).

## Quirks / Pitfalls Encountered
1. **patch tool behavior**: The patch tool failed to find unique patterns due to `||` prefix inconsistencies in the summary table rows (some rows have 2 pipes, some 3, some 4). Switched to Python script for the insertion.
2. **LaTeX backslash escaping**: The methods_db.md uses single `\` in LaTeX math (`$\mathcal{O}(N)$`), displayed as `$\\mathcal{O}(N)$` by read_file. Python raw strings (`r'''...'''`) handle this correctly — the `\` characters remain literal and match the existing convention.
3. **Summary table `||` prefix inconsistency**: Rows 159-160 have `||||` (4 pipes), row 161 has `|| ` (2 pipes). My new row was added with `|| ` (2 pipes) to match the most recent row format.

## Next Free ID
**163** — available for the next method.

## Relationship to Existing Methods
MLFRC fills the "fractional stochastic processes" gap. It is the waiting-time-heavy-tailed sibling of:
- 053 LFC (step-length heavy-tailed in pitch)
- 045 HPSEC (self-exciting, not heavy-tailed)
- 161 CPC (stochastic intensity, not heavy-tailed renewal)
- 048 RBMPD (Gaussian-diffusion in pitch, not renewal in time)
- 002 Markov (order-1, not infinite-memory)
- 156 EVTC (climax magnitude, not temporal clustering)

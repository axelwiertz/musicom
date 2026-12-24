# Report — Method 175: Queueing Theory Composition (QTC)

## Overview

| Field | Value |
|---|---|
| **Method ID** | 175 |
| **Acronym** | QTC |
| **Full Name** | Queueing Theory Composition |
| **Paradigm** | Stochastic |
| **Layer** | concrete |
| **Description** | Models musical event generation as a queueing system: arrivals = note onsets, service = note duration, queue length = active polyphony. Per-section $(\lambda, \mu, c)$ schedules = macro-form; multi-queue Jackson networks = harmonic voice-leading. |

## Summary Table Row

```
| **175** | concrete | Queueing Theory Composition (QTC) | **Stochastic** | Pitch, Rhythm, Harmony, Structure, Texture | Moderate (Server-utilization-guided: HOME = low-$\rho$ equilibrium, LIFT = $\rho \to 1$ load buildup, TENSE = queue overflow / transient overload, TURN = service-completion return to idle) | Continuous / Fluid (Poisson arrivals in continuous time; events quantized to tick grid) | Local / Queue State (memoryless exponential; queue-length process $Q(t)$ has Markovian memory of current occupancy) | $\mathcal{O}(N)$ (M/M/c closed-form; M/G/1 Pollaczek–Khinchine; Jackson network $\mathcal{O}(K^3)$ traffic equations) | Models musical event generation as a queueing system: arrivals = note onsets, service = note duration, queue length = active polyphony. Per-section $(\lambda, \mu, c)$ schedules = macro-form; multi-queue Jackson networks = harmonic voice-leading. Feeds generators/queueing_composition.py. |
```

## Classification Details

### Paradigm: Stochastic
Queueing processes are inherently stochastic: arrivals follow a Poisson process, service times are exponentially (or generally) distributed, and the queue-length process is a continuous-time Markov chain. The method samples from these distributions to generate events.

### Layer: concrete
QTC generates concrete event onsets, durations, pitches, and active-voice densities that fill UnitMatrix cells. The queue-length process and departure stream produce tick-quantized MusicEvents for each voice-section cell.

### Why Not Abstract?
QTC produces specific MusicEvents (pitch, onset, duration, velocity), not abstract subset sequences or tension curves. While the utilization trajectory $\rho(s)$ could be abstract, the method's primary output is concrete event streams.

### Musical Elements Framework

| Element | QTC Mapping |
|---|---|
| **PITCH** | Server/register assignment + queue-state mapping $f(Q(t))$; multi-queue networks = chord voicings |
| **RHYTHM** | Inter-arrival times $X \sim \text{Exp}(\lambda)$ = inter-onset intervals; service times $Y$ = durations; $C_s^2$ = rhythmic regularity dial |
| **HARMONY** | Jackson network routing matrix $P$ = harmonic grammar; traffic equations $\lambda = \gamma + \lambda P$ give effective chord densities; product-form $\pi(\mathbf{n})$ = long-term chord frequencies |
| **STRUCTURE** | Per-section $(\lambda_s, \mu_s, c_s)$ schedule = macro-form; utilization arc $\rho(s)$ = tension curve; network topology per section = form grammar |
| **TEXTURE** | Queue length $Q(t)$ = active polyphony; server utilization $\rho$ = voice activity proportion; blocking probability = forced rest density |

### UnitMatrix Integration

- **Voices (rows):** $M/M/1$ servers (monophonic), $M/M/c$ pools (polyphonic), or Jackson network nodes (interacting voices)
- **Sections (columns):** Parameter regime $(\lambda_{v,s}, \mu_{v,s}, c_{v,s}, P_s)$ defining arrival rate, service rate, server count, and routing
- **Cells:** MusicEvent sequences from queue simulation, tick-quantized and zero-drift validated

### Candidate Code Path

- **Generator:** `generators/queueing_composition.py`
- **Supporting modules:**
  - `generators/queueing_composition.py` — M/M/1, M/M/c, M/G/1, Jackson network simulation
  - `rules/queueing_grammar.py` (optional) — traffic equation solvers, routing matrix design helpers

## Quirks & Pitfalls Encountered

1. **Patch tool LaTeX double-escaping**: The `patch` tool's replace mode double-escapes `\` to `\\` in LaTeX math expressions. This affected the pre-existing row 174 (Information Bottleneck Composition), where `$\beta$` became `$\\beta$` (now `$\\\\beta$` in raw file, showing 2 backslashes). Workaround: use `sed` or a Python script for LaTeX-heavy content. Noted in instructions as known pitfall (a).

2. **Line-count delta**: Pre-append: 39525 lines. Post-append: 39666 lines. Delta: +141 lines (+1 summary row + ~140 lines detailed section).

3. **Summary table row format**: The table uses `| **NNN** | ... |` format, but some existing rows have extra leading pipes (`||| **NNN** |`). Normalized my new row to single leading pipe `| **175** |`.

4. **No standalone files existed**: No `method_*.md` or `report_*.md` files existed before this run. Created `method_175_QTC.md` and `report_175.md` as the first standalone files.

5. **No method ID 058**: There's a gap at ID 058 (jumps from 057 to 059). Not filled per instructions ("max+1" rule).

## Line Counts

| Metric | Value |
|---|---|
| Lines before | 39525 |
| Lines after | 39666 |
| Delta | +141 |

## Files Created

| File | Path | Size |
|---|---|---|
| Standalone method | `/opt/data/projects/Research/CompositionMethods/method_175_QTC.md` | 8547 bytes |
| Report | `/opt/data/projects/Research/CompositionMethods/report_175.md` | This file |
| Temp (deleted) | `_temp_method_175.md` | 13308 bytes (deleted) |

## Next Free ID

The next free method ID after 175 is **176**.

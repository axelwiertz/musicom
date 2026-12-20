# Report: SP-170 — Wave Terrain Synthesis (WTS)

## Metadata

| Field | Value |
|---|---|
| **Method ID** | SP-170 |
| **Method Name** | Wave Terrain Synthesis (WTS) |
| **Layer** | absolute (Sound Production — Synthesis Engines) |
| **One-line description** | Generates audio by scanning a 2D height-field terrain $T(u,v)$ with a closed orbital trajectory $(u(t), v(t))$ at fundamental frequency $f_0$, producing $s(t) = T(u(t), v(t))$ |
| **Candidate code path** | `sound/synthesis/wave_terrain.py` |
| **Next free SP ID** | 171 |

## Summary Table Row

```
||| **SP-170** | Wave Terrain Synthesis (WTS) | **Synthesis Engines** | 2D Terrain Scanning / Orbital Timbre Synthesis | Generates audio by scanning a 2D height-field terrain $T(u,v)$ with a closed orbital trajectory $(u(t), v(t))$ at the fundamental frequency $f_0$, producing $s(t) = T(u(t), v(t))$. Orbit types: elliptical, Lissajous (rational/irrational ratios), spiral, line. Terrain types: analytic (saddle/cos-sin), raster (image texture, procedural noise, video), fractal. Bilinear interpolation for raster terrains. DFT mip pyramid anti-aliasing. $\mathcal{O}(1)$ per sample analytic, $\mathcal{O}(1)$ per sample raster (preprocessed). Deterministic per seed, zero-drift safe. Candidate: `sound/synthesis/wave_terrain.py`. |
```

## Line Count

| Stage | Lines |
|---|---|
| Before append | 38622 |
| After append | 38748 |
| Delta | +126 |
| Verified by `wc -l` | Yes |

## Files Created / Modified

| File | Action | Size |
|---|---|---|
| `methods_db.md` | Modified (summary table row + detailed section appended) | +126 lines |
| `sound_method_SP-170_WTS.md` | Created (standalone full write-up) | 14,757 bytes |
| `report_SP-170.md` | Created (this file) | — |
| `_temp_sp170.md` | Created then deleted (append workflow) | — |

## Detailed Section Appended

The detailed section for SP-170 was appended to the end of `methods_db.md` after the SP-169 detailed section. Full content includes:

- **Source**: Gold (1978), Mitsuhashi (1982), Borgonovo & Haus (1986), Comajuncosas, Roads (1996), Soni/Infinite Devices (2026)
- **Layer**: absolute — Sound Production (Synthesis Engines)
- **Description**: 2D terrain scanning with orbital trajectories
- **Technical Mechanics**: Terrain functions (analytic/raster), orbit types (elliptical/circle, Lissajous, spiral, line), bilinear interpolation equations, anti-aliasing (DFT mip pyramid, spatial lowpass, oversampling), computational complexity
- **Musical Elements Framework**: PITCH, RHYTHM, HARMONY, STRUCTURE, TEXTURE table
- **UnitMatrix Integration**: Voices (rows) = independent terrain/orbit per voice with unison stacks; Sections (columns) = terrain switching/morphing; Cells = MIDI note→$f_0$ mapping
- **Pitfalls**: 7 documented pitfalls (aliasing, DC offset, orbit closure, terrain design complexity, interpolation cost, multi-voice CPU load, phase discontinuity)

## Technical Mechanics Summary

**Core equation**: $s(t) = T(u(t), v(t))$

**Key parameters**:
- Terrain function $T$ (analytic: saddle, cos-sin, fractal; raster: image/video with bilinear interpolation)
- Orbit parameters: center $(c_x, c_y)$, radii $(r_x, r_y)$, phase $\phi$, Lissajous ratios (ratioA, ratioB)
- Anti-aliasing: DFT mip pyramid (select mip level by local orbital velocity)
- Complexity: $\mathcal{O}(1)$ per sample (analytic or preprocessed raster)

**Python implementation**: `WaveTerrainOscillator` class with `render(frequency, duration, orbit, params)` method. Supports analytic callables and numpy raster arrays. Bilinear interpolation for raster terrains. All 4 orbit types implemented.

## Quirks & Pitfalls Hit

1. **SP-ID resolution**: The highest SP-ID was 169 (from file listing of `sound_method_SP-169_MFDSWP.md` and `report_SP-169.md`). Summary table only went up to SP-071 in the first 80 lines, but file scans confirmed SP-169 as max.
2. **Patch escape issues**: The first patch attempt failed because the old_string contained `\"` (escaped double quotes from tool serialization) but the file used unescaped `"`. Fixed by using the exact text from `read_file`.
3. **Pipe count inconsistency**: The summary table rows have varying pipe counts (2–4 leading pipes) across different SP entries. The patch changed SP-169 from `||` to `|||` — pre-existing inconsistency maintained.
4. **File resolution**: The `write_file` tool resolves symlinks — writing to `/opt/data/projects/Research/CompositionMethods/` resolves to `/opt/data/repos/musicom/projects/Research/CompositionMethods/`. Both paths work.
5. **SP-169 detailed section placement**: The detailed section for SP-169 starts at line 38399 (not after the summary table row at line 409), because detailed sections are appended chronologically, not inline with the summary table.

## Verification

```
$ grep "SP-170" /opt/data/projects/Research/CompositionMethods/methods_db.md
|||| **SP-170** | Wave Terrain Synthesis (WTS) | ...  (summary table row)
# Wave Terrain Synthesis (WTS) (Method SP-170)  (detailed section header)
```

Both the summary table row and the detailed section are confirmed present.
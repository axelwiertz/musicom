# Report: Method 180 — Spiral Array Center-of-Effect Composition (SACEC)

## Summary

| Field | Value |
|-------|-------|
| Method ID | **180** |
| Name | Spiral Array Center-of-Effect Composition |
| Acronym | SACEC |
| Paradigm | **Rules-Based** |
| Layer | **abstract** |
| One-line Description | Designs tonally coherent pitch pools, chord progressions, and key-area trajectories using Chew's Spiral Array 3D geometric model of tonality with nested helices and Center of Effect Generator (CEG) closed-loop verification. |

## Summary Table Row

```
|| **180** | abstract | Spiral Array Center-of-Effect Composition (SACEC) | **Rules-Based** | Pitch, Harmony, Structure, Texture | Strong (CEG-centroid-guided: HOME = key-spiral anchor region, LIFT = spiral traversal upward in fifths, TENSE = centroid displacement from target key, TURN = return to key-spiral anchor) | Grid-Agnostic (abstract, tick-free; the spiral-array geometry is continuous; concrete instantiation is Grid-Locked) | Meso / CEG Trajectory (per-section key-spiral waypoints; CEG real-time centroid tracking) | $\mathcal{O}(N)$ per CEG step, $\mathcal{O}(N \cdot K)$ full composition | Designs tonally coherent pitch pools, chord progressions, and key-area trajectories using Chew's Spiral Array (2000) — a 3D geometric model of tonality with nested helices for pitch classes, major/minor chords, and major/minor keys. The Center of Effect Generator (CEG) computes the real-time tonal centroid of generated material, enabling closed-loop tonality verification. Each section targets a key-spiral region; chord progressions are paths through chord-space points in the spiral array. Feeds `rules/subset_network.py`. |
```

## File Stats

| Metric | Before | After | Delta |
|--------|--------|-------|-------|
| methods_db.md lines | 41045 | 41340 | +295 |
| Summary table rows | 179 | 180 | +1 |
| Detailed sections | 179 methods + SP methods | 180 methods + SP methods | +1 |

## File Paths

| File | Path |
|------|------|
| Standalone method file | `/opt/data/repos/musicom/projects/Research/CompositionMethods/method_180_SACEC.md` |
| Report file | `/opt/data/repos/musicom/projects/Research/CompositionMethods/report_180.md` |
| Temp file (deleted) | `/opt/data/repos/musicom/projects/Research/CompositionMethods/_temp_method_180.md` |

## Candidate Code Path

`rules/spiral_array_ceg.py` → `rules/subset_network.py` (abstract layer, feeds PatternNetwork for concrete generators).

## Next Free ID

**181**

## Method Section Text (Appended)

The complete method section appended to methods_db.md:

```
### **180** | abstract | Spiral Array Center-of-Effect Composition (SACEC) | **Rules-Based** | Pitch, Harmony, Structure, Texture | Strong (CEG-centroid-guided: HOME = key-spiral anchor region, LIFT = spiral traversal upward in fifths, TENSE = centroid displacement from target key, TURN = return to key-spiral anchor) | Grid-Agnostic (abstract, tick-free; the spiral-array geometry is continuous; concrete instantiation is Grid-Locked) | Meso / CEG Trajectory (per-section key-spiral waypoints; CEG real-time centroid tracking) | $\mathcal{O}(N)$ per CEG step, $\mathcal{O}(N \cdot K)$ full composition | Designs tonally coherent pitch pools, chord progressions, and key-area trajectories using Chew's Spiral Array (2000) — a 3D geometric model of tonality with nested helices for pitch classes, major/minor chords, and major/minor keys. The Center of Effect Generator (CEG) computes the real-time tonal centroid of generated material, enabling closed-loop tonality verification. Each section targets a key-spiral region; chord progressions are paths through chord-space points in the spiral array. Feeds `rules/subset_network.py`. |

### Source

[1] Chew, E. (2000). *Towards a Mathematical Model of Tonality*. PhD thesis, MIT. hdl:1721.1/9139.
[2] Chew, E. (2014). *Mathematical and Computational Modeling of Tonality*. Springer. ISBN 978-1-4614-9474-4.
[3] Herremans, D. & Chew, E. (2017). "MorpheuS." *IEEE Trans. Affective Computing* 10(4): 510–523.
[4] Chuan, C.-H. & Chew, E. (2005). "Polyphonic Audio Key Finding Using the Spiral Array CEG Algorithm." *IEEE ICME*.
[5] Chew, E. & Chen, Y.-C. (2005). "Real-Time Pitch Spelling Using the Spiral Array." *Computer Music Journal* 29(2): 61–76.
[6] Krumhansl, C. L. (1990). *Cognitive Foundations of Musical Pitch*. Oxford University Press.

### Layer
**abstract** — SACEC operates at the composition-plan layer: designs tonally coherent pitch pools, chord progressions, and key-area trajectories. Feeds `rules/subset_network.py`.

### Description
Detailed mathematical description including pitch helix formulation, major/minor chord and key helices as convex combinations, CEG algorithm, tension model (Herremans & Chew 2017), generation algorithm pseudocode, and Python implementation sketch.

### Musical Elements Framework
- **PITCH**: Each pitch class has a unique 3D coordinate on the helix; distances correlate with perceived tonal distance.
- **RHYTHM**: Delegated to downstream concrete generators; CEG time-weighted window provides indirect rhythmic influence.
- **HARMONY**: Primary domain. Chords as convex combinations of pitch coordinates; progressions as paths through chord-space with CEG verification.
- **STRUCTURE**: Key-spiral waypoint sequence defines macro-form; tension trajectory between successive key centers IS the formal arc.
- **TEXTURE**: CEG spread (variance around centroid) provides texture metric; tight cluster = homophonic, wide spread = polyphonic.

### UnitMatrix Integration
- **Voices**: Abstract layer does not assign specific voices; outputs chord vocabulary and pitch pool for concrete layer.
- **Sections**: Each section has key-spiral index, key center (3D), pitch pool, chord progression, CEG distance, duration.
- **Cells**: Each cell receives pitch pool, harmonic function, target chord, CEG constraint.

### Pitfalls
10 pitfalls documented: enharmonic equivalence, profile correlation, weight sensitivity, CEG window size, abstract-to-concrete gap, and distinctions from methods 011, 066, 104, 113, and computational cost.
```

## Classification Details

| Dimension | Classification | Rationale |
|-----------|---------------|-----------|
| Paradigm | **Rules-Based** | Deterministic geometric model with convex combination rules; no randomness, no training, no nature-inspired dynamics |
| Layer | **abstract** | Designs pitch pools and harmonic trajectories; does not emit concrete events |
| Primary Elements | Pitch, Harmony, Structure, Texture | Pitch and harmony are directly modeled by the spiral; structure via key trajectory; texture via CEG spread |
| Tonal Gravity | Strong | CEG provides closed-loop tonality verification; key-spiral anchors enforce HOME/LIFT/TENSE/TURN |
| Metric Binding | Grid-Agnostic | Spiral array is continuous; concrete instantiation is Grid-Locked |
| Memory Depth | Meso / CEG Trajectory | Per-section waypoints with CEG tracking across sections |
| Time Complexity | $\mathcal{O}(N)$ per CEG step | Linear in active pitch count; full composition $\mathcal{O}(N \cdot K)$ |

## Quirks and Pitfalls Hit

1. **File size**: methods_db.md is 41K+ lines and ~5 MB, making reading/editing slow. Used `sed` and `patch` for targeted edits.
2. **Leading pipe inconsistency**: Summary table rows have varying numbers of leading pipes (`|`, `||`, `|||`). Matched the format of adjacent rows.
3. **Merged lines**: At line 40756 (before modification), method 179's last pitfall and the SP-180 header were merged on one line. Appended the new detailed section after the file's end to avoid disturbing this.
4. **Patch uniqueness**: The `patch` tool requires unique `old_string` matches. Used `grep -c` to verify uniqueness before patching.
5. **Symlink resolution**: `/opt/data/projects/Research/CompositionMethods/` is a symlink to `/opt/data/repos/musicom/projects/Research/CompositionMethods/`. All file operations resolve through the symlink.

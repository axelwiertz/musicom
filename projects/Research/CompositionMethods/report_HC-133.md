# Report HC-133: Gagaku Tōgaku Composition — Japanese Imperial Court Music Kangen Craft

**Date**: 2026-12-31
**Layer**: human (→concrete)
**Tradition**: Japanese — Gagaku Tōgaku (Tang-derived instrumental music), Imperial Court, 8th c.–present
**Primary Elements**: TEXTURE, STRUCTURE, PITCH, RHYTHM
**Also Involves**: HARMONY (shō aitake cluster sonorities, emergent), TIMBRE (instrument-specific melodic embellishment)

---

## Method Summary

Gagaku (雅楽, "elegant music") is the world's oldest surviving continuous orchestral court music tradition. The Tōgaku repertoire — originally imported from Tang-dynasty China, Vietnam, and India — deploys eight distinct instruments (three winds, two strings, three percussion) playing simultaneous idiomatic embellishments of a single shared core melody. The composition craft centers on the **jo-ha-kyū** (序破急) aesthetic: a gradual acceleration from slow introduction through developmental middle to rapid conclusion, applied at every structural level.

Key innovation: Gagaku uses a heterophonic texture where ALL instruments derive from ONE melody but each plays a DIFFERENT realization shaped by that instrument's idiomatic constraints. The shō (mouth organ) provides fixed harmony clusters (11 *aitake* chords) that color the melody with sustained tone clusters of 4–6 pitches. No other instrument tradition has a comparable fixed-chord system combined with heterophonic orchestration.

---

## Craft Procedure (Step by Step)

### 1. Mode Selection (Ryō/Ritsu System)
Composer chooses one of 12 modes with specific pentatonic yo-scale subset, pitch center, and season association. The mode determines pitch inventory, permissible shō chords, and cadence formulas.

### 2. Netori Prelude Composition
A short composed (not improvised) prelude in free rhythm. Instruments enter in prescribed order: shō → hichiriki → ryūteki → kakko → biwa → koto, each with a characteristic modal gesture.

### 3. Core Melody Composition
A single skeletal melody using the mode's pentatonic subset — narrow ambitus (≤ octave), stepwise motion with occasional 4th/5th leaps, 4- or 8-bar phrases, always cadencing on the tonic.

### 4. Jo-Ha-Kyū Macro-Form
- **Jo** (序): Free rhythm, slow, all instruments, long sustained shō chords
- **Ha** (破): Nobebyōshi meter (8-bar phrases), moderate tempo, each sub-section opens with ryūteki ōndo solo
- **Kyū** (急): Hayabyōshi meter (4-bar phrases), fast, doubled percussion density

### 5. Instrument-Specific Embellishment
Each instrument receives its own realization:
- **Hichiriki**: Primary melody + microtonal *embai* ornaments, portamento, delayed attacks
- **Ryūteki**: Higher-register florid variation, wider leaps, ōndo solo phrases
- **Shō**: 11 fixed *aitake* chord clusters, *te-utsuri* gradual finger transitions, continuous circular breathing
- **Biwa**: Structural single tones + 4-voice chords at *obachi* synchronization points
- **Koto**: Repetitive *kara-gaeshi* patterns, open-string resonance
- **Kakko**: Fixed pattern per section type, tempo leader, obachi strokes
- **Taiko**: One heavy stroke per obachi
- **Shōko**: Subdivided rhythmic fill

### 6. Formal Design Structures
Nokori-gaku (3-time reduction), jutō (transitional phrase), hanjō (half-point), kandō (added phrase), kaishizuke (return point), kuwae (percussion acceleration), tomode (coda with instrument exit), fuki-nagashi (final held note decay).

### 7. Notation & Transmission
Instrument-specific tablature (shō aitake symbols, hichiriki/ryūteki fingering numbers, percussion pattern names). Primary transmission: rote memorization by ear within hereditary guilds (Tōgi, Abe, Ono clans).

---

## Practitioner Examples

| Practitioner | Role | Key Contribution |
|---|---|---|
| Masatarō Tōgi (1910–1993) | Chief court musician | Taught Hovhaness & Teitelbaum; preserved full Tōgaku repertoire |
| Tōgi clan | Hereditary musicians | Multi-century Imperial Court service |
| Reigakusha ensemble | Contemporary gagaku | Traditional + commissioned new works (*reigaku*) |
| Imperial Household Agency | Institutional | Official court ensemble, Tokyo Imperial Palace |
| Tōru Takemitsu (1930–1996) | Composer | *In an Autumn Garden*, *November Steps* |
| Robert Garfias | Ethnomusicologist | Definitive 1959 study |
| William P. Malm | Ethnomusicologist | *Japanese Music and Musical Instruments* (1959) |

**Key Pieces**: Hyōjō Etenraku (most famous, AABBCCAABB, 3 modes), Nasori (bugaku), Manzairaku (taikyoku, ~8 movements), Ranryō-ō (mask dance)

---

## UnitMatrix Mapping (Musicom Engine)

### Voices (8 instruments)

| Voice | Instrument | Role | Invariant |
|---|---|---|---|
| V0 | Shō | Sustained harmony clusters | 11 fixed aitake chords only |
| V1 | Hichiriki | Primary melody + microtonal ornaments | Core melody pitch skeleton |
| V2 | Ryūteki | Higher-register florid variation | Same core melody |
| V3 | Kakko | Rhythm leader, tempo control | Pattern per section type |
| V4 | Taiko | Structural accent | One stroke per obachi |
| V5 | Shōko | Rhythmic fill | Subdivision pattern |
| V6 | Biwa | Structural punctuation | Single tones + chords at obachi |
| V7 | Koto | Repetitive pattern layer | Simplified melodic pattern |

### Sections

| Section | Meter | Bars | Tempo | Character |
|---|---|---|---|---|
| Netori | Free | — | Very slow | Mode prelude, instruments enter one by one |
| Jo | Free | — | Slow | All instruments, spacious phrasing |
| Ha A/B/C | Nobebyōshi | 8 | Moderate | Ōndo flute solo opens, percussion enters |
| Kyū A/B | Hayabyōshi | 4 | Fast | Doubled obachi density |
| Kuwae | Hayabyōshi 2× | 2 | Very fast | Percussion acceleration before coda |
| Tomode | Free | — | Slowing | Instrument exit order, fuki-nagashi ending |

### Core Rules

```python
RULES = {
    "mode_pitch_set": {"hyōjō": {E4, F♯4, A4, B4, C♯5}, ...},
    "shō_aitake_chords": {11 fixed clusters},
    "nobebyōshi_phrase": 8, "hayabyōshi_phrase": 4,
    "section_order": ["netori","jo","ha_a","ha_b","ha_c","kyū_a","kyū_b","kuwae","tomode"],
    "same_core_melody_all_voices": True,
    "idiomatic_embellishment": True,
    "no_dynamic_variation": True,
    "jo_ha_kyū_tempo_gradient": True,
    "cadence_on_tonic": True,
}
```

---

## Table Row Added

The following row was appended to the Human Composition Methods Framework table in `human_methods_db.md`:

```
| | **HC-133** | human (→concrete) | Gagaku Tōgaku Composition — Japanese Imperial Court Music Kangen Craft (Jo-Ha-Kyū Acceleration Form × 8-Instrument Heterophonic Ensemble × Shō Aitake Fixed Chord Cluster × Netori Mode-Prelude × Nobebyōshi/Hayabyōshi Phrase Structure × Ryō/Ritsu Modal System × Oral Hereditary Guild Transmission) | Japanese — Gagaku Tōgaku (Tang-derived instrumental music), Imperial Court, 8th c.–present; Tokyo Imperial Palace Music Department; hereditary musician guilds (Tōgi clan, Abe clan, Ono clan); UNESCO ICH; scholarship Garfias (1959), Malm (1959), Stanford Gagaku Research Group, Imperial Household Agency | TEXTURE, STRUCTURE, PITCH, RHYTHM | Choose mode → compose netori → compose core melody → set jo-ha-kyū form → compose instrument-specific embellishments → apply formal structures → notate in tablature → transmit orally | Voice 0 = Shō, V1 = Hichiriki, V2 = Ryūteki, V3 = Kakko, V4 = Taiko, V5 = Shōko, V6 = Biwa, V7 = Koto. Sections: Netori → Jo → Ha A/B/C → Kyū A/B → Kuwae → Tomode. Rules: same core melody, idiomatic embellishment, 11 fixed aitake, no dynamics, jo-ha-kyū gradient, A=430 Hz, oral transmission, kakko-led | Masatarō Tōgi, Tōgi clan, Reigakusha, Imperial Household Agency, Tōru Takemitsu, Garfias, Malm | ✅ Documented |
```

---

## Verification

- **HC-133 found in**: `human_method_HC-133_gagaku-togaku-kangen-craft.md` ✓
- **HC-133 found in**: `human_methods_db.md` ✓
- **Next free ID**: **HC-134**

---

## Quirks & Pitfalls

1. **No dynamics**: Gagaku maintains constant volume — expression through ornamentation density, not velocity.
2. **Free rhythm in Jo**: Not metered; model as single long section with variable-duration cells.
3. **Shō chord constraints**: Only 11 possible chords — composer works within this limitation.
4. **Kakko-led, no conductor**: Tempo changes signaled aurally. Model as section-level tempo changes.
5. **Oral transmission**: Notation is incomplete (tablature only) — full specification in performer memory.
6. **A=430 Hz tuning**: MIDI export must account for this offset (not 440/442).
7. **Circular breathing (shō)**: Continuous sustain across section boundaries — no silence between breaths.
8. **Fractal jo-ha-kyū**: Acceleration principle applies at every structural level — piece, section, phrase, note.
9. **Piece length classification**: Taikyoku (great, ~8 movts, rare), Chūkyoku (medium, 2 movts), Shōkyoku (small, 2 short movts).
10. **No conductor**: Ensemble coordination is entirely aural — each musician listens for kakko cues.

---

## Files

| File | Path |
|---|---|
| Detail file | `/opt/data/projects/Research/CompositionMethods/human_method_HC-133_gagaku-togaku-kangen-craft.md` |
| Report file | `/opt/data/projects/Research/CompositionMethods/report_HC-133.md` |
| Database | `/opt/data/projects/Research/CompositionMethods/human_methods_db.md` |
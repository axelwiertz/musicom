# HC-107 — Sardinian Cantu a Tenore (Overtone Polyphonic Pastoral Song Craft)

## Description

Cantu a Tenore (Sardinian: *su tenòre*, *su cuncòrdu*; Italian: *canto a tenore*) is a four-voice male polyphonic singing tradition from the Barbagia region of Sardinia, Italy, rooted in the island's pastoral culture. Its defining feature is the use of **guttural/overtone singing** in the two lower voices (bassu and contra), which produce a rich, sustained harmonic drone while the lead voice (boghe) chants poetic texts and the mesu boghe weaves a mid-register line. The tradition is entirely oral — no notation, no conductor — and the four singers stand in a close circle. UNESCO proclaimed it a Masterpiece of the Oral and Intangible Heritage of Humanity in 2005 (inscribed 2008).

## Layer Classification

**Layer: human → concrete (target when implemented)**
The human craft of Cantu a Tenore is entirely oral/aural: singers learn by ear from childhood, compose new texts extemporaneously, and coordinate entry/exit by gesture and breath. The UnitMatrix concretizes this as a four-voice choral arrangement with fixed harmonic intervals (bassu = boghe unison; contra = +P5 above bassu) and a solo+drone+fill texture.

## Craft Procedure (How the Human Does It)

### 1. Apprenticeship — Learn by Ear in Community
- Boys absorb the repertoire from infancy in village bars (*su zilleri*), at sheepshearings, weddings, and festivals.
- No formal notation or theory — internalize the bassu's guttural technique (laryngeal constriction producing a rich overtone spectrum) and the contra's P5-above guttural line.
- Learn the mesu boghe (regular voice, mid-register) and the boghe (regular voice, solo lead).
- Village identity is paramount: each village's tenore is immediately recognizable by its specific timbral blend, entry timing, and ornamentation.

### 2. Choose the Poetic Genre & Text
- **Mutos**: short improvised poetic quatrains (octosyllabic), typically amorous, satirical, or political. The most common form for spontaneous performance.
- **Mutettus**: similar to mutos but shorter, often with refrain lines.
- **Gosos**: devotional/religious songs in praise of saints, longer, more structured.
- **Ballos**: dance songs with a regular rhythmic pulse.
- **Boche 'e notte** ("voice of the night"): serenade form, slow and lyrical.
- The boghe (lead) composes or recalls a Sardinian-language poem fitting the occasion. The text is the sole composed element — the harmonic framework is traditional and fixed per village.

### 3. Form the Circle & Begin
- Four men stand facing inward in a close circle, heads nearly touching — this physical proximity is essential for blend and cueing.
- The **boghe** starts alone: sings the first poetic line monodically, establishing the pitch center and mode.
- The boghe signals the others to enter with a nod, a breath, or a slight body movement.
- The **bassu** enters on the same pitch as the boghe's last note, using guttural technique (laryngeal constriction, low fundamental with strong overtone series).
- The **contra** enters a perfect fifth above the bassu, also guttural.
- The **mesu boghe** enters last, in a regular (non-guttural) mid-register voice, filling the texture between boghe and contra.

### 4. Maintain the Harmonic Framework
- The bassu holds the drone pitch (same as boghe's sung pitch, continuously sustained with guttural timbre).
- The contra holds the fifth above, also sustained with guttural timbre.
- Together, bassu + contra produce a rich overtone spectrum — the fundamental and its harmonics create the characteristic "drone chord."
- The mesu boghe sings a regular mid-voice line that follows the boghe's contour at a variable interval (typically a 3rd or 4th below).
- The boghe carries the poetic text, ornamenting with melismas, vibrato, and dynamic swells.

### 5. Shape the Form
- The boghe's poetic line determines the phrase structure: each line of verse is one musical phrase.
- Between phrases, the drone voices (bassu + contra) sustain continuously — there is no silence.
- The mesu boghe pauses or breathes at phrase boundaries, re-entering with the boghe.
- At the end of the song, all voices converge on the tonic and sustain, then cut off together on a visual cue from the boghe.

### 6. Village-Specific Variation
- Each village has its own timing of entry points, ornamentation style, and timbral ideal.
- The same poetic text sung by tenores from different villages will sound markedly different — the village identity is encoded in the execution, not the text.
- The tradition distinguishes between **tenore** (profane, guttural) and **cuncordu** (sacred, regular voices) — the latter used in church contexts with Latin texts.

## Practitioner Examples

| Practitioner Group | Region | Notable Characteristics |
|---|---|---|
| **Tenores di Bitti** "Mialinu Pira" | Bitti (Nuoro) | Most internationally renowned; documented on numerous recordings; precise guttural blend |
| **Tenore de Orosei** | Orosei (Nuoro) | Known for clear, resonant bassu and tight ensemble |
| **Tenore di Oniferi** | Oniferi (Nuoro) | Distinctive regional timbre, broader repertoire |
| **Tenores di Neoneli** | Neoneli (Oristano) | Represent the western Barbagia style |
| **Tenore de Orgosolo** | Orgosolo (Nuoro) | Raw, powerful guttural style; deeply traditional |
| **Tenore "Su Cuncordu" de Orosei** | Orosei | Sacred cuncordu style (regular voices, no guttural) |
| **Remundu Piras** | Bitti | Legendary boghe (lead singer) of Tenores di Bitti |

## UnitMatrix Integration

### Voices

| Voice | Role | Instrument (UnitMatrix) | Description |
|---|---|---|---|
| V0 | **Boghe / Oche** | Lead vocal (solo) | Carries the poetic text; establishes pitch center; melismatic ornamentation; regular (non-guttural) voice. The composer's authored element. |
| V1 | **Mesu Boghe** | Mid-voice support | Regular voice; follows boghe's contour at a 3rd/4th below; fills mid-register; breathes at phrase boundaries. |
| V2 | **Contra** | Guttural overtone (P5) | Sings a perfect fifth above bassu; laryngeal constriction technique; rich overtone spectrum; sustained continuously. |
| V3 | **Bassu** | Guttural drone (fundamental) | Same pitch as boghe's tonic; lowest fundamental; laryngeal constriction; richest overtone content; sustained continuously. |

### Sections

| Section | Description | Duration | Entry Pattern |
|---|---|---|---|
| S0 | **Boghe Solo** (incipit) | 1–2 poetic lines | Boghe alone, monodic, establishes mode |
| S1 | **Full Ensemble** (body) | 4–8 poetic lines | All 4 voices entered, full drone texture |
| S2 | **Phrase Cycles** (repeated per line) | Variable (per verse line) | Boghe declaims → drone sustains → mesu boghe follows → all converge on tonic |
| S3 | **Cadence / Cut-off** | Final sustained chord | All voices converge on tonic; cut on visual cue |

### Rules (UnitMatrix Encoding)

1. **Drone Invariance Rule**: Bassu and Contra are sustained continuously once entered — they NEVER rest between phrases. Their notes are the same fundamental pitch (bassu) and its P5 (contra) for the duration of the song.
2. **Guttural Timbre Rule**: Bassu and Contra use laryngeal constriction (guttural technique) producing strong upper harmonics. Mesu boghe and boghe use regular (non-guttural) voice.
3. **Entry Sequencing Rule**: Boghe → Bassu → Contra → Mesu Boghe. Each voice enters on a cue from the preceding voice. No voice enters before its turn.
4. **Pitch Identity Rule**: Bassu sings the same fundamental pitch as the boghe's sung note. Contra sings exactly P5 above bassu. Mesu boghe follows boghe's contour at a variable interval (3rd or 4th below).
5. **Text-Only Composition Rule**: Only the poetic text is composed anew; the harmonic framework (drone intervals, entry sequence, phrase structure) is traditional and village-specific.
6. **Phrase Coincidence Rule**: The boghe's poetic line determines phrase boundaries. Between lines, the drone voices (V2, V3) sustain without break. The mesu boghe (V1) breathes at line ends.
7. **Convergence Rule**: At song end, all voices converge on the tonic fundamental. The cut-off is simultaneous on a visual cue (head nod from boghe).
8. **Village Identity Rule**: Entry timing, ornamentation style, and timbral blend are village-specific. The same text sung by different village tenores produces different concrete realizations.

### Musical Elements Framework

| Element | Application |
|---|---|
| **PITCH** | Fixed drone on tonic (bassu) + P5 (contra). Boghe melody is conjunct, narrow ambitus (typically ≤6th). Modal, not functional-harmonic. Overtones from guttural technique create spectral richness. |
| **RHYTHM** | Free/unmetered in serenades (boche 'e notte); regular dance pulse in ballos. No strict meter — phrase duration follows the poetic line. |
| **HARMONY** | Emergent from drone intervals: tonic (bassu) + P5 (contra) + variable 3rd/4th (mesu boghe) + boghe melody. No functional harmony — vertical sonorities are incidental overtone products. |
| **STRUCTURE** | Boghe solo incipit → full ensemble → phrase cycles → cadential convergence. Text determines form: each verse line = one musical phrase. |
| **TEXTURE** | 1+3 stratification: one lead (boghe, regular voice) + three support voices (bassu guttural, contra guttural, mesu boghe regular). The two guttural voices produce a continuous overtone drone. |

## Quirks & Pitfalls

- **No notation**: The tradition is entirely oral — there is no authoritative score. Any transcription is a reduction; the real craft lives in the body memory of the singers.
- **Guttural technique is fragile**: Proper bassu and contra require years of vocal training to produce the stable overtone spectrum without damaging the larynx. Most UnitMatrix implementations would need a spectral/timbral approximation rather than pure pitch.
- **Village identity matters**: A generic "tenore" is meaningless. The craft is hyper-local. The same poetic text sung in Bitti vs Orgosolo vs Oniferi produces completely different performances.
- **Pitch is flexible**: The boghe may drift slightly over the course of a song; the bassu and contra track it in real time. A UnitMatrix with fixed absolute pitches would miss this organic drift.
- **Not a round**: Despite some descriptions comparing it to a round, the voices enter at staggered times but then sustain simultaneously — it is NOT a phased canon.
- **Sacred vs profane**: Cuncordu (sacred, regular voices) and tenore (profane, guttural) are distinct sub-traditions. This entry covers the tenore form specifically.
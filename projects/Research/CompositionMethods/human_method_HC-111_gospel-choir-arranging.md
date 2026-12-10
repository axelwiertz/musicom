# HC-111 — African-American Gospel Choir Arranging (Climactic Modulation Stack & Call-Response Sectional Architecture)

**ID:** HC-111
**Layer:** human (→concrete) — target when implemented in UnitMatrix
**Tradition:** African-American Gospel (USA, ~1930s–present)
**UNESCO Context:** Rooted in African-American spiritual tradition; NCGCC (National Convention of Gospel Choirs and Choruses) founded 1930 by Thomas Dorsey; GMWA (Gospel Music Workshop of America) founded 1967 by James Cleveland

## Description

African-American Gospel Choir arranging is a distinctly human vocal craft built around **call-and-response architecture, climactic stepwise modulation stacking, SATB layering, and the vamp—tag—amen release structure**. Unlike classical choral arranging, gospel voices are not scored in a fixed closed-position SATB grid; parts cross, falsetto tenors leap above altos, basses walk up to roots, and the Hammond B3 organ fills every gap. The arrangement is designed to build emotional intensity across a single crescendo arc: the song rises by whole-step modulation every 8–16 bars, density and register increase monotonically, and the climax arrives as a stretched Vsus4 resolving to I over a tambourine‑driven "scream" or "tag."

## Craft Steps (how the human arranger executes it)

### 0. Key & Tempo
- Choose key comfortable for male/female voices collectively (Bb major, Eb major, F major most common)
- Set tempo: hymns 60–80 BPM, traditional choir 80–110, shout gospel 120–160

### 1. Compose the Call (Soloist Line)
- Write a short melodic phrase (4–8 bars) in a speech-derived, declamatory style
- Place the verse in a narrow register (5th–octave range) to keep it "conversational"
- Add blue-note/evangelist bends, slides, half-moan delivery (James Cleveland's half-spoken style)

### 2. Compose the Response (Choir Chorus)
- Write a 2–4 bar confirmatory phrase that answers the call
- Response is shorter, higher in register, and harmonized in SATB
- Parallel 3rds/6ths between soprano and alto; tenors either double soprano at octave or add falsetto descant
- Bass walks root–3rd–5th or root–5th–octave in quarter notes

### 3. SATB Voicing Rules
- **Soprano** = melody + ornament (slides, bends, melisma on emotional words)
- **Alto** = fills 3rds/6ths below soprano; may cross above at phrase ends
- **Tenor** = falsetto descant (C4–G5), often the most mobile part; leaps above soprano at climax
- **Bass** = root/5th walk, syncopated anticipation leading into downbeats

### 4. Chorus Arch — Modulation Stack
- First chorus at original key, full choir
- Second chorus: modulate **up a whole step** (I→II), same harmonic structure transposed
- Third chorus: modulate up another whole step
- Each modulation = arrangement gets **louder + denser + higher register**
- Use Vsus4 → V7 → I as the modulation pivot (Vsus4 creates maximum tension, the choir holds it, then resolves)

### 5. Vamp Section (Climactic Build)
- Reduce harmony to a 2–4 chord loop — typically I–bVII–IV–I (mixolydian feel) or im–bVII–iv–V (minor)
- Repeat loop indefinitely; soloist improvises over it
- Choir sings fixed pad ("ohhh" or "yeah") on chords
- Tambourine intensifies: continuous 8th notes, then 16th note roll at peak
- Director cues each 4- or 8-bar phrase to escalate: "Take it up one more time!"

### 6. Tag / Scream
- Stop the vamp on a Vsus4 chord
- Hold it with a ritardando (marking time, "stretch the moment")
- Soloist or lead soprano "screams" (high register cry) over the held Vsus4
- Resolve to I on a downbeat with crash cymbal / tambourine slam
- Follow with: sung "Amen" cadence (IV–I)

### 7. Instrumental Layer
- **Hammond B3 organ**: continuous fills between vocal phrases, Leslie rotary effect, glissando runs
- **Piano**: left-hand rootless voicings, right-hand arpeggios/fills
- **Bass guitar**: rhythmic root–5th line, anticipates downbeats
- **Drums**: kick 1&3, snare/clap 2&4, hi‑hat 8th notes
- **Tambourine** (critical): continuous 8th notes throughout the entire song — never stops

### 8. Form Assembly

```
S0 — Spoken Intro (solo voice + organ pad, unmetered testimonial)
   → 4–8 bars, no percussion
S1 — Slow Verse (solo call + sparse piano/organ, half‑sung half‑spoken)
   → 8–16 bars
S2 — Chorus 1 (full choir + rhythm section, original key)
   → 8–16 bars
S3 — Modulation 1 (Vsus4 → V7 → I up a whole step)
S4 — Chorus 2 (same harmonic structure, +1 step, louder)
   → 8–16 bars
S5 — Modulation 2 (another whole step)
S6 — Chorus 3 (peak volume/register, may modulate again)
   → 8–16 bars
S7 — Bridge / Devotional Spoken (optional stripped section)
   → 4–8 bars
S8 — Vamp (I–bVII–IV–I or similar loop, repeat ad lib, soloist improvises)
   → 4–32+ bars, building
S9 — Tag / Scream (Vsus4 held, ritardando, soprano cry)
   → 2–4 bars
S10 — Amen Cadence (IV–I, closing)
   → 2–4 bars
```

## Practitioner Examples

- **Rev. James Cleveland** (1931–1991) — "Peace Be Still" (1962), "Where is Your Faith" — pioneered spoken intro, vamp modulation stack, mass choir arranging. Founder of GMWA (1967).
- **Thomas A. Dorsey** (1899–1993) — "Take My Hand, Precious Lord", "Peace in the Valley" — father of gospel music, brought blues form into church.
- **Mahalia Jackson** (1911–1972) — "How I Got Over", "Move On Up a Little Higher" — defined gospel vocal soloist role.
- **Dr. Charles G. Hayes** (& The Warriors / Cosmopolitan Church of Prayer) — "Work It Out" — peak shout gospel arranging, tambourine-driven climax.
- **Mattie Moss Clark** (1925–1994) — Southwest Michigan State Choir — pioneered 3‑part female vocal arranging and choir modulation building.
- **Andraé Crouch** (1942–2015) — "Through It All", "The Blood" — blended gospel with soul/contemporary, intricate multi‑voice arrangements.
- **Kirk Franklin** (b. 1970) — "Stomp", "Revolution" — modernized gospel with hip‑hop, kept modulation-stack and vamp architecture.
- **Hezekiah Walker** (& Love Fellowship Choir) — "I'll Make It", "Grateful" — pure traditional SATB modulation build, contemporary mass choir.

## UnitMatrix Integration

### Voices

| Voice | Role | Instrument (Musicom) | Description |
|-------|------|------|-------------|
| Voice 0 | Hammond B3 / Piano spine | Drawbar Organ / Acoustic Grand Piano | Continuous harmonic fill, fills between vocal phrases, left‑hand roots, right‑hand chords; invariant timekeeper |
| Voice 1 | Bass guitar | Electric Bass (Finger) | Root–5th–octave walking line, anticipates downbeats, off‑beat syncopation |
| Voice 2 | Lead Soloist | Soprano Sax / Lead Synth (marker) | The call phrase, speech‑derived melody, narrow register (5th–octave), bends/slides |
| Voice 3 | Choir Soprano | Voice Oohs / Choir Aahs | The sung response top line, parallel 3rds/6ths with Alto, held pad during vamp |
| Voice 4 | Choir Alto | Voice Oohs / Choir Aahs | 3rd/6th below soprano, fills chord tones, crosses above soprano at phrase ends |
| Voice 5 | Choir Tenor | Voice Oohs / Choir Aahs | Falsetto descant (mobile), octave +3rd above soprano at climax; most mobile part |
| Voice 6 | Choir Bass | Voice Oohs / Choir Aahs | Root/5th walk, mirrors bass guitar at octave, pedal during modulation pivot |
| Voice 7 | Percussion / Tambourine | Drumset + Tambourine | Tambourine continuous 8ths (invariant), kick 1&3, snare/clap 2&4 |

### Sections

| Section | Bars (4/4) | Character | Active Voices |
|---------|-----------|-----------|---------------|
| S0 — Spoken Intro | 2–4 | Unmetered solo voice + organ pad, no rhythm section | V0 (sparse), V2 (spoken) |
| S1 — Verse | 8–16 | Slower, speech‑like call, sparse response | V0, V1 (soft), V2 (call), V3+V4 (soft response) |
| S2 — Chorus 1 | 8–16 | Full choir, original key, moderate dynamics | All voices |
| S3 — Modulation 1 | 1–2 | Vsus4 → V7 → I up a whole step (transition) | V0, V6 (pedal), V3+V4+V5 (hold) |
| S4 — Chorus 2 | 8–16 | +1 step, louder, higher register | All voices, dynamics increase |
| S5 — Modulation 2 | 1–2 | Another whole step | V0, V6, V3+V4+V5 |
| S6 — Chorus 3 | 8–16 | Peak register/volume | All voices, max density |
| S7 — Bridge | 4–8 | Optional stripped‑down devotional section | V2 solo, V0 organ only |
| S8 — Vamp | 4–32+ | I–bVII–IV–I loop, repeat ad lib | All voices; V2 improvises, V3-V6 hold pads, V7 max intensity |
| S9 — Tag / Scream | 2–4 | Vsus4 held, ritardando | V0+V7 (mallet roll), V3+V4+V5 (hold sus), V2 cry |
| S10 — Amen | 2 | IV → I | All voices, full stop |

### Rules

1. **Call-response interlock** — V2 (soloist) and V3+V4+V5+V6 (choir) never overlap; response enters after call ends (exception: vamp overlays)
2. **Modulation branch** — each section S3 → S4, S5 → S6 transposes entire pitch content by +2 semitones (whole step); V0+V1 must follow
3. **Tambourine invariance** — V7 tambourine continuous 8th notes, never rests, never syncopates; kick 1&3, snare/clap 2&4 invariant through S2–S8
4. **Soprano–Alto coupling** — V4 (alto) stays within a 3rd/6th of V3 (soprano); crossing allowed only at phrase ends
5. **Tenor upper limit** — V5 (tenor) with-in soprano register (C4–G5), may leap above V3 at climax (S6 onward)
6. **Bass–guitar unison** — V6 (choir bass) mirrors V1 (bass guitar) at octave; when V1 plays E2, V6 sings E3
7. **Vamp gate** — V8 (vamp) section only activates when conductor/cue triggers it (programmed as repeat count or user input)
8. **Amen exit** — last section always IV → I, no elision, full fermata on I
9. **Density monotonic** — across S0→S9, number of active voices, register height, and dynamic level increase monotonically (no section is quieter than the one before)
10. **Organ fill rule** — V0 organ plays between vocal phrases only, never simultaneously with V2/V3 call (except sustained pads during response)

## References

- Boyer, Horace Clarence. *How Sweet the Sound: The Golden Age of Gospel*. Washington, DC: Elliott & Clark, 1995.
- Heilbut, Anthony. *The Gospel Sound: Good News and Bad Times*. 25th ed. New York: Limelight Editions, 2004.
- Darden, Robert. *People Get Ready!: A New History of Black Gospel Music*. New York: Continuum, 2004.
- Jackson, Jerma A. *Singing in My Soul: Black Gospel Music in a Secular Age*. Chapel Hill: University of North Carolina Press, 2004.
- Carnegie Hall Timeline of African American Music — Gospel Choir (timeline.carnegiehall.org)
- BeatKey.app — *How to Make Gospel Music* — production guide (technical craft reference)
- Brewminate — *People Get Ready: African American Gospel Music and the Sound of Liberation* (2026)

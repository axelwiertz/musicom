# -*- coding: utf-8 -*-
"""337-lsystem-chorale-suite — engine extension of 068-lsystem-chorale.

Source: 068-lsystem-chorale (Experimental, Method 019 L-System, A minor).
Source identity preserved: Fibonacci-word L-system (axiom "A", rules
{A:AB, B:A}, 6 iterations -> 21 symbols), symbol semantics A -> +2 semitones /
quarter, B -> -2 semitones / eighth, A-minor SATB block chorale, 76 BPM.

The source already passed the engine standards (UnitMatrixComposer, zero-drift,
grid-clean, two-phase, provenance) but was MISSING index.html — the single
audit failure. This is therefore an EXTENSION (not a from-scratch redesign):
the compliant material becomes the DNA seed for a LONGER (16 bars vs 8), more
varied (7 variation techniques vs 1 statement) rework.

Two-phase architecture (mandatory):
  Phase 1: raw generative draft (Fibonacci-word chromatic walk, jittered
           off-grid onsets, unquantized pitch, single voice) -> -phase1.mid
  Phase 2: musicom rules post-process: per-bar chord-tone quantization
           (floor t//BAR), rhythm-grid snap (120/240), register enforcement,
           dedup -> -perfect.mid + -humanized.mid (export_dual).

Form: 8 sections x 2 bars = 16 bars (A minor, 4/4, 76 BPM).
Per-section harmonic regions: Intro i-i, VerseA i-v, VerseB iv-i, Chorus
III-VI, Bridge VI-iv, Dev ii-v, Chorus2 III-VII, Coda v-i.

Variation techniques applied across sections:
  1. Pitch INVERSION      -> VerseB  (A:-2 / B:+2, contour mirror)
  2. RETROGRADE           -> Bridge  (Fibonacci word reversed)
  3. Register TRANSPOSE   -> Chorus +12 (lift), Chorus2 +7 (voicing shift),
                               Coda -12 (drop) — pre-quantization register moves
  4. DIMINUTION (density) -> Dev     (note durations halved + 8th pulse)
  5. AUGMENTATION         -> Chorus2 (note durations doubled)
  6. Rhythmic TEXTURE     -> Coda    (whole/half-note sparse vs quarter/eighth)
  7. Bass COUNTERMOTION   -> all     (root -> fifth half-note walk; Dev pulse)
"""
import os
import hashlib
import random

from structures import MusicEvent, MusicUnit, MidiInstrument, MidiPercussion
from workflows.unitmatrix_composer import UnitMatrixComposer
from visualization.grid import write_grid_visualization
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.humanize import export_dual
from sound.generators.event_core import LSystemCore

# --- meter / timing -----------------------------------------------------
TPB = 480           # ticks per beat (4/4)
BPB = 4             # beats per bar
BAR = TPB * BPB     # 1920 ticks / bar
BPM = 76
QUARTER = TPB       # 480
EIGHTH = TPB // 2   # 240
SIXTEENTH = TPB // 4  # 120
HALF = 2 * TPB      # 960
WHOLE = 4 * TPB     # 1920

# --- key / scale: A natural minor (aeolian) -----------------------------
KEY_NAME = "A minor (aeolian)"
KEY_ROOT_PC = 9
AEOLIAN_OFFSET = [0, 2, 3, 5, 7, 8, 10]       # semitones above A per degree index
KEY_PCS = set((9 + o) % 12 for o in AEOLIAN_OFFSET)  # {9,11,0,2,4,5,7}

# degree index (0..6) -> (semitone offset from A, quality, roman)
DEGREE = {
    0: (0,  'min', 'i'),
    1: (2,  'dim', 'ii-deg'),
    2: (3,  'maj', 'III'),
    3: (5,  'min', 'iv'),
    4: (7,  'min', 'v'),
    5: (8,  'maj', 'VI'),
    6: (10, 'maj', 'VII'),
}
# triad intervals BY QUALITY (dim uses +6 for the fifth — never +7)
QUALITY_IV = {'maj': (0, 4, 7), 'min': (0, 3, 7), 'dim': (0, 3, 6)}


def chord_tone_pcs(deg):
    off, qual, _r = DEGREE[deg]
    root_pc = (9 + off) % 12
    return set((root_pc + iv) % 12 for iv in QUALITY_IV[qual])


def quantize_to_chord(note_midi, deg):
    """Nearest chord tone of `deg` to `note_midi` (same octave vicinity)."""
    cts = chord_tone_pcs(deg)
    if note_midi % 12 in cts:
        return note_midi
    for delta in range(1, 7):
        for s in (delta, -delta):
            cand = note_midi + s
            if cand % 12 in cts:
                return cand
    return note_midi


# --- L-system raw material (identical to source identity) ----------------
LSYS_AXIOM = "A"
LSYS_RULES = {"A": "AB", "B": "A"}
LSYS_ITERATIONS = 6
PITCH_UP, PITCH_DOWN = 2, -2
START_PITCH = 69        # A4
PITCH_LO, PITCH_HI = 55, 84

# --- form: 8 sections x 2 bars -------------------------------------------
# (name, per-bar degrees [2], variation, transpose_semitones, lead_rhythm, texture)
SECTIONS = [
    ("Intro",   [0, 0], "statement",  0,  "normal",      "normal"),
    ("VerseA",  [0, 4], "statement",  0,  "normal",      "normal"),
    ("VerseB",  [4, 0], "inversion",  0,  "normal",      "normal"),
    ("Chorus",  [2, 5], "statement",  12, "normal",      "normal"),
    ("Bridge",  [5, 3], "retrograde", 0,  "normal",      "normal"),
    ("Dev",     [1, 4], "statement",  0,  "diminution",  "pulse"),
    ("Chorus2", [2, 6], "statement",  7,  "augmentation", "normal"),
    ("Coda",    [4, 0], "statement", -12, "sparse",      "sparse"),
]
N_SECTIONS = len(SECTIONS)
BARS_PER_SECTION = 2
SECTION_TICKS = BAR * BARS_PER_SECTION          # 3840
TOTAL_TICKS = SECTION_TICKS * N_SECTIONS        # 30720 (16 bars)
DEGREE_BY_BAR = [d for (_n, prog, _v, _t, _r, _x) in SECTIONS for d in prog]


def rhythm_params(style):
    # returns (durA, durB) — 'A' symbol duration, 'B' symbol duration
    if style == "normal":
        return QUARTER, EIGHTH
    if style == "diminution":
        return EIGHTH, SIXTEENTH
    if style == "augmentation":
        return HALF, QUARTER
    if style == "sparse":
        return WHOLE, HALF
    raise ValueError(style)


def clamp_add_landmark(events, section_ticks):
    for e in events:
        if e.start_tick < 0:
            e.start_tick = 0
        if e.end_tick > section_ticks:
            e.end_tick = section_ticks
        if e.start_tick > section_ticks:
            e.start_tick = section_ticks - 10
    events.append(MusicEvent(pitch=0, volume=0,
                             start_tick=section_ticks - 10,
                             end_tick=section_ticks))
    return MusicUnit(events=events)


def snap_and_dedup(events, section_ticks):
    """Snap every onset to the 120/240 grid and dedup (start, pitch) longest."""
    snapped = []
    for e in events:
        s = int(round(e.start_tick / 120.0)) * 120
        d = e.end_tick - e.start_tick
        s = max(0, min(section_ticks - 120, s))
        end = min(section_ticks, s + d)
        if end > s:
            snapped.append((s, e.pitch, e.volume, end))
    snapped.sort(key=lambda x: (x[0], x[1]))
    out = []
    for s, p, v, end in snapped:
        if out and out[-1][0] == s and out[-1][1] == p:
            out[-1] = (s, p, v, max(out[-1][3], end))   # keep longest
        else:
            out.append((s, p, v, end))
    return [MusicEvent(pitch=p, volume=v, start_tick=s, end_tick=end)
            for (s, p, v, end) in out]


# --- Phase 2 voice builders (events are SECTION-LOCAL ticks) -------------

def build_soprano(si):
    _n, _p, variation, trans, rstyle, _x = SECTIONS[si]
    durA, durB = rhythm_params(rstyle)
    # retrograde -> reversed word; inversion -> negated step direction
    rev = variation == "retrograde"
    direction = -1 if variation == "inversion" else 1
    word = WORD[::-1] if rev else WORD
    pitch = START_PITCH + trans
    pitch = max(PITCH_LO, min(PITCH_HI, pitch))
    tick = 0
    k = 0
    events = []
    while tick < SECTION_TICKS and k < 600:
        sym = word[k % len(word)]
        step = (PITCH_UP if sym == "A" else PITCH_DOWN) * direction
        dur = durA if sym == "A" else durB
        pitch = max(PITCH_LO, min(PITCH_HI, pitch + step))
        end = tick + dur
        if end > tick:
            bar = min(tick // BAR, BARS_PER_SECTION - 1)
            deg = DEGREE_BY_BAR[si * BARS_PER_SECTION + bar]
            q = quantize_to_chord(pitch, deg)
            q = max(57, min(96, q))
            events.append(MusicEvent(pitch=q, volume=88,
                                     start_tick=tick, end_tick=end))
        tick = end
        k += 1
    events = snap_and_dedup(events, SECTION_TICKS)
    return clamp_add_landmark(events, SECTION_TICKS)


def _voiced(deg):
    off, qual, _r = DEGREE[deg]
    root = 45 + off                # A2 = 45 anchor
    third = root + QUALITY_IV[qual][1]
    fifth = root + QUALITY_IV[qual][2]
    return root, third, fifth, qual


def build_bass(si):
    _n, degrees, _v, _t, _r, texture = SECTIONS[si]
    events = []
    for b in range(BARS_PER_SECTION):
        deg = degrees[b]
        root, _third, fifth, _q = _voiced(deg)
        t0 = b * BAR
        if texture == "sparse":
            events.append(MusicEvent(pitch=root - 12, volume=78,
                                     start_tick=t0, end_tick=t0 + BAR))
        else:
            events.append(MusicEvent(pitch=root - 12, volume=80,
                                     start_tick=t0, end_tick=t0 + HALF))
            events.append(MusicEvent(pitch=fifth - 12, volume=74,
                                     start_tick=t0 + HALF, end_tick=t0 + BAR))
    return clamp_add_landmark(events, SECTION_TICKS)


def build_tenor(si):
    _n, degrees, _v, _t, _r, texture = SECTIONS[si]
    events = []
    for b in range(BARS_PER_SECTION):
        deg = degrees[b]
        root, third, fifth, _q = _voiced(deg)
        t0 = b * BAR
        if texture == "pulse":      # Dev: eighth-note root pulse (density)
            for i in range(8):
                events.append(MusicEvent(pitch=root, volume=66,
                                         start_tick=t0 + i * EIGHTH,
                                         end_tick=t0 + i * EIGHTH + EIGHTH))
        elif texture == "sparse":
            events.append(MusicEvent(pitch=fifth + 12, volume=62,
                                     start_tick=t0, end_tick=t0 + BAR))
        else:
            events.append(MusicEvent(pitch=fifth + 12, volume=64,
                                     start_tick=t0, end_tick=t0 + BAR))
    return clamp_add_landmark(events, SECTION_TICKS)


def build_alto(si):
    _n, degrees, _v, _t, _r, texture = SECTIONS[si]
    events = []
    for b in range(BARS_PER_SECTION):
        deg = degrees[b]
        root, third, fifth, _q = _voiced(deg)
        t0 = b * BAR
        if texture == "pulse":      # Dev: eighth-note third pulse (density)
            for i in range(8):
                events.append(MusicEvent(pitch=third + 12, volume=66,
                                         start_tick=t0 + i * EIGHTH,
                                         end_tick=t0 + i * EIGHTH + EIGHTH))
        elif texture == "sparse":
            events.append(MusicEvent(pitch=third + 12, volume=62,
                                     start_tick=t0, end_tick=t0 + BAR))
        else:
            events.append(MusicEvent(pitch=third + 12, volume=64,
                                     start_tick=t0, end_tick=t0 + BAR))
    return clamp_add_landmark(events, SECTION_TICKS)


def build_drums(si):
    _n, _p, _v, _t, _r, texture = SECTIONS[si]
    events = []
    if texture == "sparse":
        return clamp_add_landmark(events, SECTION_TICKS)   # silent coda
    active = si >= 2            # kick from VerseB onward
    dense = si >= 5             # Dev + Chorus2 get off-beat claves
    for b in range(BARS_PER_SECTION):
        t0 = b * BAR
        if active:
            events.append(MusicEvent(pitch=MidiPercussion.BASS_DRUM, volume=60,
                                     start_tick=t0, end_tick=t0 + SIXTEENTH))
            events.append(MusicEvent(pitch=MidiPercussion.BASS_DRUM, volume=48,
                                     start_tick=t0 + HALF,
                                     end_tick=t0 + HALF + SIXTEENTH))
        if dense:
            events.append(MusicEvent(pitch=MidiPercussion.CLAVES, volume=52,
                                     start_tick=t0 + EIGHTH * 3,
                                     end_tick=t0 + EIGHTH * 3 + SIXTEENTH))
            events.append(MusicEvent(pitch=MidiPercussion.CLAVES, volume=52,
                                     start_tick=t0 + EIGHTH * 7,
                                     end_tick=t0 + EIGHTH * 7 + SIXTEENTH))
    return clamp_add_landmark(events, SECTION_TICKS)


# --- Phase 1: raw generative draft (Method 019, pre-rules) ---------------

def raw_phase1_events(seed=337001):
    rng = random.Random(seed)
    events = []
    pitch = START_PITCH
    tick = 0
    k = 0
    while tick < TOTAL_TICKS and k < 4000:
        sym = WORD[k % len(WORD)]
        step = PITCH_UP if sym == "A" else PITCH_DOWN
        dur = (QUARTER if sym == "A" else EIGHTH) + rng.randint(-60, 60)
        dur = max(40, dur)
        onset = max(0, tick + rng.randint(-30, 30))
        pitch = max(PITCH_LO, min(PITCH_HI, pitch + step))
        end = min(TOTAL_TICKS, onset + dur)
        if end > onset:
            events.append(MusicEvent(pitch=pitch, volume=80,
                                     start_tick=onset, end_tick=end))
        tick += dur
        k += 1
    return events


# --- main ---------------------------------------------------------------

def main():
    global WORD
    lsys = LSystemCore(axiom=LSYS_AXIOM, rules=LSYS_RULES)
    WORD = lsys.generate(LSYS_ITERATIONS)

    out_dir = os.path.dirname(os.path.abspath(__file__))
    midi_dir = os.path.join(out_dir, "MIDI")
    audio_dir = os.path.join(out_dir, "Audio")
    analysis_dir = os.path.join(out_dir, "Analysis")
    for d in (midi_dir, audio_dir, analysis_dir):
        os.makedirs(d, exist_ok=True)

    base = "337-lsystem-chorale-suite"

    # ---- Phase 1 ----
    pc1 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    pc1.create_matrix(num_voices=1, num_sections=1)
    pc1.add_voice("RawDraft", program=MidiInstrument.FLUTE, channel=0)
    pc1.add_section("raw", bars=N_SECTIONS * BARS_PER_SECTION)
    raw_events = raw_phase1_events()
    raw_unit = clamp_add_landmark(list(raw_events), TOTAL_TICKS)
    pc1.fill_voice_section("RawDraft", "raw", raw_unit)
    ok, msg = pc1.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    phase1_path = os.path.join(midi_dir, f"{base}-phase1.mid")
    pc1.to_midi(phase1_path)
    assert os.path.getsize(phase1_path) > 40, "phase1 midi empty"
    write_provenance(phase1_path, AI_ASSISTED,
                     "337-lsystem-chorale-suite (phase 1: Fibonacci-word raw draft)",
                     parameters={"phase": 1, "bpm": BPM, "method": 19,
                                 "axiom": LSYS_AXIOM, "rules": LSYS_RULES,
                                 "iterations": LSYS_ITERATIONS, "word": WORD,
                                 "seed": 337001,
                                 "notes": "pre-rules chromatic walk, jittered off-grid onsets, single voice"},
                     sources=["/opt/data/projects/Styles/Experimental/068-lsystem-chorale/compose.py"])

    # ---- Phase 2 ----
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=5, num_sections=N_SECTIONS)
    comp.add_voice("Soprano", program=MidiInstrument.FLUTE, channel=0)
    comp.add_voice("Alto", program=48, channel=1)      # String Ensemble 1
    comp.add_voice("Tenor", program=49, channel=2)     # String Ensemble 2
    comp.add_voice("Bass", program=32, channel=3)      # Acoustic Bass
    comp.add_voice("Drums", program=0, channel=9)

    for si, (name, _p, _v, _t, _r, _x) in enumerate(SECTIONS):
        comp.add_section(name, bars=BARS_PER_SECTION)
        comp.fill_voice_section("Soprano", name, build_soprano(si))
        comp.fill_voice_section("Alto", name, build_alto(si))
        comp.fill_voice_section("Tenor", name, build_tenor(si))
        comp.fill_voice_section("Bass", name, build_bass(si))
        comp.fill_voice_section("Drums", name, build_drums(si))

    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase2 validate failed: {msg}")

    # grid visualization on the perfect (pre-humanization) layer
    grid_path = os.path.join(analysis_dir, "grid_visualization.txt")
    write_grid_visualization(comp.matrix, grid_path, ticks_per_character=240,
                             voice_names=["Soprano", "Alto", "Tenor", "Bass", "Drums"],
                             bpm=BPM, mode="Aeolian (A minor)")

    # instrument humanize DNA (optional, style governs melodic timing)
    instruments = {}
    try:
        import sys
        sys.path.insert(0, "/opt/data/projects/Instruments")
        from instrument_registry import by_name
        for vname, iname in [("Soprano", "Flute"), ("Bass", "double_bass"),
                             ("Drums", "Drum Kit")]:
            inst = by_name(iname)
            if getattr(inst, "humanize_dna", None):
                instruments[vname] = inst.humanize_dna
    except Exception as e:
        print("WARN: instrument registry unavailable:", e)

    hz_seed = int(hashlib.md5(b"337-lsystem-chorale-suite").hexdigest()[:8], 16)
    perfect_path = os.path.join(midi_dir, f"{base}-perfect.mid")
    human_path = os.path.join(midi_dir, f"{base}-humanized.mid")

    hz = export_dual(comp, perfect_path, human_path, style="classical",
                     seed=hz_seed, bpm=BPM, instruments=instruments)
    assert os.path.getsize(perfect_path) > 40
    assert os.path.getsize(human_path) > 40

    section_names = [s[0] for s in SECTIONS]
    variations = [s[2] for s in SECTIONS]
    for path, phase, note in [(perfect_path, 2, "rules-processed (grid-perfect)"),
                              (human_path, 2, "rules-processed + humanized (classical profile)")]:
        write_provenance(path, AI_ASSISTED,
                         "337-lsystem-chorale-suite (phase 2: musicom rules)",
                         parameters={"phase": phase, "bpm": BPM, "key": KEY_NAME,
                                     "meter": "4/4", "form": "8 sections x 2 bars (16 bars)",
                                     "sections": section_names,
                                     "variations": variations,
                                     "chords_by_bar": DEGREE_BY_BAR,
                                     "word": WORD,
                                     "humanize_seed": hz_seed,
                                     "humanize_profiles": {k: v["profile"] for k, v in hz.items()},
                                     "note": note},
                         sources=["/opt/data/projects/Styles/Experimental/068-lsystem-chorale/compose.py"])

    print("OK")
    print("word:", WORD)
    print("phase1:", phase1_path)
    print("perfect:", perfect_path)
    print("humanized:", human_path)
    print("grid:", grid_path)
    print("humanize summary:")
    for k, v in hz.items():
        print(f"  {k}: mean_shift={v.get('mean_abs_shift_ticks')} "
              f"max_shift={v.get('max_abs_shift_ticks')} "
              f"vel_delta={v.get('mean_abs_vel_delta')}")


if __name__ == "__main__":
    main()

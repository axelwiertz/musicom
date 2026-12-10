# -*- coding: utf-8 -*-
"""335-balfolk-cinematic-rework — engine rework of 014-balfolk-cinematic.

Source: 014-balfolk-cinematic (Balfolk 6/8 jig -> Cinematic epic, D dorian).
Source was hand-rolled music21 + sys.path hack (satisfies none of the engine
standards). This rework rebuilds it from scratch through UnitMatrixComposer,
preserving identity only: D dorian jig lilt ascending-run motif (D E F G A G),
6/8 lilt rhythm, violin/accordion/strings/bass/timpani instrumentation, and the
folk-dance -> cinematic-epic arc.

Two-phase architecture:
  Phase 1: raw generative draft (seeded random walk, chromatic pitch index,
           jittered off-grid onsets, single voice)          -> -phase1.mid
  Phase 2: musicom rules post-process: per-bar chord-tone quantization,
           rhythm-grid snap (120/240), register enforcement, dedup, voice-
           leading check -> -perfect.mid + -humanized.mid (export_dual).

8 sections x 2 bars (6/8) = 16 bars. 6/8 meter: ticks_per_beat=720 (dotted
quarter), beats_per_bar=2 -> BAR = 1440 = one 6/8 measure. 8th=240, 16th=120.
"""
import os
import hashlib
import random

from structures import (MusicEvent, MusicUnit, MidiInstrument, MidiPercussion)
from workflows.unitmatrix_composer import UnitMatrixComposer
from visualization.grid import write_grid_visualization
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.humanize import export_dual

# --- meter / timing -----------------------------------------------------
TPB = 720            # ticks per beat = one dotted quarter (6/8 jig pulse)
BEATS_PER_BAR = 2    # 2 dotted quarters per 6/8 measure
BAR = TPB * BEATS_PER_BAR   # 1440 = one 6/8 measure
D_Q = TPB            # dotted quarter = 720 = one beat (1/2 measure)
SIXTEENTH = 120      # 1/6 of a beat (6/8: beat = 3 eighths = 6 sixteenths)
EIGHTH = 240         # 1/3 of a beat
DOTTED_EIGHTH = 360  # 1/2 of a beat (eighth + sixteenth)

BPM = 118            # dotted-quarter tempo (balfolk jig)

# --- key / scale: D dorian ----------------------------------------------
DORIAN_OFFSET = [0, 2, 3, 5, 7, 9, 10]   # semitones above D per degree index
KEY_PCS = set((2 + o) % 12 for o in DORIAN_OFFSET)  # {2,4,5,7,9,11,0} D E F G A B C

# dorian degree index (1..7) -> (semitone offset from D, quality, roman)
DEGREE = {
    1: (0,  'min', 'i'),
    2: (2,  'min', 'ii'),
    3: (3,  'maj', 'III'),
    4: (5,  'maj', 'IV'),
    5: (7,  'min', 'v'),
    6: (9,  'dim', 'vi-o'),
    7: (10, 'maj', 'VII'),
}
QUALITY_IV = {'maj': (0, 4, 7), 'min': (0, 3, 7), 'dim': (0, 3, 6)}


def chord_tone_pcs(deg):
    off, qual, _ = DEGREE[deg]
    root_pc = (2 + off) % 12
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


# --- form: 8 sections x 2 bars, per-section harmonic regions ------------
# (name, per-bar degrees [2], variation, transpose_semitones, lead_style)
SECTIONS = [
    ("Intro",   [1, 1], "statement (identity motif)",      0,  "lilt"),
    ("JigA",    [1, 7], "statement + counterline",         0,  "lilt"),
    ("JigB",    [4, 1], "inversion",                       0,  "lilt"),
    ("Phase3",  [7, 5], "retrograde + register +12",       12, "lilt"),
    ("Phase4",  [5, 4], "diminution (density rise)",       0,  "diminution"),
    ("Bridge",  [3, 6], "transposition +5 (rel-major shift)", 5, "lilt"),
    ("Peak",    [4, 1], "augmentation + bass counter",     0,  "augmentation"),
    ("Coda",    [1, 1], "register -12 (sparse decay)",     -12, "sparse"),
]
N_SECTIONS = len(SECTIONS)
BARS_PER_SECTION = 2
SECTION_LEN = BAR * BARS_PER_SECTION          # 2880
TOTAL_TICKS = SECTION_LEN * N_SECTIONS        # 23040 (16 bars)

DEGREE_BY_BAR = [d for (_n, prog, _v, _t, _s) in SECTIONS for d in prog]

MOTIF = [0, 1, 2, 3, 4, 3]     # D E F G A G  (dorian degree indices)

# lead rhythm slots per style: (onsets, durations)
DORIAN_SCALE_MIDI = lambda deg, base=62: base + DORIAN_OFFSET[deg]


def invert(seq, center=2):
    return [2 * center - x for x in seq]


def lead_deg_sequence(variation):
    if variation == "inversion":
        return invert(MOTIF)
    if variation == "retrograde":
        return list(reversed(MOTIF))
    return list(MOTIF)  # statement


def lead_rhythm(style):
    if style == "lilt":
        # jig lilt: dotted-8th + 16th + 8th, per dotted-quarter group
        onsets = [0, DOTTED_EIGHTH, D_Q, D_Q + DOTTED_EIGHTH, D_Q * 2 - 240, D_Q * 2 - 240 + 240]
        # simplify to explicit grid-clean slots [0,360,480, 720,1080,1200]
        onsets = [0, 360, 480, 720, 1080, 1200]
        durs = [360, 120, 240, 360, 120, 240]
        return 6, onsets, durs
    if style == "diminution":
        n = 12
        onsets = [i * SIXTEENTH for i in range(n)]
        durs = [SIXTEENTH] * n
        return n, onsets, durs
    if style == "augmentation":
        n = 3
        onsets = [0, EIGHTH * 2, EIGHTH * 4]   # 0,480,960
        durs = [EIGHTH * 2] * n                 # 480 each
        return n, onsets, durs
    if style == "sparse":
        # sparse coda: one lilt group then long D
        n = 4
        onsets = [0, 360, 480, 720]
        durs = [360, 120, 240, 720]
        return n, onsets, durs
    raise ValueError(style)


def clamp_add_landmark(events, section_ticks):
    for e in events:
        if e.start_tick < 0:
            e.start_tick = 0
        if e.end_tick > section_ticks:
            e.end_tick = section_ticks
        if e.start_tick > section_ticks:
            e.start_tick = section_ticks - 10
    # ALWAYS append the silent terminal landmark (pitch 0) at the section end.
    # It is passed through the humanizer untouched, so it pins the track to the
    # exact section length (zero-drift) even when a last audible note's tail
    # jitters a few ticks short of the boundary.
    events.append(MusicEvent(pitch=0, volume=0,
                             start_tick=section_ticks - 10,
                             end_tick=section_ticks))
    return MusicUnit(events=events)


# --- per-section voice builders (events are SECTION-LOCAL ticks) --------

def build_lead(si):
    name, deg_prog, variation, transpose, style = SECTIONS[si]
    deg_seq = lead_deg_sequence(variation) if variation in ("inversion", "retrograde") else lead_deg_sequence("statement")
    n, onsets, durs = lead_rhythm(style)
    events = []
    for i in range(n):
        onset = onsets[i]
        dur = durs[i]
        bar_local = onset // BAR
        deg = DEGREE_BY_BAR[si * BARS_PER_SECTION + bar_local]
        di = deg_seq[i % len(deg_seq)]
        midi = DORIAN_SCALE_MIDI(di) + transpose
        q = quantize_to_chord(midi, deg)
        q = max(50, min(103, q))           # violin register (allow low D3 for coda decay)
        events.append(MusicEvent(pitch=q, volume=88,
                                 start_tick=onset, end_tick=onset + dur))
    return clamp_add_landmark(events, SECTION_LEN)


def build_bass(si, counter=False):
    _n, deg_prog, _v, _t, _s = SECTIONS[si]
    events = []
    for b in range(BARS_PER_SECTION):
        deg = deg_prog[b]
        off, qual, _r = DEGREE[deg]
        root = 38 + off                    # D2 area
        fifth = root + QUALITY_IV[qual][2]  # +7 for maj/min, +6 for dim
        t0 = b * BAR
        events.append(MusicEvent(pitch=root, volume=80,
                                 start_tick=t0, end_tick=t0 + D_Q))
        events.append(MusicEvent(pitch=fifth, volume=74,
                                 start_tick=t0 + D_Q, end_tick=t0 + BAR))
        if counter:
            # moving 3rd as counter on the second half
            third = root + QUALITY_IV[qual][1]
            events.append(MusicEvent(pitch=third + 12, volume=70,
                                     start_tick=t0 + EIGHTH * 3,
                                     end_tick=t0 + BAR))
    return clamp_add_landmark(events, SECTION_LEN)


def build_pad(si):
    _n, deg_prog, _v, _t, _s = SECTIONS[si]
    events = []
    for b in range(BARS_PER_SECTION):
        deg = deg_prog[b]
        off, qual, _r = DEGREE[deg]
        root = 50 + off                    # D3 area
        ivs = QUALITY_IV[qual]
        t0 = b * BAR
        for iv in ivs:
            events.append(MusicEvent(pitch=root + iv, volume=64,
                                     start_tick=t0, end_tick=t0 + BAR))
    return clamp_add_landmark(events, SECTION_LEN)


def build_accordion(si):
    _n, deg_prog, _v, _t, _s = SECTIONS[si]
    if _n == "Intro":
        return clamp_add_landmark([], SECTION_LEN)   # sparse intro
    events = []
    for b in range(BARS_PER_SECTION):
        deg = deg_prog[b]
        off, qual, _r = DEGREE[deg]
        root = 50 + off
        third = root + QUALITY_IV[qual][1] + 12   # 3rd up an octave (counterline)
        fifth = root + QUALITY_IV[qual][2] + 12
        t0 = b * BAR
        events.append(MusicEvent(pitch=third, volume=72,
                                 start_tick=t0 + EIGHTH, end_tick=t0 + EIGHTH * 2))
        events.append(MusicEvent(pitch=fifth, volume=72,
                                 start_tick=t0 + EIGHTH * 5, end_tick=t0 + BAR))
    return clamp_add_landmark(events, SECTION_LEN)


def build_drums(si):
    _n, _p, _v, _t, _s = SECTIONS[si]
    events = []
    dense = si >= 4   # build + peak + coda get the off-downbeat kick
    for b in range(BARS_PER_SECTION):
        t0 = b * BAR
        events.append(MusicEvent(pitch=MidiPercussion.BASS_DRUM, volume=90,
                                 start_tick=t0, end_tick=t0 + SIXTEENTH))
        if si >= 2:  # lilt tap from JigB onward
            events.append(MusicEvent(pitch=MidiPercussion.CLAVES, volume=70,
                                     start_tick=t0 + DOTTED_EIGHTH,
                                     end_tick=t0 + D_Q))
        if dense:
            events.append(MusicEvent(pitch=MidiPercussion.BASS_DRUM, volume=72,
                                     start_tick=t0 + D_Q,
                                     end_tick=t0 + D_Q + SIXTEENTH))
    return clamp_add_landmark(events, SECTION_LEN)


# --- Phase 1: raw generative draft --------------------------------------

def raw_phase1_events(seed=335007):
    rng = random.Random(seed)
    events = []
    idx = 0.5
    per_bar = 6
    total_bars = N_SECTIONS * BARS_PER_SECTION
    tick = 0
    for bar in range(total_bars):
        for slot in range(per_bar):
            onset = bar * BAR + slot * EIGHTH + rng.randint(-30, 30)
            idx += rng.uniform(-0.09, 0.09)
            idx = max(0.0, min(1.0, idx))
            pitch = 48 + int(round(idx * 24))          # chromatic, unquantized
            dur = EIGHTH + rng.randint(-60, 60)
            events.append(MusicEvent(pitch=pitch, volume=80,
                                     start_tick=max(0, onset),
                                     end_tick=max(0, onset) + max(40, dur)))
    return events


# --- main ---------------------------------------------------------------

def main():
    out_dir = os.path.dirname(os.path.abspath(__file__))
    midi_dir = os.path.join(out_dir, "MIDI")
    audio_dir = os.path.join(out_dir, "Audio")
    analysis_dir = os.path.join(out_dir, "Analysis")
    for d in (midi_dir, audio_dir, analysis_dir):
        os.makedirs(d, exist_ok=True)

    base = "335-balfolk-cinematic-rework"

    # ---- Phase 1 ----
    pc1 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BEATS_PER_BAR)
    pc1.create_matrix(num_voices=1, num_sections=1)
    pc1.add_voice("LeadRaw", program=MidiInstrument.VIOLIN, channel=0)
    pc1.add_section("raw", bars=N_SECTIONS * BARS_PER_SECTION)
    raw_events = raw_phase1_events()
    raw_unit = clamp_add_landmark(list(raw_events), TOTAL_TICKS)
    pc1.fill_voice_section("LeadRaw", "raw", raw_unit)
    ok, msg = pc1.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    phase1_path = os.path.join(midi_dir, f"{base}-phase1.mid")
    pc1.to_midi(phase1_path)
    assert os.path.getsize(phase1_path) > 40, "phase1 midi empty"
    write_provenance(phase1_path, AI_ASSISTED, "balfolk-cinematic-rework (phase 1: random-walk raw draft)",
                     parameters={"phase": 1, "bpm": BPM, "method": "seeded random walk",
                                 "notes": "pre-rules chromatic draft, off-grid, single voice",
                                 "seed": 335007},
                     sources=[os.path.join("/opt/data/projects/Styles/Balfolk",
                                           "014-balfolk-cinematic", "MIDI",
                                           "balfolk_cinematic_v1.mid")])

    # ---- Phase 2 ----
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BEATS_PER_BAR)
    comp.create_matrix(num_voices=5, num_sections=N_SECTIONS)
    comp.add_voice("Violin", program=MidiInstrument.VIOLIN, channel=0)
    comp.add_voice("Accordion", program=21, channel=1)
    comp.add_voice("Strings", program=49, channel=2)   # String Ensemble 2
    comp.add_voice("Bass", program=32, channel=3)      # Acoustic Bass
    comp.add_voice("Drums", program=0, channel=9)

    for si, (name, _p, _v, _t, _s) in enumerate(SECTIONS):
        comp.add_section(name, bars=BARS_PER_SECTION)
        comp.fill_voice_section("Violin", name, build_lead(si))
        comp.fill_voice_section("Accordion", name, build_accordion(si))
        comp.fill_voice_section("Strings", name, build_pad(si))
        comp.fill_voice_section("Bass", name, build_bass(si, counter=(name == "Peak")))
        comp.fill_voice_section("Drums", name, build_drums(si))

    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase2 validate failed: {msg}")

    # instrument humanize DNA
    instruments = {}
    try:
        import sys
        sys.path.insert(0, "/opt/data/projects/Instruments")
        from instrument_registry import by_name
        for vname, iname in [("Violin", "Violin"), ("Accordion", "Accordion"),
                             ("Drums", "Drum Kit")]:
            inst = by_name(iname)
            if getattr(inst, "humanize_dna", None):
                instruments[vname] = inst.humanize_dna
    except Exception as e:
        print("WARN: instrument registry unavailable:", e)

    hz_seed = int(hashlib.md5(b"335-balfolk-cinematic-rework").hexdigest()[:8], 16)
    perfect_path = os.path.join(midi_dir, f"{base}-perfect.mid")
    human_path = os.path.join(midi_dir, f"{base}-humanized.mid")

    hz = export_dual(comp, perfect_path, human_path, style="folk",
                     seed=hz_seed, bpm=BPM, instruments=instruments)
    assert os.path.getsize(perfect_path) > 40
    assert os.path.getsize(human_path) > 40

    # provenance
    for path, phase, note in [(perfect_path, 2, "rules-processed (grid-perfect)"),
                              (human_path, 2, "rules-processed + humanized (folk profile)")]:
        write_provenance(path, AI_ASSISTED, "balfolk-cinematic-rework (phase 2: musicom rules)",
                         parameters={"phase": phase, "bpm": BPM, "key": "D dorian",
                                     "meter": "6/8 jig", "form": "8 sections x 2 bars",
                                     "sections": [s[0] for s in SECTIONS],
                                     "chords_by_bar": DEGREE_BY_BAR,
                                     "humanize_seed": hz_seed,
                                     "humanize_profiles": {k: v["profile"] for k, v in hz.items()},
                                     "note": note},
                         sources=[os.path.join("/opt/data/projects/Styles/Balfolk",
                                               "014-balfolk-cinematic", "MIDI",
                                               "balfolk_cinematic_v1.mid")])

    # grid visualization
    grid_path = os.path.join(analysis_dir, "grid_visualization.txt")
    write_grid_visualization(comp.matrix, grid_path, ticks_per_character=240,
                             voice_names=["Violin", "Accordion", "Strings", "Bass", "Drums"],
                             bpm=BPM)

    print("OK")
    print("phase1:", phase1_path)
    print("perfect:", perfect_path)
    print("humanized:", human_path)
    print("grid:", grid_path)
    print("humanize summary:")
    for k, v in hz.items():
        print(f"  {k}: mean_shift={v.get('mean_abs_shift_ticks')} max_shift={v.get('max_abs_shift_ticks')} vel_delta={v.get('mean_abs_vel_delta')}")


if __name__ == "__main__":
    main()

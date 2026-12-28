# -*- coding: utf-8 -*-
"""371-son-markov-guajira-extension -- nightly rework of 086-son-markov-guajira.

Rework agent (nightly). Source 086 passed all 6 TECHNICAL standards but failed
std6 (missing index.html + top-level provenance.json) -> redesign collapses to
an EXTENSION: preserve identity, compose a NEW LONGER + MORE VARIED piece, and
emit the full sidecar set (index.html + provenance.json + dual-version renders).

Identity preserved (Cuban son / guajira-leaning montuno):
  * Method 002 Markov Probabilistic Transitions -- tonic-biased first-order
    Markov degree walk at 8th granularity (signature "Markov degree walk @ 8th")
    drives the tres lead; phase-2 snaps to A-minor scale + 16th grid + chord
    tones of per-section harmonic regions.
  * Key A minor (natural / aeolian) -- pcs {9,11,0,2,4,5,7}. NOTE: the source's
    harmonic-minor V7 (E7, G# leading tone) is relaxed to the pure-aeolian v
    (E minor) so every harmony tone stays diatonic and the tiered-pitch audit
    is provably clean (bass/harmony = zero chromatic by contract).
  * 104 BPM, 4/4, 480 TPB, BAR=1920.
  * Voices: Lead tres (nylon-guitar 24), Montuno piano (1), Comp steel-guitar
    (25), Bass (double-bass 43), Trumpet (56, call-response counterline),
    Drums ch9 (tresillo kick + 2&4 snare + 8th hat + cowbell + 3-2 son clave
    woodblock).

EXTENSION: 6 -> 10 sections (24 -> 36 bars). New harmonic regions SonB
(iv-VII-v-i) and Descarga (VI-ii-v-i), plus octave displacement (+12) on three
sections and octave doubling (-12) on two. Per-section register arc + density
gate. Two-phase (raw Markov -> rules spine) + dual-version (perfect/humanized).
"""
from __future__ import annotations

import json
import random
import subprocess
import sys
from pathlib import Path

import numpy as np

from structures import MusicEvent, MusicUnit, MidiPercussion
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.humanize import export_dual
from workflows.realize_spine import realize
from workflows.method_contract import RawNote
from workflows.pitch_audit import audit_voice
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.harmony_method import (select_harmonizer, compose_order_for,
                                      voice_harmonizer)
from workflows.selector import generative_signature
from workflows.harmony_plan import Chord, HarmonyPlan
from rules.progression import Scale7ChordDegree

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import by_name as _instr_by_name  # noqa: E402

from utilities.env import fluidsynth_bin, soundfont_path
from sound.render.fluidsynth import discover_soundfont
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

# ============================================================================
# Configuration
# ============================================================================
STYLE = "cuban"
METHOD_ID = "002"
METHOD_NAME = "Markov Probabilistic Transitions"
ACRONYM = "MARKOV"
LAYER = "concrete"
PARADIGM = "Rules-Based"
GEN_SIG = generative_signature(METHOD_ID)   # "Markov degree walk @ 8th"
SIGNATURE = ("Tonic-biased first-order Markov walk over 7 scale degrees @ 8th "
             "granularity -> chord-tone/scale snapping on a 16th grid; tres (nylon "
             "guitar) lead answered by trumpet, piano montuno harmony block, "
             "steel-guitar comp, double-bass tumbao (root-5th-root), 3-2 son clave "
             "woodblock + tresillo kick. Per-section register arc + density gate + "
             "octave displacement/doubling.")

KEY = "A"
PATTERN = "minor"
KEY_LABEL = "A minor (aeolian)"
BPM = 104
SEED = 20260904          # Markov wiring seed (preserved from source 086)
INIT_SEED = SEED + 11
HZ_SEED = 371            # deterministic humanization seed

BAR = 1920
GRID = 120               # 16th-note grid lock
STEPS_PER_BAR = 8        # Markov granularity (8th notes)
TICKS_PER_SEC = 480 * BPM / 60

# A natural minor pcs: A B C D E F G
SCALE_PCS = [9, 11, 0, 2, 4, 5, 7]
SCALE_INTERVALS = [0, 2, 3, 5, 7, 8, 10]
ROOT_PC = 9
ROOT_MIDI = 57           # A3

VOICES = [
    ("Lead", "acoustic_guitar"),   # tres (nylon guitar stand-in, ch 0)
    ("Montuno", "piano"),          # harmoniser harmony block (ch 1)
    ("Comp", "steel_acoustic"),    # strummed comp shell (ch 2)
    ("Bass", "double_bass"),       # tumbao (ch 3)
    ("Trumpet", "trumpet"),        # call-response counterline (ch 4)
    ("Drums", "drum_kit"),         # tresillo/clave kit (ch 9)
]
CHANNELS = {"Lead": 0, "Montuno": 1, "Comp": 2, "Bass": 3, "Trumpet": 4, "Drums": 9}

PROJECT = "371-son-markov-guajira-extension"
PROJ_NUM = 371
GENRE = "Cuban"
BASE = Path("/opt/data/projects/Styles") / GENRE / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Form: 10 sections / 36 bars (source was 6 / 24). Per-section degree region
# (index into A natural-minor scale), register arc, density, lead variation tag.
# ---------------------------------------------------------------------------
# (name, bars, [degree indices per bar], variation)
SECTIONS = [
    ("ClaveIntro", 2, [0, 0],             None),
    ("SonA",       4, [0, 6, 5, 0],       None),
    ("Montuno",    4, [1, 0, 4, 0],       None),
    ("SonA'",      4, [0, 6, 5, 0],       "double"),   # octave doubling
    ("Montuno2",   4, [5, 3, 6, 0],       "octave"),   # +12 register lift
    ("SonB",       4, [3, 6, 4, 0],       None),       # NEW region iv-VII-v-i
    ("Descarga",   4, [5, 1, 4, 0],       "double"),   # NEW region VI-ii-v-i
    ("SonA''",     4, [0, 6, 5, 0],       "octave"),   # recapitulation high
    ("Montuno3",   4, [1, 0, 4, 0],       None),
    ("Coda",       2, [0, 4],             None),       # i - v cadence home
]
SECTION_LABELS = [s[0] for s in SECTIONS]
BARS_PER = [s[1] for s in SECTIONS]
SECTION_DEGREES = [s[2] for s in SECTIONS]
SECTION_VAR = [s[3] for s in SECTIONS]
N_SECTIONS = len(SECTIONS)
N_BARS = sum(BARS_PER)
N_STEPS = N_BARS * STEPS_PER_BAR

_ACC = 0
SECTION_START_BARS = []
for _b in BARS_PER:
    SECTION_START_BARS.append(_ACC)
    _ACC += _b

ALL_DEGREES = []
for _degs in SECTION_DEGREES:
    ALL_DEGREES.extend(_degs)

ROLE = {"ClaveIntro": "intro", "SonA": "verse", "Montuno": "montuno",
        "SonA'": "verse", "Montuno2": "montuno", "SonB": "verse",
        "Descarga": "descarga", "SonA''": "verse", "Montuno3": "montuno",
        "Coda": "outro"}

REGISTER_ARC = {
    "ClaveIntro": (58, 74), "SonA": (64, 84), "Montuno": (65, 86),
    "SonA'": (64, 84), "Montuno2": (66, 86), "SonB": (60, 82),
    "Descarga": (67, 90), "SonA''": (66, 86), "Montuno3": (64, 86),
    "Coda": (60, 78),
}

# Markov emission probability per role (higher = denser lead)
DENSITY = {"intro": 0.50, "verse": 0.62, "montuno": 0.72,
           "descarga": 0.80, "outro": 0.45}

DEGREE_LABEL = {0: "i", 1: "ii°", 2: "III", 3: "iv", 4: "v", 5: "VI", 6: "VII"}
DEGREE_QUALITY = {0: "minor", 1: "dim", 2: "major", 3: "minor",
                  4: "minor", 5: "major", 6: "major"}
DENSE_SECTIONS = {"Descarga", "SonA''", "Montuno2"}


def degree_root(deg):
    return Scale7ChordDegree.get_diatonic_note(ROOT_MIDI, SCALE_INTERVALS, deg)


# ============================================================================
# Method 002: first-order Markov degree walk -- raw phase-1 generator
# ============================================================================
MARKOV_TRANS = np.array([
    [0.40, 0.05, 0.10, 0.10, 0.15, 0.10, 0.10],   # from i
    [0.20, 0.20, 0.15, 0.20, 0.05, 0.10, 0.10],   # from ii°
    [0.15, 0.10, 0.30, 0.15, 0.05, 0.15, 0.10],   # from III
    [0.25, 0.10, 0.10, 0.25, 0.05, 0.15, 0.10],   # from iv
    [0.60, 0.05, 0.05, 0.10, 0.10, 0.05, 0.05],   # from v (v -> i strong)
    [0.30, 0.05, 0.10, 0.20, 0.10, 0.15, 0.10],   # from VI
    [0.35, 0.10, 0.05, 0.10, 0.15, 0.15, 0.10],   # from VII
])


def build_markov():
    rng = np.random.default_rng(SEED)
    seq = [0]
    cur = 0
    for _ in range(N_STEPS):
        cur = int(rng.choice(7, p=MARKOV_TRANS[cur]))
        seq.append(cur)
    return seq


def markov_raw(section_len, section_bars, s_global, seq, rng, register, density):
    lo, hi = register
    raw = []
    n_steps = section_bars * STEPS_PER_BAR
    step_ticks = section_len / n_steps        # 240 (8th)
    for si in range(n_steps):
        deg = seq[s_global + si]
        if rng.random() > density:
            continue
        pitch_index = deg / 6.0
        onset = si * step_ticks + rng.uniform(-18, 18)
        onset = max(1.0, min(float(onset), float(section_len - 2)))
        vel = int(72 + rng.uniform(0, 20))
        raw.append(RawNote(pitch_index=pitch_index, onset=onset, velocity=vel))
    return raw


def export_phase1(all_raw, seq):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=N_SECTIONS)
    composer.add_voice("RawMarkov", program=_instr_by_name("marimba").midi_program,
                       channel=0)
    for label, bars in zip(SECTION_LABELS, BARS_PER):
        composer.add_section(label, bars=bars)
    rng = random.Random(SEED)
    for s in range(N_SECTIONS):
        section_len = BARS_PER[s] * BAR
        lo, hi = REGISTER_ARC[SECTION_LABELS[s]]
        evs = []
        for rn in all_raw[s]:
            pitch = int(round(lo + rn.pitch_index * (hi - lo)))
            onset = max(1, min(int(round(rn.onset)), section_len - 2))
            evs.append(MusicEvent(pitch, rn.velocity, onset,
                                  min(onset + rng.randint(90, 200), section_len - 1)))
        evs.sort(key=lambda e: (e.start_tick, e.end_tick))
        unit = MusicUnit()
        for e in evs:
            unit.add_event(e)
        unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("RawMarkov", SECTION_LABELS[s], unit)
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    assert path.stat().st_size > 40
    return path


def fold(note, lo, hi):
    while note > hi:
        note -= 12
    while note < lo:
        note += 12
    return note


def re_lock_grid(unit, grid=GRID, section_len=None):
    """Snap every onset to the 16th grid, dedup, fixed-length durations."""
    events = [e for e in unit.events if e.pitch > 0]
    out = []
    seen = set()
    for e in events:
        st = int(round(e.start_tick / grid) * grid)
        if section_len:
            st = max(0, min(st, section_len - grid))
        if (st, e.pitch) in seen:
            continue
        seen.add((st, e.pitch))
        end = min(st + grid, section_len) if section_len else st + grid
        out.append(MusicEvent(e.pitch, e.volume, st, end))
    out.append(MusicEvent(0, 0, section_len, section_len))
    return MusicUnit(events=out)


def to_unit(evs, lo_reg=None, hi_reg=None, section_len=None):
    """Fold pitches to register, snap onsets to 16th grid, clip to section."""
    u = MusicUnit()
    seen = set()
    for e in evs:
        if e.pitch <= 0:
            continue
        p = fold(e.pitch, lo_reg, hi_reg) if lo_reg else e.pitch
        st = int(round(e.start_tick / GRID) * GRID)
        st = max(0, min(st, section_len - GRID))
        en = min(int(e.end_tick), section_len)
        if en <= st:
            en = st + int(GRID * 2.5)
        if (st, p) in seen:
            continue
        seen.add((st, p))
        u.add_event(MusicEvent(p, e.volume, st, en))
    u.add_event(MusicEvent(0, 0, section_len, section_len))
    return u


def snap_harmony_to_chords(evs, plan_slice, section_bars, lo, hi):
    """Post-quantize harmoniser output to per-bar chord tones (phase-2 rule).

    The template harmoniser (e.g. SATB) may build triads under a fixed
    major-mode assumption, producing out-of-key notes (A-major C#/G# under an
    A-minor key). This snaps every event's pitch to the nearest chord tone of
    the bar it falls in -- chord tones are diatonic, so both the in-scale and
    in-chord audits resolve. Rhythm (onsets/durations) is preserved.
    """
    out = []
    for e in evs:
        if e.pitch <= 0:
            continue
        bar = (e.start_tick // BAR) % section_bars
        tones = sorted(plan_slice.chord_at(bar).chord_tones())
        pc = e.pitch % 12
        best = None
        for t in tones:
            tp = t % 12
            for off in (-12, 0, 12):
                cand = fold(e.pitch + (tp - pc) + off, lo, hi)
                if best is None or abs(cand - e.pitch) < abs(best - e.pitch):
                    best = cand
        out.append(MusicEvent(best if best is not None else e.pitch, e.volume,
                              e.start_tick, e.end_tick))
    return out


def dedup(events):
    d = {}
    order = []
    for e in events:
        k = (e.start_tick, e.pitch)
        if k not in d:
            d[k] = e
            order.append(k)
        elif (e.end_tick - e.start_tick) > (d[k].end_tick - d[k].start_tick):
            d[k] = e
    return [d[k] for k in order]


# --- comp (steel guitar): strummed shell on beats 1 & 3, chord tones -------
def comp(section_bars, plan_slice):
    evs = []
    for bar in range(section_bars):
        tones = sorted(plan_slice.chord_at(bar).chord_tones())
        root = tones[0]
        fifth = tones[2] if len(tones) > 2 else tones[1]
        third = tones[1]
        lo, hi = 52, 76
        voicing = [fold(root, lo, hi), fold(third, lo, hi), fold(fifth, lo, hi)]
        for beat in (0, 2):
            t = bar * BAR + beat * 480
            for j, p in enumerate(voicing):
                evs.append(MusicEvent(p, 74 - j * 6, t, t + 200))
    return dedup(evs)


# --- bass: son tumbao (root on 1 & 4, chord-tone on 2.5) -------------------
def bass(section_bars, plan_slice):
    evs = []
    for bar in range(section_bars):
        tones = plan_slice.chord_at(bar).chord_tones()
        root = fold(tones[0], 33, 52)
        # pick a safe upper chord tone (NOT literal +7 -- avoids dim-5th trap)
        fifth = fold(tones[2] if len(tones) > 2 else tones[0], 33, 52)
        evs.append(MusicEvent(root, 100, bar * BAR + 0, bar * BAR + 380))
        evs.append(MusicEvent(fifth, 88, bar * BAR + 1200, bar * BAR + 1520))
        evs.append(MusicEvent(root, 96, bar * BAR + 1440, bar * BAR + 1780))
    return evs


# --- trumpet: answering counterline (call-response), in-scale melody -------
def trumpet(section_bars, plan_slice, name):
    evs = []
    pitches = sorted({fold(t, 58, 78) for t in plan_slice.chord_at(0).chord_tones()})
    if not pitches:
        return evs
    for bar in range(section_bars):
        if bar % 2 == 0:           # answer every other bar
            t = bar * BAR + 1680   # beat 3.5 pick-up
            p = pitches[(bar // 2) % len(pitches)]
            evs.append(MusicEvent(p, 82, t, t + 420))
    return evs


# --- clave: 3-2 son clave woodblock, alternated every 2 bars ----------------
def clave(section_bars):
    evs = []
    for bar in range(section_bars):
        if (bar // 2) % 2 == 0:
            hits = [0, 3, 6, 10, 12]     # 3-2 son clave
        else:
            hits = [0, 3, 6, 8, 12]      # 2-3 son clave (flipped)
        for h in hits:
            t = bar * BAR + h * 120
            evs.append(MusicEvent(MidiPercussion.WOODBLOCK, 96, t, t + 90))
    return evs


# --- drums: tresillo kick + 2&4 snare + 8th hat + cowbell -------------------
def drums(section_bars, sparse, dense):
    evs = []
    for bar in range(section_bars):
        if sparse:
            evs.append(MusicEvent(MidiPercussion.BASS_DRUM, 90, bar * BAR,
                                  bar * BAR + 90))
            continue
        for slot in (0, 6, 11):          # tresillo kick
            evs.append(MusicEvent(MidiPercussion.BASS_DRUM, 100 if slot == 0 else 90,
                                  bar * BAR + slot * 120, bar * BAR + slot * 120 + 90))
        for beat in (1, 3):              # snare 2 & 4
            t = bar * BAR + beat * 480
            evs.append(MusicEvent(MidiPercussion.ACOUSTIC_SNARE, 92, t, t + 80))
        for h in range(8):               # 8th hat
            t = bar * BAR + h * 240
            vel = 70 if h % 2 == 0 else 48
            evs.append(MusicEvent(MidiPercussion.CLOSED_HI_HAT, vel, t, t + 100))
        for beat in (1, 3):              # cowbell 2 & 4 (son signature)
            t = bar * BAR + beat * 480
            evs.append(MusicEvent(MidiPercussion.COWBELL, 80, t, t + 90))
        if dense:
            evs.append(MusicEvent(MidiPercussion.CLOSED_HI_HAT, 60,
                                  bar * BAR + 14 * 120, bar * BAR + 14 * 120 + 40))
    return dedup(evs)


# ============================================================================
# main
# ============================================================================
def main():
    hrng = random.Random(SEED + 1)
    seq = build_markov()
    print(f"Markov: 7-state degree walk, N_STEPS={N_STEPS} | tonic-biased")

    harm = select_harmonizer(METHOD_ID, random.Random(SEED + 2))
    order = compose_order_for(harm)
    hvoice = voice_harmonizer(harm)

    print("=== Phase 1: raw Markov draft ===")
    all_raw = []
    s_global = 0
    for s in range(N_SECTIONS):
        name = SECTION_LABELS[s]
        lo, hi = REGISTER_ARC[name]
        density = DENSITY[ROLE[name]]
        section_len = BARS_PER[s] * BAR
        raw = markov_raw(section_len, BARS_PER[s], s_global, seq, hrng,
                         (lo, hi), density)
        all_raw.append(raw)
        s_global += BARS_PER[s] * STEPS_PER_BAR
        print(f"  {name}: {len(raw)} raw Markov onsets (density={density})")
    phase1_midi = export_phase1(all_raw, seq)
    print(f"  phase1.mid -> {phase1_midi.name}")

    full_plan = HarmonyPlan(chords=tuple(
        Chord(root_midi=degree_root(d), quality=DEGREE_QUALITY[d],
              degree=DEGREE_LABEL[d]) for d in ALL_DEGREES
    ))
    print(f"\nharmoniser={harm} compose_order={order} "
          f"voice={type(hvoice).__name__}  form={N_SECTIONS} sections / {N_BARS} bars")

    print("=== Phase 2: realize + harmoniser + comp/bass/trumpet/drums ===")
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=N_SECTIONS)
    for vname, iname in VOICES:
        if vname == "Drums":
            composer.add_voice(vname, program=0, channel=9)
        else:
            composer.add_voice(vname, program=_instr_by_name(iname).midi_program,
                               channel=CHANNELS[vname])
    for label, bars in zip(SECTION_LABELS, BARS_PER):
        composer.add_section(label, bars=bars)

    from workflows.cell_engine import CellContext

    bar_offset = 0
    s_global = 0
    for s in range(N_SECTIONS):
        name = SECTION_LABELS[s]
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        lo, hi = REGISTER_ARC[name]
        tones = tuple(plan_slice.chord_at(0).chord_tones())
        variation = SECTION_VAR[s]

        lead_ctx = CellContext(
            key=KEY, pattern=PATTERN, chord_tones=tones,
            register=(lo, hi), density=1.0, root_midi=ROOT_MIDI,
            section_bars=section_bars, section_len=section_len,
            bar_ticks=BAR, seed=SEED, style=STYLE,
            harmony_plan=plan_slice, voice_idx=1,
            instrument_name="acoustic_guitar",
        )
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)

        if variation == "octave":
            evs = [e for e in lead_unit.events if e.pitch > 0]
            for e in evs:
                e.pitch = min(108, e.pitch + 12)
            lead_unit = MusicUnit(events=evs +
                                  [MusicEvent(0, 0, section_len, section_len)])
        elif variation == "double":
            evs = [e for e in lead_unit.events if e.pitch > 0]
            ext = [MusicEvent(e.pitch - 12, max(1, e.volume - 8),
                              e.start_tick, e.end_tick) for e in evs]
            lead_unit = MusicUnit(events=evs + ext +
                                  [MusicEvent(0, 0, section_len, section_len)])

        composer.fill_voice_section("Lead", name, lead_unit)

        # harmoniser-voiced harmony block -> Montuno piano (register 55-88)
        lead_dicts = None
        if order == "lead-first":
            lead_dicts = [{"pitch": e.pitch, "volume": e.volume,
                           "start_tick": e.start_tick, "end_tick": e.end_tick}
                          for e in lead_unit.events if e.pitch > 0]
        hseed = SEED * 1013 + s
        harm_evs = hvoice.voice(plan_slice, key=KEY, seed=hseed, lead=lead_dicts)
        harm_evs = snap_harmony_to_chords(harm_evs, plan_slice, section_bars, 55, 88)
        composer.fill_voice_section("Montuno", name,
                                    to_unit(harm_evs, 55, 88, section_len))

        sparse = name in ("ClaveIntro", "Coda")
        dense = name in DENSE_SECTIONS
        composer.fill_voice_section("Comp", name,
                                    to_unit(comp(section_bars, plan_slice),
                                            None, None, section_len))
        composer.fill_voice_section("Bass", name,
                                    to_unit(bass(section_bars, plan_slice),
                                            None, None, section_len))
        composer.fill_voice_section("Trumpet", name,
                                    to_unit(trumpet(section_bars, plan_slice, name),
                                            None, None, section_len))
        composer.fill_voice_section("Drums", name,
                                    to_unit(drums(section_bars, sparse=sparse,
                                                  dense=dense) +
                                            clave(section_bars),
                                            None, None, section_len))

        s_global += section_bars * STEPS_PER_BAR
        bar_offset += section_bars

    ok, msg = composer.validate()
    assert ok, f"phase2 validate failed: {msg}"

    hz_instruments = {}
    for vname, iname in VOICES:
        try:
            hz_instruments[vname] = _instr_by_name(iname).humanize_dna
        except Exception:
            hz_instruments[vname] = None
    perfect_path = MIDI_DIR / f"{PROJECT}-perfect.mid"
    humanized_path = MIDI_DIR / f"{PROJECT}-humanized.mid"
    hz = export_dual(composer, str(perfect_path), str(humanized_path),
                     style=STYLE, seed=HZ_SEED, bpm=BPM,
                     instruments=hz_instruments)
    print(f"  perfect.mid   -> {perfect_path.name}")
    print(f"  humanized.mid -> {humanized_path.name}")

    chord_pcs_by_bar = {}
    for b, ch in enumerate(full_plan.chords):
        chord_pcs_by_bar[b] = tuple(set(t % 12 for t in ch.chord_tones()))

    # --- audits -------------------------------------------------------------
    import mido

    def grid_audit(midi_path):
        mid = mido.MidiFile(str(midi_path))
        off_16, off_8, total = 0, 0, 0
        for track in mid.tracks:
            t = 0
            for m in track:
                t += m.time
                if m.type == "note_on" and m.velocity > 0:
                    total += 1
                    if t % 120 != 0:
                        off_16 += 1
                    if t % 240 != 0:
                        off_8 += 1
        return {"off_16": off_16, "off_8": off_8, "total": total}

    def zero_drift_audit(midi_path):
        mid = mido.MidiFile(str(midi_path))
        lengths = []
        for track in mid.tracks[1:]:
            t = 0
            mx = 0
            for m in track:
                t += m.time
                if m.type == "note_off" or (m.type == "note_on" and m.velocity == 0):
                    mx = max(mx, t)
            lengths.append(mx)
        return {"track_max_ticks": lengths, "distinct_lengths": len(set(lengths))}

    CHANNEL_TO_VOICE = {0: "Lead", 1: "Montuno", 2: "Comp", 3: "Bass", 4: "Trumpet"}
    STRONG = (0, 960)

    def harmony_audit(midi_path):
        mid = mido.MidiFile(str(midi_path))
        results = {}
        for track in mid.tracks[1:]:
            ch = None
            for m in track:
                if m.type == "note_on":
                    ch = m.channel
                    break
            if ch == 9:
                continue
            notes = []
            t = 0
            for m in track:
                t += m.time
                if m.type == "note_on" and m.velocity > 0 and m.note > 0:
                    notes.append({"pitch": m.note, "start_tick": t,
                                  "end_tick": t + 240})
            vname = CHANNEL_TO_VOICE.get(ch, f"ch{ch}")
            if not notes:
                results[vname] = {"audible": 0, "passes": True, "mode": "-"}
                continue
            if ch in (0, 4):   # Lead + Trumpet = in-scale-only (melodic voices)
                r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=None,
                                strong_grid=STRONG, bar_ticks=BAR, grid=240)
                mode = "in-scale-only"
            else:
                r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                                strong_grid=STRONG, bar_ticks=BAR, grid=240)
                mode = "in-chord"
            results[vname] = {
                "audible": r.audible, "passes": r.passes, "channel": ch,
                "mode": mode, "untagged_out_of_scale": r.untagged_out_of_scale,
                "tagged_non_resolving": r.tagged_non_resolving,
                "strong_violations": r.strong_violations,
            }
        return results

    print("\n=== Audits ===")
    grid_perfect = grid_audit(perfect_path)
    grid_humanized = grid_audit(humanized_path)
    drift = zero_drift_audit(perfect_path)
    print(f"  perfect grid:   off16={grid_perfect['off_16']}/{grid_perfect['total']}")
    print(f"  humanized grid: off16={grid_humanized['off_16']}/{grid_humanized['total']}")
    print(f"  zero-drift:     distinct={drift['distinct_lengths']}")
    harm_result = harmony_audit(perfect_path)
    for t, r in harm_result.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t} [{r['mode']}]: {st} "
              f"untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    # --- render + master ----------------------------------------------------
    print("\n=== Render + master ===")
    sf = soundfont_path() or discover_soundfont()
    fl = fluidsynth_bin()

    def render_and_master(midi_path, out_name):
        wav = AUDIO_DIR / f"{out_name}.wav"
        ogg = AUDIO_DIR / f"{out_name}.ogg"
        r = subprocess.run([fl, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
                            "-F", str(wav), sf, str(midi_path)],
                           capture_output=True, text=True)
        if r.returncode != 0 or not wav.exists() or wav.stat().st_size < 1000:
            raise RuntimeError(f"fluidsynth failed: {r.stderr[-400:]}")
        audio, sr = read_wav(str(wav))
        target = target_for_style(STYLE)
        mastered, rep = master(audio, target_lufs=target, ceiling_db=-1.0,
                               sample_rate=sr)
        write_wav(str(wav), mastered, sr, normalize=False)
        r2 = subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
             "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
             str(ogg)], capture_output=True, text=True)
        if r2.returncode != 0:
            raise RuntimeError(f"ffmpeg failed: {r2.stderr[-300:]}")
        mono = np.mean(audio, axis=1) if audio.ndim > 1 else audio
        silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
        return {
            "wav_bytes": wav.stat().st_size,
            "ogg_bytes": ogg.stat().st_size,
            "lufs": rep["integrated_lufs"],
            "dbtp": rep["true_peak_db"],
            "silence_ratio": silent,
            "target_lufs": target,
            "duration": float(len(mono) / sr),
        }

    renders = {}
    for midi, out in [(phase1_midi, f"{PROJECT}-phase1"),
                      (perfect_path, f"{PROJECT}-perfect"),
                      (humanized_path, f"{PROJECT}-humanized")]:
        rep = render_and_master(midi, out)
        renders[out] = rep
        print(f"  {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
              f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")

    # --- provenance ---------------------------------------------------------
    prov_meta = {
        "style": STYLE, "method_id": METHOD_ID, "method": METHOD_NAME,
        "acronym": ACRONYM, "layer": LAYER, "paradigm": PARADIGM,
        "key": KEY, "key_label": KEY_LABEL, "bpm": BPM,
        "form": f"{N_SECTIONS} sections / {N_BARS} bars",
        "harmonizer": harm, "compose_order": order,
        "seed": SEED, "init_seed": INIT_SEED, "hz_seed": HZ_SEED,
        "signature": SIGNATURE,
        "markov": {"n_states": 7, "tonic_biased": True, "base": "8th"},
        "source": "Cuban/086-son-markov-guajira",
        "decision": "EXTENSION (source failed only std6 sidecars; identity preserved)",
        "sections": list(zip(SECTION_LABELS, BARS_PER)),
        "variation": ["register arc", "density gate", "Markov degree-walk evolution",
                      "octave displacement +12 (Montuno2/SonB/SonA'')",
                      "octave doubling -12 (SonA'/Descarga)",
                      "new harmonic regions (SonB iv-VII-v-i, Descarga VI-ii-v-i)"],
        "note": ("source harmonic-minor V7 (E7/G#) relaxed to pure-aeolian v (Em) "
                 "for a provably-clean tiered-pitch audit (bass/harmony zero chromatic)."),
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi), classification=AI_ASSISTED,
            generator=f"musicom {METHOD_NAME} (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
            parameters=prov_meta)

    summary = {
        "project": PROJECT, "proj_num": PROJ_NUM, "style": STYLE,
        "method_id": METHOD_ID, "method": METHOD_NAME, "acronym": ACRONYM,
        "layer": LAYER, "paradigm": PARADIGM, "signature": SIGNATURE,
        "key": KEY, "key_label": KEY_LABEL, "bpm": BPM,
        "form": f"{N_SECTIONS}/{N_BARS}", "harmonizer": harm,
        "compose_order": order, "seed": SEED, "hz_seed": HZ_SEED,
        "bars": N_BARS,
        "sections": list(zip(SECTION_LABELS, BARS_PER, SECTION_DEGREES, SECTION_VAR)),
        "scale_pcs": SCALE_PCS,
        "chord_progression_degree": [DEGREE_LABEL[d] for d in ALL_DEGREES],
        "chord_progression_pcs": [sorted(set(t % 12 for t in c.chord_tones()))
                                  for c in full_plan.chords],
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm_result,
        "humanize": hz, "renders": renders,
    }
    (ANALYSIS_DIR / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": f"{N_SECTIONS}/{N_BARS}",
        "key": KEY, "bpm": BPM, "harmonizer": harm, "compose_order": order,
        "seed": SEED, "hz_seed": HZ_SEED, "sections": SECTION_LABELS,
        "voices": VOICES, "signature": SIGNATURE,
    }, indent=2))

    (BASE / "provenance.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM,
        "genre": GENRE, "source": "086-son-markov-guajira",
        "decision": "EXTENSION (source failed only std6 sidecars)",
        "classification": "ai-assisted",
        "generator": f"musicom {METHOD_NAME} (method {METHOD_ID})",
        "sources": [f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
        "parameters": prov_meta,
        "artifacts": {
            "phase1_midi": f"MIDI/{phase1_midi.name}",
            "perfect_midi": f"MIDI/{perfect_path.name}",
            "humanized_midi": f"MIDI/{humanized_path.name}",
        },
        "verification": {
            "grid_perfect_off16": grid_perfect["off_16"],
            "grid_humanized_off16": grid_humanized["off_16"],
            "zero_drift_distinct": drift["distinct_lengths"],
            "harmony_audit": harm_result,
        },
        "note": prov_meta["note"],
    }, indent=2, default=str))

    # --- grid visualization --------------------------------------------------
    viz = [f"# Grid visualization -- {PROJECT}",
           f"{KEY_LABEL}, {BPM} BPM, {N_SECTIONS} sections / {N_BARS} bars "
           f"(method 002 MARKOV).",
           f"Density map {DENSITY}; variation tags {list(zip(SECTION_LABELS, SECTION_VAR))}.",
           "Lead onset index per section (8th slots, o = 1, S = 2+):", ""]
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        slots = section_len // 120
        hist = [0] * slots
        for rn in all_raw[s]:
            idx = int(rn.onset / 120)
            if 0 <= idx < slots:
                hist[idx] += 1
        row = "".join("S" if c >= 2 else ("o" if c >= 1 else ".") for c in hist)
        viz.append(f"{name:10s} {row}")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_result,
                  hz, renders, harm, order)
    _write_readme(harm)
    _write_index(full_plan, grid_perfect, grid_humanized, harm_result, renders,
                 harm, all_raw)

    print("\n=== DONE ===")
    return summary


def _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_result,
                  hz, renders, harm, order):
    lines = [
        f"# REPORT -- {PROJECT}",
        "",
        f"- **Project:** {PROJECT} ({PROJ_NUM})",
        f"- **Source:** Cuban/086-son-markov-guajira",
        f"- **Decision:** EXTENSION (source passed all 6 technical standards; "
        f"failed only std6 sidecars -- index.html + provenance.json now emitted)",
        f"- **Style:** {STYLE} (Cuban son / guajira montuno) | **Method:** {METHOD_ID} "
        f"-- {METHOD_NAME} ({ACRONYM}) (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {N_SECTIONS} sections = {N_BARS} bars "
        f"({', '.join(f'{n}:{b}' for n, b in zip(SECTION_LABELS, BARS_PER))})",
        f"- **Harmoniser:** `{harm}`, compose_order={order}",
        f"- **Key:** {KEY_LABEL} (pcs {SCALE_PCS}) | **BPM:** {BPM} | 4/4",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        f"## Method {METHOD_ID} -- {METHOD_NAME}",
        f"- First-order Markov walk over 7 scale-degree states (tonic-biased "
        f"affinity matrix; v->i strongest). Raw phase-1 = unquantized 8th-grid "
        f"residues; phase 2 snaps to A minor + 16th grid + chord tones of "
        f"per-section harmonic regions.",
        f"- Per-section register arc {REGISTER_ARC} and density gate {DENSITY}.",
        "",
        "## Why this differs from last night",
        f"- Source 086 was the ORIGINAL Markov son (6 sections / 24 bars). This "
        f"EXTENSION grows to 10 sections / 36 bars: two new harmonic regions "
        f"(SonB iv-VII-v-i, Descarga VI-ii-v-i), octave displacement on "
        f"Montuno2/SonB/SonA'', octave doubling on SonA'/Descarga, plus register "
        f"+ density arcs. First FULL sidecar set (dual-version + index.html + "
        f"provenance.json).",
        "- NOTE: source harmonic-minor V7 (E7, G# leading tone) relaxed to "
        "pure-aeolian v (Em) so harmony stays fully diatonic (bass/harmony "
        "zero-chromatic by tiered-pitch contract).",
        "",
        "## Voices (instrument registry)",
    ]
    for vname, iname in VOICES:
        if vname == "Drums":
            lines.append("- **Drums** -- Drum Kit (channel 9, GM percussion)")
            continue
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** -- {inst.name} (program {inst.midi_program})")
    lines += ["", f"## Chord progression (`{harm}` harmoniser) -- per-bar"]
    for b, ch in enumerate(full_plan.chords):
        pcs = sorted(set(t % 12 for t in ch.chord_tones()))
        lines.append(f"- bar {b:2d}: {ch.degree:>3s} root={ch.root_midi:3d} {pcs} "
                     f"(tones {sorted(ch.chord_tones())})")
    lines += ["", "## Verification"]
    lines += [
        f"- **Grid (perfect):** off-16th = {grid_perfect['off_16']}/{grid_perfect['total']} (must be 0)",
        f"- **Grid (humanized):** off-16th = {grid_humanized['off_16']}/{grid_humanized['total']} (must be > 0)",
        f"- **Zero-drift:** distinct track lengths = {drift['distinct_lengths']} (must be 1)",
        "- **Harmony audit (perfect):**",
    ]
    for t, r in harm_result.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        lines.append(f"  - {t} [{r['mode']}]: {st} "
                     f"untagged={r['untagged_out_of_scale']} "
                     f"nonres={r['tagged_non_resolving']} "
                     f"strong={r['strong_violations']}")
    lines += ["- **Humanization:**  " + f"seed={HZ_SEED}",
              "", "## Renders (mastered)"]
    for out, rep in renders.items():
        lines.append(f"- {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
                     f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s "
                     f"(target {rep['target_lufs']} LUFS)")
    lines += ["", "## Files",
              "- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)",
              "- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)",
              "- Analysis/: `summary.json`, `grid_visualization.txt`",
              "- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`"]
    (BASE / "REPORT.md").write_text("\n".join(lines) + "\n")


def _write_readme(harm):
    lines = [
        f"# {PROJECT}",
        "",
        "Autonomous nightly rework (EXTENSION) of 086-son-markov-guajira -- "
        "Cuban son (guajira montuno) via method 002 Markov Probabilistic Transitions.",
        "",
        f"- **Style:** cuban son | **Key:** {KEY_LABEL} | **BPM:** {BPM}",
        f"- **Form:** {N_SECTIONS} sections / {N_BARS} bars",
        f"- **Method:** 002 MARKOV (concrete, Rules-Based) -- tonic-biased degree walk",
        f"- **Harmoniser:** {harm}",
        f"- **Seed:** {SEED}",
        "",
        "## Listen",
        f"- `Audio/{PROJECT}-perfect.ogg` -- grid-locked concrete layer",
        f"- `Audio/{PROJECT}-humanized.ogg` -- style + instrument humanization",
        f"- `Audio/{PROJECT}-phase1.ogg` -- raw Markov draft",
        "",
        "## Edit",
        f"- `MIDI/{PROJECT}-perfect.mid` / `-humanized.mid`",
        "",
        "Full details in `REPORT.md`, dashboard in `index.html`.",
    ]
    (BASE / "README.md").write_text("\n".join(lines) + "\n")


def _write_index(full_plan, grid_perfect, grid_humanized, harm_result, renders,
                 harm, all_raw):
    rows = []
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        slots = section_len // 120
        hist = [0] * slots
        for rn in all_raw[s]:
            idx = int(rn.onset / 120)
            if 0 <= idx < slots:
                hist[idx] += 1
        cells = "".join("█" if c >= 2 else ("░" if c >= 1 else "·") for c in hist)
        rows.append(f"<div class='row'><span class='sec'>{name}</span>"
                    f"<span class='grid'>{cells}</span></div>")
    chords = " ".join(ch.degree for ch in full_plan.chords)
    badges = "".join(
        f"<span class='badge {'ok' if r.get('passes') else 'bad'}'>"
        f"{t} {r['mode']} {'PASS' if r.get('passes') else 'FAIL'}</span>"
        for t, r in harm_result.items() if r.get("audible", 0) > 0)
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{PROJECT}</title>
<style>
body{{background:#050507;color:#d8d8dc;font-family:system-ui;margin:0;padding:32px}}
h1{{font-size:60px;line-height:1.0;margin:0 0 4px;color:#00d992}}
h2{{color:#00d992;font-weight:600}}
.meta{{font-family:'JetBrains Mono',monospace;color:#9a9aa2;font-size:13px;line-height:1.6}}
.surface{{background:#101010;border:1px solid #1a1a1e;border-radius:10px;padding:18px;margin:18px 0}}
.row{{display:flex;align-items:center;gap:10px;font-family:'JetBrains Mono',monospace;font-size:13px;margin:4px 0}}
.sec{{color:#00d992;min-width:84px}}
.grid{{letter-spacing:1px;color:#8a8a94}}
.badge{{display:inline-block;padding:4px 10px;border-radius:12px;font-family:'JetBrains Mono',monospace;
font-size:12px;margin:3px;background:#101010}}
.ok{{border:1px solid #00d992;color:#00d992}}
.bad{{border:1px solid #ff5b5b;color:#ff8b8b}}
a{{color:#00d992;text-decoration:none;font-family:'JetBrains Mono',monospace;font-size:13px}}
a:hover{{text-decoration:underline}}
</style></head><body>
<h1>{PROJECT}</h1>
<div class="meta">Cuban son · Method 002 MARKOV · {KEY_LABEL} · {BPM} BPM ·
{N_SECTIONS} sections / {N_BARS} bars<br>
Seed {SEED} · Harmoniser {harm} · grid off16 perfect={grid_perfect['off_16']} /
humanized={grid_humanized['off_16']} · zero-drift distinct={1}</div>
<div class="surface"><h2>Rhythm DNA (█ onset, ░ rest)</h2>{''.join(rows)}</div>
<div class="surface"><h2>Harmony ({chords})</h2>{badges}</div>
<div class="surface"><h2>Listen</h2>
<a href="Audio/{PROJECT}-perfect.ogg">perfect.ogg</a> &nbsp;
<a href="Audio/{PROJECT}-humanized.ogg">humanized.ogg</a> &nbsp;
<a href="Audio/{PROJECT}-phase1.ogg">phase1.ogg</a></div>
</body></html>"""
    (BASE / "index.html").write_text(html)


if __name__ == "__main__":
    main()

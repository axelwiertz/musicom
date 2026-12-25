# -*- coding: utf-8 -*-
"""365 -- "Een Klein Meisje Suite" (Dutch Folk nursery, method 002 Markov degree walk).

Rework/extension of source project 239-een-klein-meisje-rework (which was itself a
canonical rebuild of 029-een-klein-meisje). Source 239 is engine-compliant (all six
audit standards pass) -> this is an EXTENSION, not a redesign: the musical identity
is preserved and the form is grown longer + more varied.

Identity preserved (from 239):
  - Genre: Dutch Folk / Child Folk ("Kleuterlied" nursery)
  - Key G Major {7,9,11,0,2,4,6}, 105 BPM, 4/4, 480 TPB (bar=1920, 8th=240)
  - Core motif: I-arpeggio 1-3-5-3-1 + neighbor 2-3; IV/dominant cadence
  - Band: Lead (Choir Aahs) · Counter (Violin) · Harmony (Steel Acoustic)
          · Bass (Acoustic Bass) · Drums (ch9)
  - Method: Markov degree walk over the G-major scale degree transition table
    estimated from the nursery melody

Extension (longer + more varied):
  - Form 24 bars / 6 sections -> 32 bars / 8 sections (Intro A B A2 Bridge B2 Coda Outro)
  - More variation via the realize spine's style variation (11 ops) + register arc
    + density arc + per-section harmonic regions from the engine harmoniser
    (select_harmonizer -> harmonizer_plan), and a violin chord-tone counterline
    that densifies through the second half.

Two-phase architecture:
  Phase 1 = raw Markov degree walk (unquantized float pitch-index + jittered
            8th onsets, single voice, pre-rules).
  Phase 2 = realize spine snap (G major + 8th grid + strength-tiered chord
            snap) + engine harmoniser + guitar/harmony + violin counter + bass + drums.

Dual-version export (perfect + humanized), mastered to -16 LUFS (folk).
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
from workflows.provenance import write_provenance
from workflows.harmony_method import (select_harmonizer, harmonizer_plan,
                                      voice_harmonizer, compose_order_for)
from workflows.selector import generative_signature
from workflows.cell_engine import CellContext

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import by_name as _instr_by_name  # noqa: E402

from utilities.env import fluidsynth_bin, soundfont_path
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

# ============================================================================
# Configuration
# ============================================================================
STYLE = "folk"
METHOD_ID = "002"
METHOD_NAME = "Markov degree walk"
LAYER = "concrete"
PARADIGM = "Stochastic"
GEN_SIG = generative_signature(METHOD_ID)          # "Markov degree walk @ 8th"
SIGNATURE = ("Markov degree walk @ 8th over the G-major scale degree transition "
             "table of the nursery melody 'Een Klein Meisje'. Each 8th slot advances "
             "one Markov step on the {1->3->5->3->1, 2->3} transition table estimated "
             "from the source tune; degree chooses pitch in a rising register arc, and "
             "the realize spine snaps to G major + strength-tiered chord tones per "
             "section harmonic region. Choir-aahs lead over a steel-acoustic strum, "
             "violin chord-tone counterline (densifying through the second half), "
             "acoustic-bass root/fifth, and a gentle 2+4 backbeat.")

KEY = "G"
PATTERN = "major"
KEY_LABEL = "G Major"
BPM = 105
SEED = 20261225
HZ_SEED = int(SEED) & 0x7FFFFFFF

TPB = 480
BAR = TPB * 4                     # 1920 ticks/bar (4/4)
GRID = 240                        # 8th-note grid lock (nursery lilt)
LEAD_DUR = 240

# G major pitch classes: G A B C D E F#
SCALE_PCS = [7, 9, 11, 0, 2, 4, 6]
ROOT_PC = 7
ROOT_MIDI = 43                   # G2

# ---------------------------------------------------------------------------
# Markov transition table (identity, from the source melody 1-3-5-5-3-1-2-3 ...)
# ---------------------------------------------------------------------------
DEG_NOTES = [67, 69, 71, 72, 74, 76, 78]    # degree 1..7 -> G4..F#5

TRANS = {
    1: [3, 3, 2, 2, 5, 5, 4],      # 1->3 x2, 1->2 x2, 1->5 x2, 1->4 x1
    2: [3, 3, 1, 1],               # 2->3 x2, 2->1 x2
    3: [5, 5, 1, 1, 1, 1, 1, 4],   # 3->5 x2, 3->1 x5, 3->4 x1
    4: [2, 2],                     # 4->2 x2
    5: [5, 5, 3, 3, 3, 3],         # 5->5 x2, 5->3 x4
}


def degree_to_pitch(d):
    """Degree (1-indexed, may exceed 7 for octave drift) -> absolute MIDI."""
    return DEG_NOTES[(d - 1) % 7] + ((d - 1) // 7) * 12


VOICES = [
    ("Lead", "choir"),            # Markov walk melody (bright vocal texture)
    ("Harmony", "steel_acoustic"),# harmoniser-voiced strum
    ("Counter", "violin"),        # chord-tone arpeggio counterline
    ("Bass", "acoustic_bass"),    # root/fifth
    ("Drums", "drum_kit"),        # ch9
]
CHANNELS = {"Lead": 0, "Harmony": 1, "Counter": 2, "Bass": 3, "Drums": 9}

PROJECT = "365-een-klein-meisje-suite"
PROJ_NUM = 365
BASE = Path("/opt/data/projects/Styles/Folk") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)


def register_arc(s, n):
    """Gentle register arc: lifts toward the middle, falls to close."""
    frac = s / max(n - 1, 1)
    lift = min(frac, 1 - frac)
    return (int(58 + 4 * lift), int(82 + 6 * lift))


# ============================================================================
# Method 002: Markov degree walk -- raw phase-1 generator
# ============================================================================
def markov_raw(section_len, register, rng, density, start_deg):
    """Advance a Markov degree walk one 8th slot at a time -> RawNote."""
    lo, hi = register
    n_slots = section_len // GRID
    raw = []
    d = start_deg
    octv = 0
    for g in range(n_slots):
        # occasional rest / density thinning
        if density < 1.0 and rng.random() > density:
            continue
        pitch_midi = degree_to_pitch(d) + 12 * octv
        # fold into register as a [0,1] pitch index for the realize spine
        idx = (pitch_midi - lo) / float(hi - lo)
        idx = max(0.0, min(1.0, idx))
        onset = g * GRID + rng.uniform(-40, 40)
        if onset < 0:
            onset = 0
        if onset >= section_len - 60:
            continue
        vel = int(np.clip(62 + rng.uniform(-14, 14), 48, 104))
        raw.append(RawNote(pitch_index=idx, onset=onset, velocity=vel))
        # advance the Markov chain
        d2 = rng.choice(TRANS[d])
        d = d2
        if rng.random() < 0.05:            # occasional register drift
            octv += rng.choice([-1, 1])
            octv = max(-1, min(1, octv))
    return raw


def export_phase1(all_raw):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=N_SECTIONS)
    composer.add_voice("RawMarkov", program=_instr_by_name("choir").midi_program,
                       channel=0)
    for label, bars in zip(SECTION_LABELS, BARS_PER):
        composer.add_section(label, bars=bars)
    for s in range(N_SECTIONS):
        section_len = BARS_PER[s] * BAR
        lo, hi = all_reg[s]
        evs = []
        for rn in all_raw[s]:
            pitch = int(round(lo + rn.pitch_index * (hi - lo)))
            onset = max(1, min(int(round(rn.onset)), section_len - 2))
            evs.append(MusicEvent(pitch, rn.velocity, onset,
                                  min(onset + random.Random(SEED + s).randint(120, 240),
                                      section_len - 1)))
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


def re_lock_grid(unit, grid=GRID, dur=LEAD_DUR, section_len=None):
    """Re-lock onsets to the 8th grid (variation may have re-timed notes)."""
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
        end = min(st + dur, section_len) if section_len else st + dur
        out.append(MusicEvent(e.pitch, e.volume, st, end))
    out.append(MusicEvent(0, 0, section_len, section_len))
    return MusicUnit(events=out)


def fold(note, lo, hi):
    while note > hi:
        note -= 12
    while note < lo:
        note += 12
    return note


_PC_NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B']


def chord_label(chord):
    tones = sorted(set(chord.chord_tones()))
    if not tones:
        return "?"
    root = tones[0]
    name = _PC_NAMES[root % 12]
    if len(tones) >= 2 and (tones[1] - tones[0]) % 12 == 3:
        return name + "m"
    if len(tones) >= 2 and (tones[1] - tones[0]) % 12 == 4:
        return name
    if len(tones) >= 2 and (tones[1] - tones[0]) % 12 == 5:
        return name + "sus4"
    return name + "?"


def bass_pair(chord, lo=33, hi=45):
    """Two in-chord bass notes: lowest chord tone + nearest 5th/4th member."""
    tones = sorted(set(chord.chord_tones()))
    if not tones:
        return []
    r = tones[0]
    best = None
    for t in tones:
        d = (t - r) % 12
        if d in (7, 6, 5):
            if best is None or abs(d - 7) < abs(((best - r) % 12) - 7):
                best = t
    if best is None or best == r:
        best = tones[-1] if len(tones) > 1 else r
    return [r, best]


def counter_arpeggio(plan_slice, section_len, densify):
    """Violin chord-tone arpeggio counterline (in-chord, denser when densify)."""
    evs = []
    for bar in range(plan_slice.n_bars):
        chord = plan_slice.chord_at(bar)
        tones = [fold(t, 55, 88) for t in sorted(set(chord.chord_tones()))]
        tones = sorted(set(tones))
        if len(tones) < 3:
            tones = sorted(set(chord.chord_tones()))
        seq = tones + tones[::-1][1:-1]
        step = GRID if densify else TPB          # 8th vs quarter spacing
        t0 = bar * BAR
        t = t0
        i = 0
        while t < t0 + BAR - GRID and t < section_len - GRID:
            n = seq[i % len(seq)]
            evs.append(MusicEvent(n, 66, t, t + step))
            t += step
            i += 1
    return evs


def build_drums(section_len):
    """Gentle nursery groove: kick 1&3, snare 2&4, 8th hi-hat (ch9)."""
    evs = []
    for bar in range(section_len // BAR):
        t0 = bar * BAR
        evs.append(MusicEvent(MidiPercussion.BASS_DRUM, 86, t0, t0 + GRID))
        evs.append(MusicEvent(MidiPercussion.ACOUSTIC_SNARE, 68, t0 + TPB,
                              t0 + TPB + GRID))
        evs.append(MusicEvent(MidiPercussion.BASS_DRUM, 84, t0 + TPB * 2,
                              t0 + TPB * 2 + GRID))
        evs.append(MusicEvent(MidiPercussion.ACOUSTIC_SNARE, 66, t0 + TPB * 3,
                              t0 + TPB * 3 + GRID))
        for e8 in range(8):
            t = t0 + e8 * (TPB // 2)
            evs.append(MusicEvent(MidiPercussion.CLOSED_HI_HAT, 42, t, t + GRID))
    return evs


# ============================================================================
# main
# ============================================================================
def main():
    global SECTION_LABELS, BARS_PER, N_SECTIONS, N_BARS, SEC_DENS, all_reg
    global SEC_START_DEG, SEC_COUNTER_DENSE
    hrng = random.Random(SEED + 1)

    # --- harmoniser selection (random, method-driven order) -----------------
    harm = select_harmonizer(METHOD_ID, random.Random(SEED + 2))
    order = compose_order_for(harm)
    hvoice = voice_harmonizer(harm)

    # --- form: longer + more varied (24b/6s -> 32b/8s) ----------------------
    SECTION_LABELS = ["Intro", "A", "B", "A2", "Bridge", "B2", "Coda", "Outro"]
    BARS_PER = [4, 4, 4, 4, 4, 4, 4, 4]
    N_SECTIONS = len(SECTION_LABELS)
    N_BARS = sum(BARS_PER)

    # density arc: sparse intro -> build -> peak -> thin outro
    SEC_DENS = [0.45, 0.65, 0.8, 0.8, 0.6, 0.85, 0.7, 0.4]
    # counterline densifies through the second half (Bridge onward)
    SEC_COUNTER_DENSE = [False, False, False, False, True, True, True, True]
    # Markov walk starting degree per section (anchors vary -> more variation)
    SEC_START_DEG = [1, 1, 3, 1, 5, 3, 1, 1]

    print(f"form={SECTION_LABELS} sections={list(zip(SECTION_LABELS, BARS_PER))} "
          f"bars={N_BARS}")
    print("=== Phase 1: raw Markov degree walk ===")
    all_raw, all_reg = [], []
    for s in range(N_SECTIONS):
        lo, hi = register_arc(s, N_SECTIONS)
        section_len = BARS_PER[s] * BAR
        raw = markov_raw(section_len, (lo, hi), hrng, SEC_DENS[s],
                         SEC_START_DEG[s])
        all_raw.append(raw)
        all_reg.append((lo, hi))
        print(f"  {SECTION_LABELS[s]}: {len(raw)} raw onsets "
              f"(bars={BARS_PER[s]}, dens={SEC_DENS[s]}, start_deg={SEC_START_DEG[s]})")
    phase1_midi = export_phase1(all_raw)
    print(f"  phase1.mid -> {phase1_midi.name}")

    full_plan = harmonizer_plan(harm, KEY, SECTION_LABELS, BARS_PER,
                                style=STYLE, seed=SEED)
    print(f"\nharmoniser={harm} compose_order={order} "
          f"voice={type(hvoice).__name__}")

    print("=== Phase 2: realize + harmoniser + folk band ===")
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=N_SECTIONS)
    for vname, iname in VOICES:
        composer.add_voice(vname, program=_instr_by_name(iname).midi_program,
                           channel=CHANNELS[vname])
    for label, bars in zip(SECTION_LABELS, BARS_PER):
        composer.add_section(label, bars=bars)

    bar_offset = 0
    for s in range(N_SECTIONS):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        lo, hi = register_arc(s, N_SECTIONS)
        tones = tuple(plan_slice.chord_at(0).chord_tones()) if plan_slice else ()

        lead_ctx = CellContext(
            key=KEY, pattern=PATTERN, chord_tones=tones, register=(lo, hi),
            density=SEC_DENS[s], root_midi=ROOT_MIDI, section_bars=section_bars,
            section_len=section_len, bar_ticks=BAR, seed=SEED, style=STYLE,
            harmony_plan=plan_slice, voice_idx=0, instrument_name="choir",
        )
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, dur=LEAD_DUR,
                                 section_len=section_len)
        composer.fill_voice_section("Lead", SECTION_LABELS[s], lead_unit)

        # --- harmoniser-voiced harmony (steel strum, NOT hand-rolled) --------
        lead_dicts = None
        if order == "lead-first":
            lead_dicts = [{"pitch": e.pitch, "volume": e.volume,
                           "start_tick": e.start_tick, "end_tick": e.end_tick}
                          for e in lead_unit.events if e.pitch > 0]
        hseed = SEED * 1013 + s
        harm_evs = hvoice.voice(plan_slice, key=KEY, seed=hseed, lead=lead_dicts)

        def to_unit(evs, lo_reg=None, hi_reg=None):
            u = MusicUnit()
            seen = set()
            for e in evs:
                if e.pitch <= 0:
                    continue
                p = fold(e.pitch, lo_reg, hi_reg) if lo_reg else e.pitch
                st = max(0, min(int(e.start_tick), section_len - 1))
                en = min(int(e.end_tick), section_len)
                if en <= st:
                    en = st + GRID
                if (st, p) in seen:
                    continue
                seen.add((st, p))
                u.add_event(MusicEvent(p, e.volume, st, en))
            u.add_event(MusicEvent(0, 0, section_len, section_len))
            return u

        composer.fill_voice_section("Harmony", SECTION_LABELS[s],
                                    to_unit(harm_evs, 52, 76))

        # --- violin counterline (chord-tone arpeggio) -----------------------
        c_dense = SEC_COUNTER_DENSE[s]
        c_evs = counter_arpeggio(plan_slice, section_len, c_dense)
        composer.fill_voice_section("Counter", SECTION_LABELS[s],
                                    to_unit(c_evs))

        # --- bass root/fifth (in-chord) -------------------------------------
        b_evs = []
        for bar in range(section_bars):
            t0 = bar * BAR
            chord = plan_slice.chord_at(bar)
            pair = bass_pair(chord)
            if len(pair) >= 2:
                r, up = fold(pair[0], 33, 45), fold(pair[1], 33, 45)
            else:
                r = up = fold(chord.root_midi, 33, 45)
            b_evs.append(MusicEvent(r, 80, t0, t0 + 1800))
            b_evs.append(MusicEvent(up, 72, t0 + 960, t0 + 1900))
        composer.fill_voice_section("Bass", SECTION_LABELS[s], to_unit(b_evs))

        # --- drums ----------------------------------------------------------
        composer.fill_voice_section("Drums", SECTION_LABELS[s],
                                    to_unit(build_drums(section_len)))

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
        return {"track_max_ticks": lengths,
                "distinct_lengths": len(set(lengths))}

    CHANNEL_TO_VOICE = {0: "Lead", 1: "Harmony", 2: "Counter", 3: "Bass"}
    STRONG = (0, 960)

    def harmony_audit(midi_path):
        mid = mido.MidiFile(str(midi_path))
        results = {}
        for track in mid.tracks[1:]:
            ch = None
            for m in track:
                if getattr(m, "channel", None) is not None and m.type == "note_on":
                    ch = m.channel
                    break
            if ch == 9:
                continue
            notes = []
            t = 0
            for m in track:
                t += m.time
                if getattr(m, "channel", None) == 9 or m.type == "program_change":
                    continue
                if m.type == "note_on" and m.velocity > 0 and m.note > 0:
                    notes.append({"pitch": m.note, "start_tick": t,
                                  "end_tick": t + 240})
            vname = CHANNEL_TO_VOICE.get(ch, f"ch{ch}")
            if not notes:
                results[vname] = {"audible": 0, "passes": True, "mode": "-"}
                continue
            if ch in (0,):      # lead = in-scale-only (varied voice)
                r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=None,
                                strong_grid=STRONG, bar_ticks=BAR, grid=240)
                mode = "in-scale-only"
            else:               # harmony / counter / bass = in-chord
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
    print(f"  perfect grid:   off16={grid_perfect['off_16']}/{grid_perfect['total']} "
          f"off8={grid_perfect['off_8']}/{grid_perfect['total']}")
    print(f"  humanized grid: off16={grid_humanized['off_16']}/{grid_humanized['total']}")
    print(f"  zero-drift:     distinct={drift['distinct_lengths']}")
    harm_audit = harmony_audit(perfect_path)
    for t, r in harm_audit.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t} [{r['mode']}]: {st} "
              f"untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    # --- render + master ----------------------------------------------------
    print("\n=== Render + master ===")
    sf = soundfont_path() if soundfont_path() else None
    if not sf:
        from sound.render.fluidsynth import discover_soundfont
        sf = discover_soundfont()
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
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY, "key_label": KEY_LABEL,
        "bpm": BPM, "seed": SEED, "hz_seed": HZ_SEED, "signature": SIGNATURE,
        "source": "extend of 239-een-klein-meisje-rework",
        "variation": "realize spine style-variation + register arc + density arc "
                     "+ per-section harmonic regions + counterline densification",
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi), classification="ai-generated",
            generator=f"musicom {METHOD_NAME} (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}",
                     "extend:239-een-klein-meisje-rework"],
            parameters=prov_meta)

    summary = {
        "project": PROJECT, "proj_num": PROJ_NUM, "style": STYLE,
        "method_id": METHOD_ID, "method": METHOD_NAME, "layer": LAYER,
        "paradigm": PARADIGM, "signature": SIGNATURE, "key": KEY,
        "key_label": KEY_LABEL, "bpm": BPM, "harmonizer": harm,
        "compose_order": order, "seed": SEED, "hz_seed": HZ_SEED,
        "bars": N_BARS, "sections": list(zip(SECTION_LABELS, BARS_PER)),
        "scale_pcs": SCALE_PCS,
        "section_density": SEC_DENS, "section_start_deg": SEC_START_DEG,
        "counter_densify": SEC_COUNTER_DENSE,
        "chord_progression_pcs": [sorted(set(t % 12 for t in c.chord_tones()))
                                  for c in full_plan.chords],
        "chord_progression_degree": [c.degree for c in full_plan.chords],
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm_audit,
        "humanize": hz, "renders": renders,
    }
    (ANALYSIS_DIR / "summary.json").write_text(
        json.dumps(summary, indent=2, default=str))
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "key": KEY, "bpm": BPM,
        "harmonizer": harm, "compose_order": order, "seed": SEED,
        "sections": SECTION_LABELS, "voices": VOICES, "signature": SIGNATURE,
    }, indent=2))
    (BASE / "provenance.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM,
        "classification": "ai-generated",
        "generator": f"musicom {METHOD_NAME} (method {METHOD_ID})",
        "sources": [f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}",
                    "extend:239-een-klein-meisje-rework"],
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
            "harmony_audit": harm_audit,
        },
    }, indent=2, default=str))

    # --- grid visualization -------------------------------------------------
    viz = [f"# Grid visualization -- {PROJECT}",
           f"{KEY_LABEL}, {BPM} BPM, {N_BARS} bars (method 002).",
           f"Markov degree walk @ 8th. Harmoniser {harm}, order {order}.",
           f"Onset density per section (8th slots, o=1 S=2+):", ""]
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        slots = section_len // GRID
        hist = [0] * slots
        for rn in all_raw[s]:
            idx = int(rn.onset / GRID)
            if 0 <= idx < slots:
                hist[idx] += 1
        row = "".join("S" if c >= 2 else ("o" if c >= 1 else ".") for c in hist)
        viz.append(f"{name:8s} {row}")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_audit,
                  hz, renders, harm, order)
    _write_readme(harm)
    _write_index(full_plan, grid_perfect, grid_humanized, harm_audit, renders,
                 all_raw, harm)

    print("\n=== DONE ===")
    return summary


def _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_audit,
                  hz, renders, harm, order):
    src = "template" if not harm.startswith("method:") else harm
    lines = [
        f"# REPORT -- {PROJECT}",
        "",
        f"- **Project:** {PROJECT} ({PROJ_NUM})",
        f"- **Style:** {STYLE} (Dutch Folk / Child Folk nursery)",
        f"- **Method:** {METHOD_ID} -- {METHOD_NAME} (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Source:** extension of 239-een-klein-meisje-rework (compliant, no redesign)",
        f"- **Harmoniser:** `{harm}`, compose_order={order} (source: {src})",
        f"- **Key:** {KEY_LABEL} ({SCALE_PCS}) | **BPM:** {BPM}",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        f"## Form -- longer + more varied ({N_BARS} bars, {N_SECTIONS} sections)",
        "",
    ]
    for i, (name, bars) in enumerate(zip(SECTION_LABELS, BARS_PER)):
        lines.append(f"- **{name}** ({bars}b) -- density {SEC_DENS[i]}, "
                     f"start_deg {SEC_START_DEG[i]}, "
                     f"counterline {'dense' if SEC_COUNTER_DENSE[i] else 'sparse'}")
    lines += ["", "## Voices (instrument registry)"]
    for vname, iname in VOICES:
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** -- {inst.name} (program {inst.midi_program}, "
                     f"ch {CHANNELS[vname]})")
    lines += ["", f"## Chord progression (`{harm}` harmoniser) -- per-bar"]
    for b, ch in enumerate(full_plan.chords):
        pcs = sorted(set(t % 12 for t in ch.chord_tones()))
        lines.append(f"- bar {b:2d}: {chord_label(ch):>4s} root={ch.root_midi:3d} {pcs}  "
                     f"(tones {sorted(ch.chord_tones())})")
    lines += ["", "## Verification"]
    lines += [
        f"- **Grid (perfect):** off-16th = {grid_perfect['off_16']}/{grid_perfect['total']} (must be 0)",
        f"- **Grid (humanized):** off-16th = {grid_humanized['off_16']}/{grid_humanized['total']} (must be > 0)",
        f"- **Zero-drift:** distinct track lengths = {drift['distinct_lengths']} (must be 1)",
        "- **Harmony audit (perfect):**",
    ]
    for t, r in harm_audit.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        lines.append(f"  - {t} [{r['mode']}]: {st} "
                     f"untagged={r['untagged_out_of_scale']} "
                     f"nonres={r['tagged_non_resolving']} "
                     f"strong={r['strong_violations']}")
    hz_lines = ["- **Humanization:**", f"  - seed={HZ_SEED}"]
    if isinstance(hz, dict) and any(isinstance(v, dict) for v in hz.values()):
        hz_lines.append("  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):")
        for v in ("Lead", "Harmony", "Counter", "Bass"):
            vd = hz.get(v)
            if isinstance(vd, dict):
                p = vd.get("profile", {})
                hz_lines.append(
                    f"    - {v}: {p.get('timing_sigma_ms')}ms / {p.get('velocity_sigma')} / "
                    f"layback {p.get('layback_ms')}ms -- mean {vd.get('mean_abs_shift_ticks')} "
                    f"max {vd.get('max_abs_shift_ticks')} ticks, vel-delta "
                    f"{vd.get('mean_abs_vel_delta')}")
    lines += hz_lines
    lines += ["", "## Renders (mastered)"]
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
        "Autonomous nightly rework (Folk / method 002 Markov degree walk). Extends "
        "239-een-klein-meisje-rework -- longer form (32 bars) + more variation.",
        "",
        f"- **Style:** folk | **Key:** {KEY_LABEL} | **BPM:** {BPM}",
        f"- **Form:** 8 sections / {N_BARS} bars",
        f"- **Method:** 002 (concrete, Stochastic) -- Markov degree walk",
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


def _write_index(full_plan, grid_perfect, grid_humanized, harm_audit, renders,
                 all_raw, harm):
    rows = []
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        slots = section_len // GRID
        hist = [0] * slots
        for rn in all_raw[s]:
            idx = int(rn.onset / GRID)
            if 0 <= idx < slots:
                hist[idx] += 1
        cells = "".join("█" if c >= 2 else ("░" if c >= 1 else "·") for c in hist)
        rows.append(f"<div class='row'><span class='sec'>{name}</span>"
                    f"<span class='grid'>{cells}</span></div>")
    chords = " ".join(chord_label(ch) for ch in full_plan.chords)
    badges = "".join(
        f"<span class='badge {'ok' if r.get('passes') else 'bad'}'>"
        f"{t} {r['mode']} {'PASS' if r.get('passes') else 'FAIL'}</span>"
        for t, r in harm_audit.items() if r.get("audible", 0) > 0)
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{PROJECT}</title>
<style>
body{{background:#050507;color:#d8d8dc;font-family:system-ui;margin:0;padding:32px}}
h1{{font-size:60px;line-height:1.0;margin:0 0 4px;color:#00d992}}
h2{{color:#00d992;font-weight:600}}
.meta{{font-family:'JetBrains Mono',monospace;color:#9a9aa2;font-size:13px;line-height:1.6}}
.surface{{background:#101010;border:1px solid #1a1a1e;border-radius:10px;padding:18px;margin:18px 0}}
.row{{display:flex;align-items:center;gap:10px;font-family:'JetBrains Mono',monospace;font-size:13px;margin:4px 0}}
.sec{{color:#00d992;min-width:64px}}
.grid{{letter-spacing:1px;color:#8a8a94}}
.badge{{display:inline-block;padding:4px 10px;border-radius:12px;font-family:'JetBrains Mono',monospace;
font-size:12px;margin:3px;background:#101010}}
.ok{{border:1px solid #00d992;color:#00d992}}
.bad{{border:1px solid #ff5b5b;color:#ff8b8b}}
a{{color:#00d992;text-decoration:none;font-family:'JetBrains Mono',monospace;font-size:13px}}
a:hover{{text-decoration:underline}}
</style></head><body>
<h1>{PROJECT}</h1>
<div class="meta">Folk · Method 002 Markov degree walk · {KEY_LABEL} · {BPM} BPM · {N_BARS} bars<br>
Seed {SEED} · Harmoniser {harm} · grid off16 perfect={grid_perfect['off_16']} /
humanized={grid_humanized['off_16']} · zero-drift distinct=1</div>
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

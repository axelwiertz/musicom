# -*- coding: utf-8 -*-
"""334-rock-braid-group -- Rock via Artin Braid Group Composition (method 129).

Nightly composition job (2026-12-09). Selection (seeded 2026120923):
  style=Rock, method=129 Artin Braid Group Composition (ABGC, CONCRETE layer,
  Rules-Based), form=verse-chorus, harmoniser=chordarp (template source),
  compose_order=harmony-first, key=A major (ionian), 120 BPM.

METHOD (129 ABGC)
  Treat the n pitch-carrying strands (Lead guitar / Rhythm guitar / Keys) as
  the n strands of the braid group B_3 = <sigma_1, sigma_2 | sigma_1 sigma_2
  sigma_1 = sigma_2 sigma_1 sigma_2>. Each syllable sigma_i^+/-1 swaps the
  registral POSITIONS of the two adjacent strands (Stimmtausch / voice
  exchange): pitch follows position, identity follows strand, so every
  vertical slice is a complete sonority and the pc-set cycles through its 3
  registrations. Writhe = sum of crossing signs = the tension curve (drives
  velocity); the half-twist Delta_3 = sigma_1 sigma_2 sigma_1 = the cadential
  reversal cascade in the outro (verified below: Delta_3 reverses strand
  order). The ladder (the 3 chord tones, spread across 3 registers) changes
  per bar with the chordarp progression, so the braid re-voices a MOVING
  sonority.

TWO-PHASE
  Phase 1 (raw): single "RawBraid" voice = the top-position pitch walk, with
    jittered (off-grid) onsets + writhe-scaled float pitch (pre-rules).
  Phase 2 (rules): 3 braid strands + chordarp-voiced Harmony pad + rock Bass +
    Drums; chord-tone snap, 8th-grid snap, voice-leading/register enforcement.
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.
"""

import json
import os
import sys
import hashlib
import random

from structures import MusicUnit, MusicEvent, MidiPercussion
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.humanize import export_dual
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.pitch_audit import audit_voice
from workflows.musicom_workflow import pick_form, form_to_sections
from workflows.harmony_method import (
    select_harmonizer, harmonizer_plan, compose_order_for, voice_harmonizer)
from workflows.harmony_plan import Chord, HarmonyPlan
from visualization.grid import write_grid_visualization
from rules.harmony import KEY_OFFSET

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import (  # noqa: E402
    DISTORTION_GUITAR, OVERDRIVEN_GUITAR, ELECTRIC_PIANO_2, STRING_ENSEMBLE,
    PICK_BASS, DRUM_KIT)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Rock"
STYLE = "rock"
PROJECT = "334-rock-braid-group"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 120
TPB = 480
BPB = 4
BAR = TPB * BPB                     # 1920
QUARTER = 480
EIGHTH = 240
SIXTEENTH = 120
GRID = 240                          # 8th (audit grid)

KEY_NAME = "A major (ionian)"
TONIC_PC = 9                        # A
INTERVALS = [0, 2, 4, 5, 7, 9, 11]
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})  # {1,2,4,6,8,9,11}

raw_seed = 2026120923
RNG = random.Random(raw_seed)

# ---------------------------------------------------------------------------
# Form + harmoniser (method-driven order, deterministic from raw_seed)
# ---------------------------------------------------------------------------
FORM = pick_form(STYLE, RNG)                       # -> verse-chorus
_ns, _nb = form_to_sections(FORM)
SECTIONS = list(zip(_ns, _nb))
TOTAL_BARS = sum(_nb)                              # 40

_harm_rng = random.Random(raw_seed)
_HARM = select_harmonizer("129", _harm_rng)        # -> chordarp
_ORDER = compose_order_for(_HARM)                  # -> harmony-first
HVOICE = voice_harmonizer(_HARM)                   # ChordArpHarmonizer

hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000

# chordarp plan (I-V-vi-IV over A major), forced V->I cadence at the end
_full_plan = harmonizer_plan(_HARM, "A",
                             [n for n, _ in SECTIONS],
                             [b for _, b in SECTIONS],
                             style="rock", seed=raw_seed)
_PLAN_CHORDS = list(_full_plan.chords)
_i_chord = Chord(root_midi=48 + KEY_OFFSET["A"], quality="maj", degree="I")     # A3
_v_chord = Chord(root_midi=48 + KEY_OFFSET["A"] + 7, quality="maj", degree="V")  # E
_PLAN_CHORDS[-2] = _v_chord
_PLAN_CHORDS[-1] = _i_chord
_full_plan = HarmonyPlan(chords=tuple(_PLAN_CHORDS))
PLAN_CHORDS = _PLAN_CHORDS
assert len(PLAN_CHORDS) == TOTAL_BARS

# ---------------------------------------------------------------------------
# Voices + instruments (registry)
# ---------------------------------------------------------------------------
# 3 braid strands + chordarp-voiced Harmony + Bass + Drums
VOICES = ["Lead", "Gtr2", "Keys", "Harmony", "Bass", "Drums"]
VOICE_PROGRAMS = [DISTORTION_GUITAR.midi_program, OVERDRIVEN_GUITAR.midi_program,
                  ELECTRIC_PIANO_2.midi_program, STRING_ENSEMBLE.midi_program,
                  PICK_BASS.midi_program, DRUM_KIT.midi_program]
VOICE_CHANNELS = [0, 1, 2, 3, 4, 9]   # Drums MUST be channel 9 (GM percussion)
DRUM_CH = 9
# strand -> register position (0 top, 1 mid, 2 low); braid permutes these
STRAND_POS = [0, 1, 2]             # Lead=top, Gtr2=mid, Keys=low (initial)
N_STRANDS = 3
POS_RANGES = [(76, 88), (64, 76), (52, 64)]   # top / mid / low registers

# ---------------------------------------------------------------------------
# Braid group B_3 (method 129 core)
# ---------------------------------------------------------------------------
# generator sigma_i (i in {1,2}) crosses strand i-1 and strand i, swapping the
# registral positions they carry. sign (+1 over-crossing, -1 under) affects
# writhe only, not the resulting permutation.
SIGMA_1 = 1   # cross strands 0,1
SIGMA_2 = 2   # cross strands 1,2


def apply_cross(assign, gen):
    """Swap the positions carried by the two strands crossed by sigma_gen."""
    a, b = gen - 1, gen
    assign[a], assign[b] = assign[b], assign[a]
    return assign


def delta_half_twist(assign):
    """Delta_3 = sigma_1 sigma_2 sigma_1 -> reversal cascade (verified)."""
    for g in (SIGMA_1, SIGMA_2, SIGMA_1):
        apply_cross(assign, g)
    return assign


# verify Delta_3 reverses strand order (B_3 : Delta_3 = full reversal)
_probe = [0, 1, 2]
delta_half_twist(_probe)
assert _probe == [2, 1, 0], f"Delta_3 did not reverse: {_probe}"


def build_braid_word():
    """One syllable per bar. Intro = identity; verse/chorus = random walk
    (sigma_1/sigma_2, +/- sign, writhe accumulates); outro = Delta_3 reversal.

    Returns list of (gen, sign) tuples, one per bar, with writhe sequence.
    """
    word = []
    writhe = 0
    for b in range(TOTAL_BARS):
        if b < 4:                          # Intro: identity (no crossing)
            word.append((None, 0))
        elif b < 36:                       # Verse/Chorus: random walk
            gen = RNG.choice([SIGMA_1, SIGMA_2])
            sign = RNG.choice([+1, -1])
            word.append((gen, sign))
            writhe += sign
        else:                              # Outro bars 36..39: Delta_3 reversal
            # Delta_3 = sigma_1, sigma_2, sigma_1 over bars 36,37,38; bar 39 hold
            seq = [SIGMA_1, SIGMA_2, SIGMA_1, None]
            g = seq[b - 36]
            word.append((g, +1 if g is not None else 0))
            if g is not None:
                writhe += 1                # each over-crossing of Delta_3 = +1 writhe
    return word, writhe


BRAID_WORD, FINAL_WRITHE = build_braid_word()

# ---------------------------------------------------------------------------
# Bar / chord helpers
# ---------------------------------------------------------------------------
def section_start_bars(si):
    return sum(b for _, b in SECTIONS[:si])


def chord_tones_abs(bar):
    return sorted(PLAN_CHORDS[bar].chord_tones())


def chord_pcs(bar):
    return sorted({t % 12 for t in chord_tones_abs(bar)})


CHORD_PCS_BY_BAR = {b: chord_pcs(b) for b in range(TOTAL_BARS)}


def chord_tones(bar, lo, hi):
    out = set()
    for octv in range(-3, 11):
        for t in chord_tones_abs(bar):
            n = t + 12 * octv
            if lo <= n <= hi:
                out.add(n)
    if not out:
        root = PLAN_CHORDS[bar].root_midi
        while root < lo:
            root += 12
        while root > hi:
            root -= 12
        out.add(root)
    return sorted(out)


def to_register(pitch, lo, hi):
    p = int(pitch)
    while p < lo:
        p += 12
    while p > hi:
        p -= 12
    return p


def snap_grid(t, grid=GRID):
    return int(round(t / float(grid)) * grid)


def ladder_for_bar(bar):
    """3 chord tones spread into top/mid/low registers -> [top, mid, low]."""
    cts = chord_tones_abs(bar)          # [root, 3rd, 5th]
    top = to_register(cts[-1] + 12, *POS_RANGES[0])
    mid = to_register(cts[1], *POS_RANGES[1])
    low = to_register(cts[0], *POS_RANGES[2])
    return [top, mid, low]


def rel_events(abs_events, s_start, s_len):
    out = []
    for e in abs_events:
        s = e.start_tick - s_start
        en = e.end_tick - s_start
        if en <= 0 or s >= s_len:
            continue
        s = max(0, s)
        en = min(s_len, en)
        if en <= s:
            en = min(s_len, s + EIGHTH)
        out.append(MusicEvent(pitch=e.pitch, volume=e.volume,
                              start_tick=s, end_tick=en))
    out.sort(key=lambda e: e.start_tick)
    out.append(MusicEvent(pitch=0, volume=0,
                          start_tick=max(0, s_len - 10), end_tick=s_len))
    return out


# ---------------------------------------------------------------------------
# Braid realization: run the word, track strand positions + writhe
# ---------------------------------------------------------------------------
def run_braid():
    """Return per-bar list of (assign_perm, ladder, writhe_so_far)."""
    assign = list(STRAND_POS)
    writhe = 0
    rows = []
    for b in range(TOTAL_BARS):
        gen, sign = BRAID_WORD[b]
        if sign != 0:
            writhe += sign
        rows.append((list(assign), ladder_for_bar(b), writhe))
        if gen is not None:
            apply_cross(assign, gen)
    return rows


BRAID_ROWS = run_braid()


# ---------------------------------------------------------------------------
# Phase 1: raw single-voice braid walk (top strand, off-grid, float pitch)
# ---------------------------------------------------------------------------
def build_raw_events():
    events = []
    for b in range(TOTAL_BARS):
        assign, ladder, writhe = BRAID_ROWS[b]
        # top strand (strand 0) pitch = ladder[assign[0]]; float = +writhe bend
        pitch = float(ladder[assign[0]]) + 0.05 * writhe
        s_start = b * BAR
        for beat in range(4):
            onset = s_start + beat * QUARTER
            onset += RNG.randint(-30, 30)          # off-grid jitter
            vel = 70 + int(min(writhe, 20)) + RNG.randint(-6, 6)
            events.append({"pitch": pitch, "start": max(0, onset),
                           "vel": max(40, vel), "bar": b})
    events.sort(key=lambda e: (e["start"], e["pitch"]))
    return events


def build_phase1(raw_events):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=1, num_sections=len(SECTIONS))
    comp.add_voice("RawBraid", program=DISTORTION_GUITAR.midi_program, channel=0)
    for name, bars in SECTIONS:
        comp.add_section(name, bars=bars)
    for si, (name, bars) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = bars * BAR
        seg = []
        for e in raw_events:
            if s_start <= e["start"] < s_start + s_ticks:
                p = max(40, min(96, int(round(e["pitch"]))))
                seg.append(MusicEvent(pitch=p, volume=e["vel"],
                                      start_tick=int(round(e["start"])),
                                      end_tick=int(round(e["start"])) + EIGHTH))
        seg.sort(key=lambda e: e.start_tick)
        comp.set_unit(0, si, MusicUnit(events=rel_events(seg, s_start, s_ticks)))
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Phase 2 builders (each returns absolute-tick MusicEvent list)
# ---------------------------------------------------------------------------
# rock backbeat template within a bar (quarter-note downbeats, 8th hats)
def build_strand(events_by_bar, strand_idx):
    """One braid strand: quarter hits on the assigned chord tone."""
    out = []
    for b in range(TOTAL_BARS):
        assign, ladder, writhe = BRAID_ROWS[b]
        pos = assign[strand_idx]
        tone = ladder[pos]
        t0 = b * BAR
        for beat in range(4):
            st = t0 + beat * QUARTER
            vel = 88 + (8 if beat in (0, 2) else 0) + int(min(writhe, 16))
            out.append(MusicEvent(pitch=tone, volume=min(110, vel),
                                  start_tick=st, end_tick=st + QUARTER - 60))
    out.sort(key=lambda e: e.start_tick)
    return out


def build_harmony():
    """Harmony pad voiced by the chordarp harmoniser (snap + register)."""
    raw = HVOICE.voice(_full_plan, key="A", seed=raw_seed)
    out = []
    seen = set()
    for e in raw:
        if e.pitch <= 0:
            continue
        onset = snap_grid(e.start_tick)
        bar = min(TOTAL_BARS - 1, onset // BAR)
        ct = chord_tones(bar, 52, 72)
        if not ct:
            continue
        p = min(ct, key=lambda t: abs(t - e.pitch))
        key = (onset, p)
        if key in seen:
            continue
        seen.add(key)
        end = min((bar + 1) * BAR, onset + BAR)
        out.append(MusicEvent(pitch=p, volume=min(72, e.volume),
                              start_tick=onset, end_tick=end))
    return sorted(out, key=lambda e: (e.start_tick, e.pitch))


def build_bass():
    out = []
    for bar in range(TOTAL_BARS):
        c = PLAN_CHORDS[bar]
        cts = chord_tones(bar, 32, 44)
        root = to_register(c.root_midi - 12, 32, 44)
        fifth = min(cts, key=lambda t: abs(t - (root + 7)))
        t0 = bar * BAR
        # driving 8th-note rock bass (root on beats, fifth on off-8ths)
        for beat in range(4):
            st_r = t0 + beat * QUARTER
            out.append(MusicEvent(pitch=root, volume=96,
                                  start_tick=st_r, end_tick=st_r + EIGHTH))
            out.append(MusicEvent(pitch=fifth, volume=70,
                                  start_tick=st_r + EIGHTH,
                                  end_tick=st_r + QUARTER))
    out.sort(key=lambda e: e.start_tick)
    return out


def build_drums():
    KICK, SNARE, HAT, CRASH = (MidiPercussion.BASS_DRUM, MidiPercussion.ACOUSTIC_SNARE,
                               MidiPercussion.CLOSED_HI_HAT,
                               MidiPercussion.CRASH_CYMBAL)
    out = []
    for bar in range(TOTAL_BARS):
        t0 = bar * BAR
        if bar < 4:                       # intro: hats only
            for e8 in range(8):
                out.append(MusicEvent(pitch=HAT, volume=56,
                                      start_tick=t0 + e8 * EIGHTH,
                                      end_tick=t0 + e8 * EIGHTH + 40))
            continue
        # rock backbeat: kick 1&3, snare 2&4, 8th hats
        out.append(MusicEvent(pitch=KICK, volume=110, start_tick=t0,
                              end_tick=t0 + 40))
        out.append(MusicEvent(pitch=KICK, volume=108, start_tick=t0 + 2 * QUARTER,
                              end_tick=t0 + 2 * QUARTER + 40))
        out.append(MusicEvent(pitch=SNARE, volume=105, start_tick=t0 + QUARTER,
                              end_tick=t0 + QUARTER + 40))
        out.append(MusicEvent(pitch=SNARE, volume=102, start_tick=t0 + 3 * QUARTER,
                              end_tick=t0 + 3 * QUARTER + 40))
        for e8 in range(8):
            out.append(MusicEvent(pitch=HAT, volume=70,
                                  start_tick=t0 + e8 * EIGHTH,
                                  end_tick=t0 + e8 * EIGHTH + 40))
        if bar in (11, 19, 27, 35):       # open hat at section ends (fill)
            out.append(MusicEvent(pitch=CRASH, volume=80,
                                  start_tick=t0 + 7 * EIGHTH,
                                  end_tick=t0 + 7 * EIGHTH + 80))
    out.sort(key=lambda e: e.start_tick)
    return out


def build_phase2(vmap):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=len(VOICES), num_sections=len(SECTIONS))
    row_map = {}
    for name, prog, ch in zip(VOICES, VOICE_PROGRAMS, VOICE_CHANNELS):
        row_map[name] = comp.add_voice(name, program=prog, channel=ch)
    for name, bars in SECTIONS:
        comp.add_section(name, bars=bars)
    for si, (name, bars) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = bars * BAR
        for vname, all_ev in vmap.items():
            seg = [e for e in all_ev if s_start <= e.start_tick < s_start + s_ticks]
            comp.set_unit(row_map[vname], si,
                          MusicUnit(events=rel_events(seg, s_start, s_ticks)))
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase2 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Audits
# ---------------------------------------------------------------------------
def count_offgrid(events, grid=GRID):
    off = sum(1 for e in events if e.pitch > 0 and e.start_tick % grid != 0)
    return off, sum(1 for e in events if e.pitch > 0)


def tiered_audit(events):
    return audit_voice(events, KEY_PCS, chord_pcs_by_bar=CHORD_PCS_BY_BAR,
                       strong_grid=(0, 960), bar_ticks=BAR, grid=EIGHTH)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("Braid word syllables:", [(g, s) for g, s in BRAID_WORD])
    print("Final writhe:", FINAL_WRITHE)
    print("Chords/bar:", [(c.degree, c.root_midi, c.quality) for c in PLAN_CHORDS])

    raw_events = build_raw_events()
    print("Phase-1 raw braid events:", len(raw_events))
    phase1 = build_phase1(raw_events)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 334 (phase=1 raw, method 129 ABGC)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": FORM, "style": STYLE,
                    "method": "129 ABGC (Artin Braid Group)",
                    "braid": {"n_strands": N_STRANDS, "writhe": FINAL_WRITHE}},
        notes="Raw braid walk (B_3) top-strand pitch line, off-grid jitter + "
              "writhe-scaled float pitch, single voice.")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawBraid"], bpm=BPM)

    # ---- Phase 2 (6 voices: 3 braid strands + harmony + bass + drums) ----
    vmap = {
        "Lead": build_strand(None, 0),
        "Gtr2": build_strand(None, 1),
        "Keys": build_strand(None, 2),
        "Harmony": build_harmony(),
        "Bass": build_bass(),
        "Drums": build_drums(),
    }
    phase2 = build_phase2(vmap)

    pitched = (vmap["Lead"] + vmap["Gtr2"] + vmap["Keys"]
               + vmap["Harmony"] + vmap["Bass"])
    off, tot = count_offgrid(pitched)
    off16, tot16 = count_offgrid(pitched, grid=SIXTEENTH)
    print(f"Perfect-layer off-8th (pitched): {off}/{tot}")
    print(f"Perfect-layer off-16th (pitched): {off16}/{tot16}")
    assert off == 0, f"perfect layer has {off} off-8th onsets"

    tiered = {}
    for vname in ["Lead", "Gtr2", "Keys", "Harmony", "Bass"]:
        r = tiered_audit(vmap[vname])
        tiered[vname] = {
            "audible": r.audible, "strong_ok": r.strong_ok,
            "weak_in_scale": r.weak_in_scale,
            "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations,
            "collisions": r.collisions, "passes": r.passes,
        }
        assert r.passes, f"tiered audit failed for {vname}: {r.summary()}"
        print(f"  {vname}: {r.summary()}")

    write_grid_visualization(
        phase2.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization.txt"),
        voice_names=VOICES, bpm=BPM)

    # ---- dual-version export (perfect + humanized) ----
    hz_instruments = {
        "Lead": DISTORTION_GUITAR.humanize_dna,
        "Gtr2": OVERDRIVEN_GUITAR.humanize_dna,
        "Keys": ELECTRIC_PIANO_2.humanize_dna,
        "Harmony": STRING_ENSEMBLE.humanize_dna,
        "Bass": PICK_BASS.humanize_dna,
        "Drums": DRUM_KIT.humanize_dna,
    }
    perfect_path = os.path.join(MIDI_DIR, PROJECT + "-perfect.mid")
    humanized_path = os.path.join(MIDI_DIR, PROJECT + "-humanized.mid")
    hz = export_dual(phase2, perfect_path, humanized_path,
                     style=STYLE, seed=hz_seed, bpm=BPM,
                     instruments=hz_instruments)

    def _hz_stats():
        return {v: {"seed": d.get("seed"), "n_notes": d.get("n_notes"),
                    "mean_abs_shift_ticks": d.get("mean_abs_shift_ticks"),
                    "max_abs_shift_ticks": d.get("max_abs_shift_ticks"),
                    "mean_abs_vel_delta": d.get("mean_abs_vel_delta")}
                for v, d in hz.items()}
    _hs = _hz_stats()

    for label, path in [("perfect", perfect_path), ("humanized", humanized_path)]:
        write_provenance(
            path, AI_ASSISTED,
            f"musicom composition 334 (phase=2 rules, {label}, method 129 ABGC)",
            parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                        "phase": 2, "humanize": (label == "humanized"),
                        "humanize_seed": hz_seed, "key": KEY_NAME,
                        "form": FORM, "style": STYLE,
                        "harmoniser": _HARM, "compose_order": _ORDER,
                        "method": "129 ABGC", "writhe": FINAL_WRITHE},
            notes="Phase-2 8th-grid-snapped braid texture (3 strands "
                  "Stimmtausch) + chordarp harmony + rock bass/drums.")

    with open(os.path.join(ANALYSIS_DIR, "summary.json"), "w") as f:
        json.dump({
            "braid": {"n_strands": N_STRANDS, "word": BRAID_WORD,
                      "writhe": FINAL_WRITHE},
            "phase1_events": len(raw_events),
            "off_8th_perfect": off, "off_16th_perfect": off16,
            "tiered_audit": tiered,
            "chords": [f"{c.degree}:{c.root_midi}:{c.quality}"
                       for c in PLAN_CHORDS],
            "humanize": {"seed": hz_seed, "stats": _hs},
        }, f, indent=2)

    print(f"Humanize seed: {hz_seed}")
    print("Hz stats:", json.dumps(_hs, indent=2))
    print("DONE. MIDI files written.")


if __name__ == "__main__":
    main()

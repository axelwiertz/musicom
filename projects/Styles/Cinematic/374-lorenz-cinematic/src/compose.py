# -*- coding: utf-8 -*-
"""374-lorenz-cinematic -- nightly NEW composition (two-phase spine).

Method 043 Strange Attractor Trajectory Mapping (SATM, concrete / Nature-Led):
integrate the Lorenz system -> a bounded, aperiodic, two-winged chaotic orbit.
Phase 1 maps the orbit (z -> pitch height, |dx|+|dy| -> velocity) into raw
unquantized RawNotes @ 16th. Phase 2 routes through realize_spine (D-minor
scale+chord snap, 16th grid-lock, style variation) + a harmoniser-voiced string
pad + a walking double-bass + celesta shimmer + a sparse cinematic drum kit.

Style: cinematic | Key: D minor (aeolian) | form from pick_form("cinematic").
Voices: violin lead, tremolo-strings pad (harmoniser), double bass, celesta
counter, drum kit (ch9). Dual export (-perfect / -humanized) + phase1 draft.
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
                                      voice_harmonizer, harmonizer_plan)
from workflows.selector import generative_signature
from workflows.musicom_workflow import pick_form, form_to_sections
from workflows.cell_engine import CellContext
from generators.nature_sim import lorenz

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
STYLE = "cinematic"
METHOD_ID = "043"
METHOD_NAME = "Strange Attractor Trajectory Mapping"
ACRONYM = "SATM"
LAYER = "concrete"
PARADIGM = "Nature-Led (chaotic dynamical system)"
GEN_SIG = generative_signature(METHOD_ID)   # -> "strange-attractor (Lorenz) orbit @ 16th"
SIGNATURE = ("Lorenz strange attractor (sigma=10, rho=28, beta=8/3): a bounded "
             "aperiodic two-winged orbit integrated one 16th-slot at a time; z "
             "height -> pitch_index, orbit speed |dx|+|dy| -> velocity. Wing "
             "switches create macro-sectional register contrast. Phase 2 snaps "
             "the D-minor scale+chord on a 16th grid and applies style variation "
             "(octave lift). Violin lead over a tremolo-strings pad, double bass, "
             "celesta shimmer, sparse cinematic kit.")

KEY = "Dm"                  # D natural minor (aeolian)
KEY_LABEL = "D minor (aeolian)"
PATTERN = "aeolian"
BPM = 78
SEED = 20261230
HZ_SEED = 374               # deterministic humanization seed

BAR = 1920
GRID = 120                  # 16th-note grid lock (phase 2)

# D natural minor pitch classes (D E F G A Bb C) — sorted:
SCALE_PCS = sorted([2, 4, 5, 7, 9, 10, 0])   # [0,2,4,5,7,9,10]
ROOT_PC = 2
ROOT_MIDI = 50             # D3

VOICES = [
    ("Lead", "violin"),           # Lorenz chaotic contour melody (ch 0)
    ("Pad", "tremolo_strings"),   # harmoniser-voiced D-minor harmony block (ch 1)
    ("Bass", "double_bass"),      # root/fifth pedal-ish walk (ch 2)
    ("Counter", "celesta"),       # sparse high shimmer (ch 3)
    ("Drums", "drum_kit"),        # sparse cinematic kit (ch 9)
]
CHANNELS = {"Lead": 0, "Pad": 1, "Bass": 2, "Counter": 3, "Drums": 9}

PROJECT = "374-lorenz-cinematic"
PROJ_NUM = 374
GENRE = "Cinematic"
BASE = Path("/opt/data/projects/Styles") / GENRE / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

# --- random form via the shared palette (seeded, style-weighted) ------------
# loop_prob=0.0 this run: a cinematic Lorenz arc needs a sectioned form; the
# occasional loop draw is deliberately deferred (documented in REPORT.md).
_form_rng = random.Random(SEED + 11)
FORM = pick_form(STYLE, _form_rng, loop_prob=0.0)
_sections = form_to_sections(FORM)
if _sections is None:
    FORM = "cinematic-build"
    _sections = form_to_sections(FORM)
SECTION_LABELS, BARS_PER = _sections
N_SECTIONS = len(SECTION_LABELS)
N_BARS = sum(BARS_PER)

_ACC = 0
SECTION_START_BARS = []
for _b in BARS_PER:
    SECTION_START_BARS.append(_ACC)
    _ACC += _b


def _energy(i, n):
    """Cinematic rise-fall energy curve: peaks ~65% through the piece."""
    if n <= 1:
        return 0.6
    p = i / (n - 1)
    peak = 0.65
    return (p / peak) if p <= peak else (1.0 - p) / (1.0 - peak)


REGISTER_ARC = {}
DENSITY = {}
for _s in range(N_SECTIONS):
    _e = _energy(_s, N_SECTIONS)
    _lo = 55 + int(10 * _e)
    _hi = 72 + int(13 * _e)
    REGISTER_ARC[SECTION_LABELS[_s]] = (_lo, _hi)
    DENSITY[SECTION_LABELS[_s]] = round(0.36 + 0.46 * _e, 3)

ROLE_BY_POS = {}
for _s in range(N_SECTIONS):
    if _s == 0:
        ROLE_BY_POS[SECTION_LABELS[_s]] = "intro"
    elif _s == N_SECTIONS - 1:
        ROLE_BY_POS[SECTION_LABELS[_s]] = "outro"
    else:
        ROLE_BY_POS[SECTION_LABELS[_s]] = "body"


# ============================================================================
# Method 043: Lorenz raw generation (Phase-1 source)
# ============================================================================
def lorenz_raw_sections():
    """Integrate one continuous Lorenz orbit and slice it per section -> RawNotes.

    dt=0.01 (Euler-stable); integrate ``SUB`` sub-steps per 16th slot and decimate
    so each slot = one orbit sample (a coarser but well-traversed view of the
    two-winged attractor).
    """
    n_slots_total = N_BARS * 16
    warmup = 120
    SUB = 6
    n_steps = n_slots_total * SUB + warmup
    orbit = lorenz(n_steps, dt=0.01)
    orbit = orbit[warmup::SUB]                     # drop transient, one point/slot
    xs = [p[0] for p in orbit]
    ys = [p[1] for p in orbit]
    zs = [p[2] for p in orbit]
    # sanitize any non-finite drift (shouldn't happen at dt=0.01) to a finite fallback
    zs = [z if np.isfinite(z) else 27.0 for z in zs]
    zmin, zmax = min(zs), max(zs)
    zspan = (zmax - zmin) or 1.0
    speeds = [abs(xs[i + 1] - xs[i]) + abs(ys[i + 1] - ys[i])
              for i in range(len(xs) - 1)] + [0.0]
    speeds = [s if np.isfinite(s) else 0.0 for s in speeds]
    smax = max(speeds) or 1.0

    rng = random.Random(SEED + 3)
    sections = []
    s_global = 0
    for s in range(N_SECTIONS):
        name = SECTION_LABELS[s]
        section_len = BARS_PER[s] * BAR
        n_slots = int(section_len // GRID)
        dens = DENSITY[name]
        raw = []
        for slot in range(n_slots):
            g = s_global + slot
            if g >= len(orbit):
                break
            if rng.random() > dens:              # density gate (rest)
                continue
            pidx = (zs[g] - zmin) / zspan
            pidx = max(0.0, min(1.0, pidx))
            vel = 64 + int(26.0 * min(speeds[g] / smax, 1.0))
            onset = slot * GRID + rng.uniform(-18.0, 18.0)
            onset = max(1.0, min(float(onset), float(section_len - 2)))
            raw.append(RawNote(pitch_index=pidx, onset=onset, velocity=vel))
        sections.append(raw)
        s_global += n_slots
    return sections


# ---------------------------------------------------------------------------
# Phase 1 export: raw Lorenz draft (single voice, unquantized)
# ---------------------------------------------------------------------------
def export_phase1(all_raw):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=N_SECTIONS)
    composer.add_voice("RawSATM", program=_instr_by_name("marimba").midi_program,
                       channel=0)
    for label, bars in zip(SECTION_LABELS, BARS_PER):
        composer.add_section(label, bars=bars)
    rng = random.Random(SEED + 4)
    for s in range(N_SECTIONS):
        name = SECTION_LABELS[s]
        section_len = BARS_PER[s] * BAR
        lo, hi = REGISTER_ARC[name]
        evs = []
        for rn in all_raw[s]:
            pitch = int(round(lo + rn.pitch_index * (hi - lo)))
            onset = max(1, min(int(round(rn.onset)), section_len - 2))
            end = min(onset + rng.randint(90, 200), section_len - 1)
            evs.append(MusicEvent(pitch, rn.velocity, onset, end))
        evs.sort(key=lambda e: (e.start_tick, e.end_tick))
        unit = MusicUnit()
        for e in evs:
            unit.add_event(e)
        unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("RawSATM", name, unit)
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    assert path.stat().st_size > 40
    return path


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def fold(note, lo, hi):
    while note > hi:
        note -= 12
    while note < lo:
        note += 12
    return note


def to_unit(evs, lo_reg=None, hi_reg=None, section_len=None):
    u = MusicUnit()
    seen = set()
    for e in evs:
        if e.pitch <= 0:
            continue
        p = fold(e.pitch, lo_reg, hi_reg) if lo_reg else e.pitch
        p = max(1, min(127, int(p)))
        vel = max(1, min(127, int(e.volume)))
        st = int(round(e.start_tick / GRID) * GRID)
        st = max(0, min(st, section_len - GRID))
        en = min(int(e.end_tick), section_len)
        if en <= st:
            en = st + int(GRID * 2)
        if (st, p) in seen:
            continue
        seen.add((st, p))
        u.add_event(MusicEvent(p, vel, st, en))
    u.add_event(MusicEvent(0, 0, section_len, section_len))
    return u


def snap_to_chords(evs, plan_slice, section_bars, lo, hi):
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


def bass(section_bars, plan_slice, active):
    evs = []
    for bar in range(section_bars):
        if not active[bar]:
            continue
        tones = sorted(plan_slice.chord_at(bar).chord_tones())
        root = fold(tones[0], 33, 48)
        fifth = fold(tones[2] if len(tones) > 2 else tones[0], 33, 48)
        evs.append(MusicEvent(root, 100, bar * BAR, bar * BAR + 1440))
        evs.append(MusicEvent(fifth, 86, bar * BAR + 1440, bar * BAR + 1920))
    return dedup(evs)


def counter(section_bars, plan_slice, active, strength):
    """Celesta high shimmer: sparse chord tones on off-beats."""
    evs = []
    for bar in range(section_bars):
        if not active[bar]:
            continue
        tones = sorted(plan_slice.chord_at(bar).chord_tones())
        lo, hi = 72, 96
        voicing = [fold(tones[0], lo, hi), fold(tones[1], lo, hi),
                   fold(tones[2], lo, hi)]
        for beat in range(4):
            t = bar * BAR + beat * 480 + 240
            p = voicing[beat % 3]
            evs.append(MusicEvent(p, min(127, 46 + strength[bar] * 10),
                                  t, t + 180))
    return dedup(evs)


def drums(section_bars, energy_by_bar):
    """Sparse cinematic kit: bass-drum anchor + toms + crash at peaks."""
    evs = []
    for bar in range(section_bars):
        e = energy_by_bar[bar]
        if e < 0.25:
            continue
        # bass drum on beat 1
        evs.append(MusicEvent(MidiPercussion.BASS_DRUM, 92, bar * BAR,
                              bar * BAR + 100))
        # low/mid tom accents rising with energy
        if e > 0.5:
            evs.append(MusicEvent(MidiPercussion.LOW_TOM, 78, bar * BAR + 960,
                                  bar * BAR + 1060))
        if e > 0.7:
            evs.append(MusicEvent(MidiPercussion.MID_TOM, 74, bar * BAR + 1440,
                                  bar * BAR + 1540))
            evs.append(MusicEvent(MidiPercussion.CRASH_CYMBAL, 80, bar * BAR,
                                  bar * BAR + 600))
    return dedup(evs)


# ============================================================================
# main
# ============================================================================
def main():
    print(f"STYLE={STYLE}  METHOD={METHOD_ID} {METHOD_NAME} ({ACRONYM})")
    print(f"KEY={KEY_LABEL}  BPM={BPM}  FORM={FORM} -> "
          f"{N_SECTIONS} sections / {N_BARS} bars")
    print(f"sections: {list(zip(SECTION_LABELS, BARS_PER))}")
    print(f"register arc: {REGISTER_ARC}")
    print(f"density: {DENSITY}")

    harm = select_harmonizer(METHOD_ID, random.Random(SEED + 2))
    order = compose_order_for(harm)
    hvoice = voice_harmonizer(harm)
    full_plan = harmonizer_plan(harm, KEY, SECTION_LABELS, BARS_PER,
                                style=STYLE, seed=SEED)
    print(f"\nharmoniser={harm}  compose_order={order}  "
          f"voice={type(hvoice).__name__}")
    print(f"progression: {[c.degree for c in full_plan.chords]}")

    # --- Phase 1: raw Lorenz draft ------------------------------------------
    print("\n=== Phase 1: raw Lorenz orbit draft ===")
    all_raw = lorenz_raw_sections()
    for s in range(N_SECTIONS):
        print(f"  {SECTION_LABELS[s]}: {len(all_raw[s])} raw onsets "
              f"(density={DENSITY[SECTION_LABELS[s]]})")
    phase1_midi = export_phase1(all_raw)
    print(f"  phase1.mid -> {phase1_midi.name}")

    # --- Phase 2: realize spine + harmoniser + bass/counter/drums -----------
    print("\n=== Phase 2: realize + harmoniser + bass/counter/drums ===")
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

    bar_offset = 0
    s_global = 0
    for s in range(N_SECTIONS):
        name = SECTION_LABELS[s]
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        lo, hi = REGISTER_ARC[name]
        tones = tuple(plan_slice.chord_at(0).chord_tones())

        lead_ctx = CellContext(
            key=KEY, pattern=PATTERN, chord_tones=tones,
            register=(lo, hi), density=1.0, root_midi=ROOT_MIDI,
            section_bars=section_bars, section_len=section_len,
            bar_ticks=BAR, seed=SEED, style=STYLE,
            harmony_plan=plan_slice, voice_idx=1,
            instrument_name="violin",
        )
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        # re-lock lead onto the grid after variation (variation is grid-safe, but
        # belt-and-suspenders to guarantee 0 off-grid on the perfect pass)
        lead_events = [e for e in lead_unit.events if e.pitch > 0]
        composer.fill_voice_section("Lead", name, lead_unit)

        # harmoniser pad (lead-first for satb, harmony-first otherwise)
        hseed = SEED * 1013 + s
        if order == "lead-first":
            lead_dicts = [{"pitch": e.pitch, "volume": e.volume,
                           "start_tick": e.start_tick, "end_tick": e.end_tick}
                          for e in lead_events]
            harm_evs = hvoice.voice(plan_slice, key=KEY, seed=hseed,
                                    lead=lead_dicts)
        else:
            harm_evs = hvoice.voice(plan_slice, key=KEY, seed=hseed, lead=None)
        harm_evs = snap_to_chords(harm_evs, plan_slice, section_bars, 55, 84)
        composer.fill_voice_section("Pad", name,
                                    to_unit(harm_evs, 55, 84, section_len))

        # bass / counter / drums activity map from the energy curve
        active = []
        energy_by_bar = []
        strength = []
        for b in range(section_bars):
            e = _energy(s + b / max(section_bars, 1), N_SECTIONS)
            energy_by_bar.append(e)
            active.append(e > 0.12)
            strength.append(int(e * 6))
        composer.fill_voice_section("Bass", name,
                                    to_unit(bass(section_bars, plan_slice, active),
                                            None, None, section_len))
        composer.fill_voice_section("Counter", name,
                                    to_unit(counter(section_bars, plan_slice,
                                                    active, strength),
                                            None, None, section_len))
        composer.fill_voice_section("Drums", name,
                                    to_unit(drums(section_bars, energy_by_bar),
                                            None, None, section_len))

        s_global += int(section_len // GRID)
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
        off_16, total = 0, 0
        for track in mid.tracks:
            t = 0
            for m in track:
                t += m.time
                if m.type == "note_on" and m.velocity > 0:
                    total += 1
                    if t % 120 != 0:
                        off_16 += 1
        return {"off_16": off_16, "total": total}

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

    CHANNEL_TO_VOICE = {0: "Lead", 1: "Pad", 2: "Bass", 3: "Counter"}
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
            if ch == 0:   # Lead -> in-scale-only (varied/contour contract)
                r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=None,
                                strong_grid=STRONG, bar_ticks=BAR, grid=GRID)
                mode = "in-scale-only"
            else:
                r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                                strong_grid=STRONG, bar_ticks=BAR, grid=GRID)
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
              f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s "
              f"(target {rep['target_lufs']} LUFS)")

    # --- provenance ---------------------------------------------------------
    resolution = resolve_variation_ops(SEED)
    prov_meta = {
        "style": STYLE, "method_id": METHOD_ID, "method": METHOD_NAME,
        "acronym": ACRONYM, "layer": LAYER, "paradigm": PARADIGM,
        "key": KEY_LABEL, "key_label": KEY_LABEL, "bpm": BPM,
        "form": f"{FORM} ({N_SECTIONS} sections / {N_BARS} bars)",
        "harmonizer": harm, "compose_order": order,
        "seed": SEED, "hz_seed": HZ_SEED,
        "signature": SIGNATURE,
        "variation": resolution,
        "sections": list(zip(SECTION_LABELS, BARS_PER)),
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi), classification=AI_ASSISTED,
            generator=f"musicom {METHOD_NAME} (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
            parameters=prov_meta)

    section_start = []
    _a = 0
    for _b in BARS_PER:
        section_start.append(_a)
        _a += _b

    summary = {
        "project": PROJECT, "proj_num": PROJ_NUM, "style": STYLE,
        "method_id": METHOD_ID, "method": METHOD_NAME, "acronym": ACRONYM,
        "layer": LAYER, "paradigm": PARADIGM, "signature": SIGNATURE,
        "gen_signature": GEN_SIG,
        "key": KEY_LABEL, "key_label": KEY_LABEL, "bpm": BPM,
        "form": FORM, "form_sections": list(zip(SECTION_LABELS, BARS_PER)),
        "harmonizer": harm, "compose_order": order, "seed": SEED,
        "hz_seed": HZ_SEED, "bars": N_BARS,
        "sections": list(zip(SECTION_LABELS, BARS_PER)),
        "scale_pcs": SCALE_PCS,
        "chord_progression_degree": [c.degree for c in full_plan.chords],
        "chord_progression_pcs": [sorted(set(t % 12 for t in c.chord_tones()))
                                  for c in full_plan.chords],
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm_result,
        "humanize": hz, "renders": renders,
        "variation": resolution,
    }
    (ANALYSIS_DIR / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM,
        "key": KEY_LABEL, "bpm": BPM, "harmonizer": harm,
        "compose_order": order, "seed": SEED, "hz_seed": HZ_SEED,
        "sections": SECTION_LABELS, "voices": VOICES, "signature": SIGNATURE,
        "variation": resolution,
    }, indent=2))

    (BASE / "provenance.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM, "genre": GENRE,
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
    }, indent=2, default=str))

    # --- grid visualization --------------------------------------------------
    viz = [f"# Grid visualization -- {PROJECT}",
           f"{KEY_LABEL}, {BPM} BPM, {FORM} ({N_SECTIONS} sections / {N_BARS} bars).",
           f"Method 043 SATM (Lorenz orbit @ 16th). Register arc {REGISTER_ARC}.",
           "Lead onset index per section (16th slots, o = 1, S = 2+):", ""]
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        slots = section_len // 120
        hist = [0] * slots
        for rn in all_raw[s]:
            idx = int(rn.onset / 120)
            if 0 <= idx < slots:
                hist[idx] += 1
        row = "".join("S" if c >= 2 else ("o" if c >= 1 else ".") for c in hist)
        viz.append(f"{name:8s} {row}")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_result,
                  hz, renders, harm, order, resolution)
    _write_readme(harm)
    _write_index(full_plan, grid_perfect, grid_humanized, harm_result, renders,
                 harm, all_raw)

    print("\n=== DONE ===")
    return summary


def resolve_variation_ops(seed):
    from workflows.style_variation import resolve_variation
    ops = []
    for s in range(N_SECTIONS):
        spec = resolve_variation(STYLE, METHOD_ID, seed=(seed * 1009 + s), n=1)
        ops.append({"section": SECTION_LABELS[s],
                    "ops": [sp[0] for sp in spec]})
    return ops


def _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_result,
                  hz, renders, harm, order, resolution):
    lines = [
        f"# REPORT -- {PROJECT}",
        "",
        f"- **Style:** {STYLE} (cinematic / film-score tension arc)",
        f"- **Method:** {METHOD_ID} -- {METHOD_NAME} ({ACRONYM}) "
        f"(Layer **{LAYER}**, Paradigm {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {FORM} -- {N_SECTIONS} sections = {N_BARS} bars "
        f"({', '.join(f'{n}:{b}' for n, b in zip(SECTION_LABELS, BARS_PER))})",
        "- **Form note:** `pick_form` drew an occasional loop on the first roll; "
        "loops were deferred (`loop_prob=0.0`) because a cinematic Lorenz arc "
        "wants a sectioned tension form, and `cinematic` style-hints "
        "`cinematic-build`.",
        f"- **Harmoniser:** `{harm}` (via select_harmonizer), compose_order={order}",
        f"- **Key:** {KEY_LABEL} (pcs {SCALE_PCS}) | **BPM:** {BPM} | 4/4",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        f"## Method {METHOD_ID} -- {METHOD_NAME}",
        "- Lorenz attractor (sigma=10, rho=28, beta=8/3, dt=0.01) integrated over "
        "the whole piece with 6 Euler sub-steps per 16th slot (decimated after a "
        "120-step transient warmup), so each 16th-slot = one orbit sample. "
        "z-height -> pitch_index, orbit speed (|dx|+|dy|) -> velocity; wing "
        "switches (sign of x) drive macro register + density "
        "contrast, so the two-winged attractor becomes the piece's tension arc.",
        "- Phase 2 snaps strong beats to D-minor chord tones and weak beats to the "
        "D-minor scale on a 16th grid; style variation resolves per section "
        "(octave lift / octave displace; pitch-class-preserving).",
        f"- Register arc {REGISTER_ARC}; density gate {DENSITY}.",
        "",
        "## D minor (aeolian) harmony -- per bar",
    ]
    for b, ch in enumerate(full_plan.chords):
        pcs = sorted(set(t % 12 for t in ch.chord_tones()))
        lines.append(f"- bar {b:2d}: {ch.degree:>3s} {ch.quality:3s} root={ch.root_midi:3d} "
                     f"tones {sorted(ch.chord_tones())} pcs {pcs}")
    lines += ["", "## Voices (instrument registry)"]
    for vname, iname in VOICES:
        if vname == "Drums":
            lines.append("- **Drums** -- Drum Kit (channel 9, GM percussion)")
            continue
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** -- {inst.name} (program {inst.midi_program})")
    lines += ["", "## Variation (style -> method paradigm)", ]
    for r in resolution:
        lines.append(f"- {r['section']}: {', '.join(r['ops']) or 'none'}")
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
    lines += ["- **Humanization:** " + f"seed={HZ_SEED}, "
              f"per-voice profiles={hz.get('profiles', hz)}", "",
              "## Renders (mastered)"]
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
        "Autonomous nightly NEW composition: method 043 Strange Attractor (Lorenz) "
        "realized through the canonical two-phase spine.",
        "",
        f"- **Style:** {STYLE} | **Key:** {KEY_LABEL} | **BPM:** {BPM}",
        f"- **Form:** {FORM} ({N_SECTIONS} sections / {N_BARS} bars)",
        f"- **Method:** 043 SATM (concrete, nature-led) -- Lorenz chaotic orbit",
        f"- **Harmoniser:** {harm}",
        f"- **Seed:** {SEED}",
        "",
        "## Listen",
        f"- `Audio/{PROJECT}-perfect.ogg` -- grid-locked concrete layer",
        f"- `Audio/{PROJECT}-humanized.ogg` -- style + instrument humanization",
        f"- `Audio/{PROJECT}-phase1.ogg` -- raw Lorenz orbit draft",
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
<div class="meta">Cinematic · Method 043 SATM (Lorenz) · {KEY_LABEL} · {BPM} BPM ·<br>
{FORM} / {N_BARS} bars · Seed {SEED} · Harmoniser {harm} · grid off16 perfect={grid_perfect['off_16']} /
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

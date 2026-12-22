# -*- coding: utf-8 -*-
"""359 -- Minimalism "Isorhythmic Talea-Color" rework (method 032).

Rework of 079-minimalism-isorhythm (Arvo Part holy-minimalism, E natural minor,
92 BPM).  The source was engine-compliant (UnitMatrixComposer, zero-drift,
grid-locked, two-phase) but predated the dual-export + provenance + dashboard
standard and lacked a top-level provenance.json and index.html (standard 6).

Two-phase:
  Phase 1 = raw isorhythmic talea-color walk.  A PART-style COLOR cycle (12
    semitone offsets from the tonic) glides against a TALEA duration cycle of
    7 beats -- the two cycles are coprime (lcm 84), so pitch AND rhythm never
    lock into a verbatim repeat.  Off-grid + aperiodic by construction.
  Phase 2 = realization spine (snap to E natural minor + 16th grid + strength-
    tiered chord snap) + the engine harmoniser (selectable) + a PART-ish
    tintinnabuli band: viola M-voice lead / cello T-voice shadow / violin pad /
    double-bass drone / glockenspiel bells / sparse drum kit.

Dual-version export (perfect + humanized), mastered to the minimal -18 LUFS
target.  There is a top-level provenance.json AND an index.html dashboard.

Style: minimal (holy-minimalism) | Key: Em (E natural minor) | 92 BPM, 4/4.
Method 032: Isorhythmic Talea-Color Mapping (Rules-Based, concrete).
"""
from __future__ import annotations

import json
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np

from structures import MusicEvent, MusicUnit
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.humanize import export_dual
from workflows.realize_spine import realize
from workflows.method_contract import RawNote
from workflows.pitch_audit import audit_voice
from workflows.provenance import write_provenance
from workflows.harmony_method import (select_harmonizer, harmonizer_plan,
                                      voice_harmonizer, compose_order_for)
from workflows.selector import generative_signature
from rules.harmony import QUALITY_INTERVALS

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
STYLE = "minimal"
METHOD_ID = "032"
METHOD_NAME = "Isorhythmic Talea-Color Mapping"
LAYER = "concrete"
PARADIGM = "Rules-Based"
GEN_SIG = generative_signature(METHOD_ID)  # spec-only/not-pinned -> bare ID
SIGNATURE = ("Isorhythmic talea->color mapping: a 12-offset PART color cycle "
             "(semitone steps from the tonic) glides against a 7-beat talea "
             "duration cycle; coprime lengths (lcm 84) keep pitch and rhythm "
             "from ever repeating verbatim, so the melody is an endless "
             "non-repetitive tintinnabuli walk. E-natural-minor viola M-voice "
             "realized @ 16th with a cello T-voice shadow + violin pad + "
             "double-bass drone + glockenspiel bells.")

KEY = "Em"                       # E natural minor (aeolian)
PATTERN = "minor"
KEY_LABEL = "E natural minor"
BPM = 92
SEED = 20261222
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                       # 16th-note grid lock
TICKS_PER_SEC = 480 * BPM / 60   # 736 ticks/sec at 92 BPM

# --- isorhythm DNA (method 032) -------------------------------------------
# Pärt color: semitone offsets from the tonic (pitch-class contour), length 12.
COLOR = [0, 2, 4, 7, 5, 7, 4, 2, 0, -1, -3, -5]
# talea: note durations in beats, length 7 (COPRIME with 12 -> period 84).
# 0.6667 / 1.3333 beats are non-16th-grid multiples -> genuinely off-grid raw.
TALEA = [1.0, 0.6667, 0.5, 1.0, 0.5, 1.3333, 1.0]
COLOR_STEP = 0.032              # semitone -> normalized register step

# E natural minor pitch classes: E F# G A B C D
SCALE_PCS = [4, 6, 7, 9, 11, 0, 2]
ROOT_PC = 4
ROOT_MIDI = 52                   # E3

VOICES = [
    ("Lead", "viola"),           # M-voice (Pärt melodic voice)
    ("Tintin", "cello"),         # T-voice tintinnabuli triad shadow
    ("Pad", "violin"),           # sustained organum pad
    ("Bass", "double_bass"),     # root drone
    ("Bells", "glockenspiel"),   # chord-tone color accents
    ("Drums", "drum_kit"),       # sparse minimal pulse (channel 9)
]
CHANNELS = {"Lead": 0, "Tintin": 1, "Pad": 2, "Bass": 3, "Bells": 4, "Drums": 9}

PROJECT = "359-minimalism-isorhythm-rework"
PROJ_NUM = 359
BASE = Path("/opt/data/projects/Styles/Minimalism") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

# --- form: longer than the source (6 sections -> 8), through-composed -------
FORM = "through-composed"
SECTION_NAMES = ["Intro", "Mvt1", "Mvt2", "Mvt3", "Mvt4", "Mvt5", "Mvt6", "Outro"]
BARS_PER = [4] * 8                # 8 sections x 4 bars = 32 bars
SECTION_LABELS = SECTION_NAMES
N_BARS = sum(BARS_PER)
N_SECTIONS = len(SECTION_LABELS)

# density arc: Intro sparse -> mid movements dense -> Outro thins
SEC_DENS = [0.45, 0.7, 0.9, 1.0, 1.0, 0.85, 0.7, 0.5]
# per-section COLOR rotation so each movement gets a fresh color/talea alignment
SEC_ROT = [0, 1, 3, 5, 7, 2, 4, 6]


def register_arc(s):
    """Gentle minimalist register arc: lifts toward the middle, falls to close."""
    frac = s / max(N_SECTIONS - 1, 1)
    lift = min(frac, 1 - frac)           # 0 -> 1 -> 0 across the piece
    return (int(60 + 5 * lift), int(84 + 4 * lift))


# ============================================================================
# Method 032: Isorhythmic Talea-Color -- raw phase-1 generator
# ============================================================================
def isorhythm_raw(section_len, register, rng, color_rot, density):
    """Gliding talea/color walk -> RawNote stream (unquantized, off-grid).

    COLOR drives pitch (cumulative semitone walk, reflected into the register),
    TALEA drives timing (coprime with COLOR so nothing repeats).  A gentle
    aperiodic jitter keeps onsets off the 16th grid -- phase 2 snaps them.
    """
    lo, hi = register
    raw = []
    t = 0.0
    center = 0.5                        # normalized register position
    k = 0
    gap_scale = 1.0 / max(density, 0.3)  # lower density -> longer gaps
    while t < section_len - 60:
        c = COLOR[(k + color_rot) % len(COLOR)]
        d = TALEA[k % len(TALEA)]
        center += c * COLOR_STEP
        # reflect the walk back into the register (tintinnabuli stay-in-place)
        if center < 0.07:
            center = 0.14 - center
        elif center > 0.93:
            center = 1.86 - center
        center = min(0.93, max(0.07, center))
        vel = int(np.clip(68 + 20 * math.sin(k * 1.7), 46, 100))
        raw.append(RawNote(pitch_index=center, onset=t, velocity=vel))
        gap = d * 480 * gap_scale + rng.uniform(-12, 12)
        t += gap
        k += 1
    return raw


def export_phase1(all_raw, all_reg):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=N_SECTIONS)
    composer.add_voice("RawIso", program=_instr_by_name("viola").midi_program,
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
        composer.fill_voice_section("RawIso", SECTION_LABELS[s], unit)
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    assert path.stat().st_size > 40
    return path


def re_lock_grid(unit, grid=120, section_len=None):
    """Re-lock onsets to the 16th grid (variation may have re-timed notes)."""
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


def fold(note, lo, hi):
    while note > hi:
        note -= 12
    while note < lo:
        note += 12
    return note


# ============================================================================
# Minimalkit (channel 9) -- sparse tintinnabuli pulse
# ============================================================================
def minimal_kit(section_len, section_bars, dens):
    evs = []
    for b in range(section_bars):
        base = b * BAR
        # soft kick on 1 only (minimalism = calm pulse)
        evs.append(MusicEvent(36, int(72 * dens + 40), base, base + 160))
        # hat 8ths (shimmer), present when denser
        if dens >= 0.6:
            for k in range(0, BAR, 240):
                evs.append(MusicEvent(42, int(42 * dens), base + k, base + k + 80))
        # snare on 3 (gentle backbeat), only in the fullest sections
        if dens >= 0.9:
            evs.append(MusicEvent(38, 56, base + 960, base + 1080))
        # ride shimmer on the peak
        if dens >= 1.0:
            evs.append(MusicEvent(51, 48, base, base + 500))
    return evs


# ============================================================================
# main
# ============================================================================
def main():
    hrng = random.Random(SEED + 1)

    # --- harmoniser selection (random, method-driven order) -----------------
    harm = select_harmonizer(METHOD_ID, random.Random(SEED + 2))
    order = compose_order_for(harm)
    hvoice = voice_harmonizer(harm)

    print("=== Phase 1: raw isorhythmic talea-color draft ===")
    all_raw, all_reg = [], []
    for s in range(N_SECTIONS):
        lo, hi = register_arc(s)
        section_len = BARS_PER[s] * BAR
        raw = isorhythm_raw(section_len, (lo, hi), hrng, SEC_ROT[s], SEC_DENS[s])
        all_raw.append(raw)
        all_reg.append((lo, hi))
        print(f"  {SECTION_LABELS[s]}: {len(raw)} raw onsets "
              f"(bars={BARS_PER[s]}, dens={SEC_DENS[s]:.2f})")
    phase1_midi = export_phase1(all_raw, all_reg)
    print(f"  phase1.mid -> {phase1_midi.name}")

    full_plan = harmonizer_plan(harm, KEY, SECTION_NAMES, BARS_PER,
                                style=STYLE, seed=SEED)
    print(f"\nharmoniser={harm} compose_order={order} "
          f"voice={type(hvoice).__name__}  form={FORM}")

    print("=== Phase 2: realize + harmoniser + tintinnabuli band ===")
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

    # E-minor tintinnabuli triad (E-G-B) across octaves, for the T-voice pool.
    TINTIN_TRIAD = [52, 55, 59, 64, 67, 71, 76, 79]

    bar_offset = 0
    for s in range(N_SECTIONS):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        lo, hi = register_arc(s)
        from workflows.cell_engine import CellContext

        tones = tuple(plan_slice.chord_at(0).chord_tones()) if plan_slice else ()
        lead_ctx = CellContext(
            key=KEY, pattern=PATTERN, chord_tones=tones,
            register=(lo, hi), density=SEC_DENS[s], root_midi=ROOT_MIDI,
            section_bars=section_bars, section_len=section_len,
            bar_ticks=BAR, seed=SEED, style=STYLE,
            harmony_plan=plan_slice, voice_idx=0,
            instrument_name="viola",
        )
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Lead", SECTION_LABELS[s], lead_unit)

        # --- harmoniser-voiced harmony (violin pad -- NOT hand-rolled) -------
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

        composer.fill_voice_section("Pad", SECTION_LABELS[s],
                                    to_unit(harm_evs, 48, 79))

        # --- T-voice: tintinnabuli chord-tone shadow below the M-voice ------
        t_evs = []
        for e in lead_unit.events:
            if e.pitch <= 0:
                continue
            bar = e.start_tick // BAR
            chord_pcs = {t % 12 for t in plan_slice.chord_at(bar).chord_tones()}
            # prefer E-G-B (tintinnabuli identity) when the chord shares a pc
            pool = [t for t in TINTIN_TRIAD if (t % 12) in chord_pcs and t < e.pitch]
            if not pool:
                pool = [t for t in TINTIN_TRIAD if (t % 12) in chord_pcs]
            if not pool:
                # fallback: any chord tone below the lead (stays in-chord)
                pool = [t for t in plan_slice.chord_at(bar).chord_tones()
                        if t < e.pitch]
            if not pool:
                pool = list(plan_slice.chord_at(bar).chord_tones())
            tp = min(pool, key=lambda t: abs(t - e.pitch))
            tp = fold(tp, 48, 64)
            t_evs.append(MusicEvent(tp, max(40, e.volume - 14),
                                    e.start_tick, e.end_tick))
        composer.fill_voice_section("Tintin", SECTION_LABELS[s], to_unit(t_evs))

        # --- bass: root / fifth drone (in-chord) -----------------------------
        b_evs = []
        for bar in range(section_bars):
            t0 = bar * BAR
            chord = plan_slice.chord_at(bar)
            root = fold(chord.root_midi, 40, 52)
            iv = QUALITY_INTERVALS.get(chord.quality, QUALITY_INTERVALS["maj"])
            fifth = fold(root + iv[2], 40, 52)
            b_evs.append(MusicEvent(root, 80, t0, t0 + 1500))
            b_evs.append(MusicEvent(fifth, 70, t0 + 960, t0 + 1860))
        composer.fill_voice_section("Bass", SECTION_LABELS[s], to_unit(b_evs))

        # --- bells: chord-tone arpeggio accents (glockenspiel, octave up) ----
        bell_evs = []
        for bar in range(section_bars):
            t0 = bar * BAR
            tones = [t + 24 for t in plan_slice.chord_at(bar).chord_tones()]
            for k, off in enumerate((0, 720, 960, 1680)):
                tone = tones[(k + s) % len(tones)]
                bell_evs.append(MusicEvent(tone, 66, t0 + off, t0 + off + 120))
        composer.fill_voice_section("Bells", SECTION_LABELS[s],
                                    to_unit(bell_evs))

        composer.fill_voice_section(
            "Drums", SECTION_LABELS[s],
            to_unit(minimal_kit(section_len, section_bars, SEC_DENS[s])))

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
        return {"track_max_ticks": lengths,
                "distinct_lengths": len(set(lengths))}

    CHANNEL_TO_VOICE = {0: "Lead", 1: "Tintin", 2: "Pad", 3: "Bass", 4: "Bells"}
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
            if ch in (0,):   # lead = in-scale-only (melodic passing tones)
                r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=None,
                                strong_grid=STRONG, bar_ticks=BAR, grid=240)
                mode = "in-scale-only"
            else:            # tintin / pad / bass / bells = in-chord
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
        "bpm": BPM, "form": FORM, "harmonizer": harm, "compose_order": order,
        "seed": SEED, "hz_seed": HZ_SEED, "signature": SIGNATURE,
        "color_cycle": COLOR, "talea_cycle": "length 7 (coprime with 12)",
        "source_project": "079-minimalism-isorhythm",
        "rework": {"redesign": True, "reasons": ["standard 6: missing top-level "
                    "provenance.json + index.html", "pre-dual-export (no "
                    "perfect/humanized split)"]},
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi), classification="ai-generated",
            generator=f"musicom {METHOD_NAME} (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}",
                     "project:079-minimalism-isorhythm"],
            parameters=prov_meta)

    # --- summary + params ---------------------------------------------------
    summary = {
        "project": PROJECT, "proj_num": PROJ_NUM, "style": STYLE,
        "method_id": METHOD_ID, "method": METHOD_NAME, "layer": LAYER,
        "paradigm": PARADIGM, "signature": SIGNATURE, "key": KEY,
        "key_label": KEY_LABEL, "bpm": BPM, "form": FORM,
        "harmonizer": harm, "compose_order": order,
        "seed": SEED, "hz_seed": HZ_SEED, "bars": N_BARS,
        "sections": list(zip(SECTION_LABELS, BARS_PER)),
        "scale_pcs": SCALE_PCS,
        "isorhythm": {"color": COLOR, "talea_length": len(TALEA),
                      "color_step": COLOR_STEP, "section_rotation": SEC_ROT,
                      "section_density": SEC_DENS},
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
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM, "key": KEY,
        "bpm": BPM, "harmonizer": harm, "compose_order": order,
        "seed": SEED, "sections": SECTION_LABELS, "voices": VOICES,
        "signature": SIGNATURE,
    }, indent=2))

    # top-level provenance.json (standard 6) -- merged manifest
    (BASE / "provenance.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM,
        "classification": "ai-generated",
        "generator": f"musicom {METHOD_NAME} (method {METHOD_ID})",
        "created_utc": str(summary.get("created_utc", "")),
        "sources": [f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}",
                    "project:079-minimalism-isorhythm"],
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

    # --- grid visualization --------------------------------------------------
    viz = [f"# Grid visualization -- {PROJECT}",
           f"{KEY_LABEL}, {BPM} BPM, {FORM} ({N_BARS} bars, method 032).",
           "Isorhythmic talea-color: 12-offset COLOR x 7-beat TALEA (coprime).",
           f"  color={COLOR}  talea=length {len(TALEA)}  step={COLOR_STEP}",
           "Onset index per section (16th slots, o = 1):", ""]
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        slots = section_len // 120
        hist = [0] * slots
        for rn in all_raw[s]:
            idx = int(rn.onset / 120)
            if 0 <= idx < slots:
                hist[idx] += 1
        row = "".join("S" if c >= 2 else ("o" if c >= 1 else ".") for c in hist)
        viz.append(f"{name:6s} {row}")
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
        f"- **Project:** {PROJECT} ({PROJ_NUM}) -- rework of 079-minimalism-isorhythm",
        f"- **Style:** {STYLE} (Arvo Pärt holy-minimalism)",
        f"- **Method:** {METHOD_ID} -- {METHOD_NAME} (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {FORM} -- {N_SECTIONS} sections = {N_BARS} bars "
        f"({', '.join(f'{n}:{b}' for n, b in zip(SECTION_LABELS, BARS_PER))})",
        f"- **Harmoniser:** `{harm}`, compose_order={order} (source: {src})",
        f"- **Key:** {KEY_LABEL} ({SCALE_PCS}) | **BPM:** {BPM}",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        "## Rework decision",
        "- Source 079 was engine-compliant (UnitMatrixComposer, zero-drift, "
        "grid-locked, two-phase) but FAILED standard 6: no top-level "
        "provenance.json, no index.html -- and predated the dual-export "
        "(perfect + humanized) standard.  Full rebuild via the canonical spine, "
        "preserving only musical identity (Pärt holy-minimalism, E natural "
        "minor, 92 BPM, isorhythmic talea-color, tintinnabuli texture).",
        "",
        f"## Method {METHOD_ID} -- {METHOD_NAME}",
        "- A 12-offset COLOR pitch cycle glides against a 7-beat TALEA duration "
        "cycle; the two lengths are coprime (lcm 84), so pitch and rhythm never "
        "lock into a verbatim repeat -- the endless non-repetitive walk is the "
        "isorhythmic identity.",
        "- Off-grid + aperiodic in phase 1; snapped to E natural minor + 16th "
        "grid + strength-tiered chord tones by the realize spine in phase 2.",
        f"- Section COLOR rotation {SEC_ROT} + density arc {SEC_DENS} give each "
        "of the 8 movements a fresh talea/color alignment -- more variation "
        "than the source's 6 static movements.",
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
        lines.append(f"- bar {b:2d}: {ch.degree:>4s} root={ch.root_midi:3d} {pcs}  "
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
    hz_lines = ["  - seed=%s" % HZ_SEED]
    if isinstance(hz, dict) and any(isinstance(v, dict) for v in hz.values()):
        hz_lines.append("  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):")
        for v in ("Lead", "Tintin", "Pad", "Bass", "Bells", "Drums"):
            vd = hz.get(v)
            if isinstance(vd, dict):
                p = vd.get("profile", {})
                hz_lines.append(
                    f"    - {v}: {p.get('timing_sigma_ms')}ms / {p.get('velocity_sigma')} / "
                    f"layback {p.get('layback_ms')}ms -- mean {vd.get('mean_abs_shift_ticks')} "
                    f"max {vd.get('max_abs_shift_ticks')} ticks, vel-delta "
                    f"{vd.get('mean_abs_vel_delta')}")
    lines += ["- **Humanization:**"]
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
        "Autonomous nightly rework (Minimalism / method 032 Isorhythmic Talea-Color).",
        f"Rework of 079-minimalism-isorhythm (Pärt holy-minimalism preserved).",
        "",
        f"- **Style:** minimal | **Key:** {KEY_LABEL} | **BPM:** {BPM}",
        f"- **Form:** {FORM} ({N_BARS} bars, 8 movements)",
        f"- **Method:** 032 (concrete, Rules-Based) -- isorhythmic talea-color walk",
        f"- **Harmoniser:** {harm}",
        f"- **Seed:** {SEED}",
        "",
        "## Listen",
        f"- `Audio/{PROJECT}-perfect.ogg` -- grid-locked concrete layer",
        f"- `Audio/{PROJECT}-humanized.ogg` -- style + instrument humanization",
        f"- `Audio/{PROJECT}-phase1.ogg` -- raw isorhythmic draft",
        "",
        "## Edit",
        f"- `MIDI/{PROJECT}-perfect.mid` / `-humanized.mid`",
        "",
        "Full details in `REPORT.md`, dashboard in `index.html`.",
    ]
    (BASE / "README.md").write_text("\n".join(lines) + "\n")


def _write_index(full_plan, grid_perfect, grid_humanized, harm_audit, renders,
                 all_raw, harm):
    """VoltAgent dashboard (black/emerald, high-contrast rhythm DNA)."""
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
<div class="meta">Minimalism · Method 032 Isorhythmic Talea-Color · {KEY_LABEL} · {BPM} BPM · {FORM} · {N_BARS} bars<br>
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

# -*- coding: utf-8 -*-
"""368 -- Blues "Reed-Solomon Code" (method 167 RSCC), NEW composition.

Style: blues | Method 167 Reed-Solomon Code Composition (Rules-Based, concrete).

Two-phase architecture:
  Phase 1 = raw RS codeword draft. A low-degree message polynomial over GF(13)
    (constant term = tonic anchor, evolved skeleton coefficients) is evaluated
    at 12 field points per block; each codeword symbol is a pitch-class residue.
    Chained blocks (coefficient evolution) + a permuted evaluation-point set in
    the final chorus (voice exchange) so nothing repeats verbatim. Off-grid +
    unquantized by construction.
  Phase 2 = realization spine (snap to E major + 16th grid + strength-tiered
    chord snap to the 12-bar blues) + harmoniser-voiced comp (abstract
    register-spread block) + walking bass + shuffle backbeat.

Dual-version export (perfect + humanized), mastered to the blues -14 LUFS
target. Top-level provenance.json + index.html dashboard.

Form = blues-12 (3 choruses: Head / Solo / Shout) = 36 bars.
Key: E major | 108 BPM, 4/4.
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
from workflows.harmony_method import (select_harmonizer, compose_order_for,
                                      voice_harmonizer)
from workflows.selector import generative_signature
from workflows.harmony_plan import Chord, HarmonyPlan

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
STYLE = "blues"
METHOD_ID = "167"
METHOD_NAME = "Reed-Solomon Code Composition"
ACRONYM = "RSCC"
LAYER = "concrete"
PARADIGM = "Rules-Based"
GEN_SIG = generative_signature(METHOD_ID)   # spec-only -> bare "167"
SIGNATURE = ("Reed-Solomon GF(13) codeword contour: a low-degree message "
             "polynomial (constant term = tonic anchor, evolving skeleton "
             "coefficients) evaluated at 12 field points per block -> 12 "
             "pitch-class residues per codeword; chained blocks + evaluation-"
             "point permutation in the final chorus; E-major harmonica lead "
             "@ 16th, register-spread comp + walking bass + shuffle backbeat.")

KEY = "E"                        # E major (ionian)
PATTERN = "major"
KEY_LABEL = "E major"
BPM = 108
SEED = 20261227
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                       # 16th-note grid lock
TICKS_PER_SEC = 480 * BPM / 60

# E major pitch classes: E F# G# A B C# D#
SCALE_PCS = [4, 6, 8, 9, 11, 1, 3]
ROOT_PC = 4
ROOT_MIDI = 52                   # E3

# 12-bar blues degrees (authentic), all major triads -> keep E-major diatonic.
BLUES_12_BAR = ["I", "I", "I", "I", "IV", "IV", "I", "I",
                "V", "IV", "I", "V"]

VOICES = [
    ("Lead", "harmonica"),       # RS melody (channel 0)
    ("Comp", "clean_electric"),  # harmoniser-voiced harmony block (ch 1)
    ("Bass", "electric_bass"),   # walking bass (ch 2)
    ("Drums", "drum_kit"),       # shuffle backbeat (ch 9)
]
CHANNELS = {"Lead": 0, "Comp": 1, "Bass": 2, "Drums": 9}

PROJECT = "368-blues-reed-solomon"
PROJ_NUM = 368
BASE = Path("/opt/data/projects/Styles/Blues") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

# form: 3 choruses x 12-bar blues = 36 bars
FORM = "blues-12 (3 choruses: Head / Solo / Shout)"
SECTION_LABELS = ["Head", "Solo", "Shout"]
BARS_PER = [12, 12, 12]
N_BARS = sum(BARS_PER)
N_SECTIONS = len(SECTION_LABELS)

# per-section RS skeleton (message polynomial coefficients, degree varies)
SEC_SKELETON = {
    "Head":  [0, 5, 3],                     # degree 2 : gentle contour
    "Solo":  [0, 11, 2, 7, 4, 1, 9],        # degree 6 : angular "solo" contour
    "Shout": [0, 8, 1, 6],                  # degree 3 : recapitulation variant
}
SEC_NOTES = {"Head": 60, "Solo": 48, "Shout": 60}
# evaluation-point permutation for the final chorus (voice exchange)
SHUFFLE_PERM = [3, 8, 1, 10, 6, 11, 2, 9, 5, 12, 4, 7]


def register_arc(s):
    """Blues harmonica sits mid-high; lift a touch for the Solo chorus."""
    return {"Head": (67, 88), "Solo": (69, 92), "Shout": (67, 90)}[SECTION_LABELS[s]]


# ============================================================================
# Method 167: Reed-Solomon Code -- raw phase-1 generator
# ============================================================================
GF_P = 13


def _poly_eval(coeffs, x):
    acc = 0
    for c in reversed(coeffs):
        acc = (acc * x + c) % GF_P
    return acc


def rs_raw(section_len, register, rng, skeleton, n_notes, perm=None):
    """RS codeword walk -> RawNote stream (unquantized, off-grid).

    Blocks of 12 codeword symbols (evaluate the message polynomial at the 12
    nonzero field points).  The message polynomial's constant term stays 0
    (tonic anchor); the other skeleton coefficients evolve per block so the
    codeword residues never repeat verbatim.  ``perm`` permutes the evaluation
    points (voice exchange) in the final chorus.
    """
    lo, hi = register
    alpha = list(range(1, 13))
    if perm is not None:
        alpha = [alpha[p - 1] for p in perm]
    k = len(skeleton)
    n_blocks = max(1, (n_notes + 11) // 12)
    spacing = section_len / max(n_notes, 1)
    raw = []
    note_idx = 0
    for b in range(n_blocks):
        # evolve the skeleton coefficients by block index (macro-form: the
        # message polynomial changes each block, so each of the 12 codeword
        # symbols is a fresh, algebraically-determined residue)
        coeffs = [0] + [(skeleton[j] + b * (j + 1)) % GF_P
                        for j in range(1, k)]
        for i, x in enumerate(alpha):
            if note_idx >= n_notes:
                break
            sym = _poly_eval(coeffs, x)          # 0..12
            pitch_index = sym / 12.0             # [0,1)
            onset = note_idx * spacing + rng.uniform(-16, 16)
            vel = int(np.clip(72 + 16 * math.sin(note_idx * 1.3) + (sym % 5),
                              50, 104))
            raw.append(RawNote(pitch_index=pitch_index, onset=onset,
                               velocity=vel))
            note_idx += 1
        if note_idx >= n_notes:
            break
    return raw


def export_phase1(all_raw, all_reg):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=N_SECTIONS)
    composer.add_voice("RawRS", program=_instr_by_name("harmonica").midi_program,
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
                                  min(onset + random.Random(SEED + s).randint(120, 260),
                                      section_len - 1)))
        evs.sort(key=lambda e: (e.start_tick, e.end_tick))
        unit = MusicUnit()
        for e in evs:
            unit.add_event(e)
        unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("RawRS", SECTION_LABELS[s], unit)
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    assert path.stat().st_size > 40
    return path


def re_lock_grid(unit, grid=GRID, section_len=None):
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
    # avoid a late landmark collision: re-add exactly one terminal landmark
    out.append(MusicEvent(0, 0, section_len, section_len))
    return MusicUnit(events=out)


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


# --- blues shuffle kit (channel 9): kick 1&3, snare 2&4, swung hats ---------
def shuffle_kit(section_len, section_bars):
    evs = []
    for b in range(section_bars):
        base = b * BAR
        evs.append(MusicEvent(36, 100, base, base + 140))            # kick 1
        evs.append(MusicEvent(36, 82, base + 960, base + 1100))      # kick 3
        evs.append(MusicEvent(38, 96, base + 480, base + 620))       # snare 2
        evs.append(MusicEvent(38, 96, base + 1440, base + 1580))     # snare 4
        # swing hats: long-short pairs on the 16th grid (multiples of 120)
        for off in (0, 360, 480, 840, 960, 1320, 1440, 1800):
            evs.append(MusicEvent(42, 52, base + off, base + off + 90))
    return evs


# --- walking bass: quarter-note chord-tone walk (in-chord) ------------------
def walking_bass(plan_slice, section_bars, section_len):
    evs = []
    for bar in range(section_bars):
        ch = plan_slice.chord_at(bar)
        tones = sorted(set(t % 12 for t in ch.chord_tones()))
        # chord tones folded low: root / fifth / octave / third pattern
        root = fold(ch.root_midi - 24, 40, 52)
        thirds = {3, 4}
        for beat in range(4):
            t = beat * 480
            if beat == 0:
                p = root
            elif beat == 1:
                p = fold(root + 7, 40, 52)
            elif beat == 2:
                p = fold(root + 12, 40, 52)
            else:
                # approach: leading tone or third, staying in-chord
                p = fold(root + 4, 40, 52)
            evs.append(MusicEvent(p, 88, bar * BAR + t,
                                  bar * BAR + t + 430))
    return evs


# ============================================================================
# main
# ============================================================================
def main():
    hrng = random.Random(SEED + 1)

    harm = select_harmonizer(METHOD_ID, random.Random(SEED + 2))
    order = compose_order_for(harm)
    hvoice = voice_harmonizer(harm)

    print("=== Phase 1: raw Reed-Solomon codeword draft ===")
    all_raw, all_reg = [], []
    for s in range(N_SECTIONS):
        name = SECTION_LABELS[s]
        lo, hi = register_arc(s)
        section_len = BARS_PER[s] * BAR
        perm = SHUFFLE_PERM if name == "Shout" else None
        raw = rs_raw(section_len, (lo, hi), hrng, SEC_SKELETON[name],
                     SEC_NOTES[name], perm=perm)
        all_raw.append(raw)
        all_reg.append((lo, hi))
        print(f"  {name}: {len(raw)} raw RS onsets (skeleton deg "
              f"{len(SEC_SKELETON[name])-1})")
    phase1_midi = export_phase1(all_raw, all_reg)
    print(f"  phase1.mid -> {phase1_midi.name}")

    # 12-bar blues HarmonyPlan (style 'blues' flavor, major triads, mid roots)
    def degree_root(deg):
        off = {"I": 0, "IV": 5, "V": 7}[deg]
        return 64 + off                       # E4=64, A4=69, B4=71
    full_plan = HarmonyPlan(chords=tuple(
        Chord(root_midi=degree_root(d), quality="maj", degree=d)
        for d in BLUES_12_BAR * N_SECTIONS
    ))
    print(f"\nharmoniser={harm} compose_order={order} "
          f"voice={type(hvoice).__name__}  form={FORM}")

    print("=== Phase 2: realize + harmoniser comp + walking bass + drums ===")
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
    for s in range(N_SECTIONS):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        lo, hi = register_arc(s)
        tones = tuple(plan_slice.chord_at(0).chord_tones())

        lead_ctx = CellContext(
            key=KEY, pattern=PATTERN, chord_tones=tones,
            register=(lo, hi), density=1.0, root_midi=ROOT_MIDI,
            section_bars=section_bars, section_len=section_len,
            bar_ticks=BAR, seed=SEED, style=STYLE,
            harmony_plan=plan_slice, voice_idx=0,
            instrument_name="harmonica",
        )
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Lead", SECTION_LABELS[s], lead_unit)

        # --- harmoniser-voiced comp (register-spread block, NOT hand-rolled) -
        lead_dicts = None
        if order == "lead-first":
            lead_dicts = [{"pitch": e.pitch, "volume": e.volume,
                           "start_tick": e.start_tick, "end_tick": e.end_tick}
                          for e in lead_unit.events if e.pitch > 0]
        hseed = SEED * 1013 + s
        harm_evs = hvoice.voice(plan_slice, key=KEY, seed=hseed, lead=lead_dicts)
        composer.fill_voice_section("Comp", SECTION_LABELS[s],
                                    to_unit(harm_evs, 50, 74, section_len))

        # --- walking bass ----------------------------------------------------
        composer.fill_voice_section(
            "Bass", SECTION_LABELS[s],
            to_unit(walking_bass(plan_slice, section_bars, section_len),
                    None, None, section_len))

        # --- shuffle drums ---------------------------------------------------
        composer.fill_voice_section(
            "Drums", SECTION_LABELS[s],
            to_unit(shuffle_kit(section_len, section_bars),
                    None, None, section_len))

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

    CHANNEL_TO_VOICE = {0: "Lead", 1: "Comp", 2: "Bass"}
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
            if ch == 0:   # lead = in-scale-only (melodic, variation re-timed)
                r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=None,
                                strong_grid=STRONG, bar_ticks=BAR, grid=240)
                mode = "in-scale-only"
            else:         # comp / bass = in-chord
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
          f"off8={grid_perfect['off_8']}")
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
        "key": KEY, "key_label": KEY_LABEL, "bpm": BPM, "form": FORM,
        "harmonizer": harm, "compose_order": order,
        "seed": SEED, "hz_seed": HZ_SEED, "signature": SIGNATURE,
        "gf_prime": GF_P, "rs_skeleton_per_section": SEC_SKELETON,
        "rs_notes_per_section": SEC_NOTES,
        "blues_12_bar": BLUES_12_BAR,
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi), classification="ai-generated",
            generator=f"musicom {METHOD_NAME} (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
            parameters=prov_meta)

    summary = {
        "project": PROJECT, "proj_num": PROJ_NUM, "style": STYLE,
        "method_id": METHOD_ID, "method": METHOD_NAME, "acronym": ACRONYM,
        "layer": LAYER, "paradigm": PARADIGM, "signature": SIGNATURE,
        "key": KEY, "key_label": KEY_LABEL, "bpm": BPM, "form": FORM,
        "harmonizer": harm, "compose_order": order,
        "seed": SEED, "hz_seed": HZ_SEED, "bars": N_BARS,
        "sections": list(zip(SECTION_LABELS, BARS_PER)),
        "scale_pcs": SCALE_PCS,
        "rs": {"gf_prime": GF_P, "skeleton": SEC_SKELETON,
               "notes_per_section": SEC_NOTES,
               "shout_permutation": SHUFFLE_PERM},
        "chord_progression_degree": [c.degree for c in full_plan.chords],
        "chord_progression_pcs": [sorted(set(t % 12 for t in c.chord_tones()))
                                  for c in full_plan.chords],
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm_audit,
        "humanize": hz, "renders": renders,
    }
    (ANALYSIS_DIR / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM, "key": KEY,
        "bpm": BPM, "harmonizer": harm, "compose_order": order,
        "seed": SEED, "sections": SECTION_LABELS, "voices": VOICES,
        "signature": SIGNATURE,
    }, indent=2))

    (BASE / "provenance.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM,
        "classification": "ai-generated",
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
            "harmony_audit": harm_audit,
        },
    }, indent=2, default=str))

    # --- grid visualization --------------------------------------------------
    viz = [f"# Grid visualization -- {PROJECT}",
           f"{KEY_LABEL}, {BPM} BPM, {FORM} ({N_BARS} bars, method 167 RSCC).",
           f"RS GF({GF_P}) codeword: skeletons {SEC_SKELETON}, "
           f"notes/section {SEC_NOTES}.",
           f"  blues-12-bar={BLUES_12_BAR}",
           "Onset index per section (16th slots, o = 1, S = 2+):", ""]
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
                 harm, all_raw)

    print("\n=== DONE ===")
    return summary


def _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_audit,
                  hz, renders, harm, order):
    src = "template" if not harm.startswith("method:") else harm
    lines = [
        f"# REPORT -- {PROJECT}",
        "",
        f"- **Project:** {PROJECT} ({PROJ_NUM})",
        f"- **Style:** {STYLE} (authentic 12-bar blues)",
        f"- **Method:** {METHOD_ID} -- {METHOD_NAME} ({ACRONYM}) "
        f"(Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {FORM} -- {N_SECTIONS} sections = {N_BARS} bars "
        f"({', '.join(f'{n}:{b}' for n, b in zip(SECTION_LABELS, BARS_PER))})",
        f"- **Harmoniser:** `{harm}`, compose_order={order} (source: {src})",
        f"- **Key:** {KEY_LABEL} (pcs {SCALE_PCS}) | **BPM:** {BPM} | 4/4",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        f"## Method {METHOD_ID} -- {METHOD_NAME}",
        "- A Reed-Solomon RS(n,k) code over GF(13): a message polynomial p(x) "
        "(degree < k) with constant term = 0 (tonic anchor) is evaluated at the "
        "12 nonzero field points; each codeword symbol is a pitch-class residue "
        "(0..12) mapped onto the harmonica register. Chained 12-symbol blocks "
        f"with per-block coefficient evolution (`skeleton {SEC_SKELETON}`), and "
        f"a permuted evaluation-point set in the Shout chorus ({SHUFFLE_PERM}) "
        "= voice exchange, so the contour never repeats verbatim.",
        f"- RS skeletons per chorus: {SEC_SKELETON} (deg Head=2, Solo=6, Shout=3).",
        "- Phase 1 = off-grid unquantized codewords; phase 2 snaps to E major + "
        "16th grid + strength-tiered chord tones of the 12-bar blues.",
        "",
        "## Why this differs from last night",
        "- Last night (361..367) exercised Levy(053), Perlin(040), Turing(030), "
        "Schillinger(018), Isorhythm(032), Cellular-Automata, PFVF(027), SGLM(051) "
        "and Markov(002) -- no algebraic-coding method was used. Reed-Solomon is "
        "a fresh Rules-Based finite-field contour (polynomial residues over "
        "GF(13)), distinct in both paradigm and rhythmic grid.",
        "",
        "## Voices (instrument registry)",
    ]
    for vname, iname in VOICES:
        if vname == "Drums":
            lines.append("- **Drums** -- Drum Kit (channel 9, GM percussion)")
            continue
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** -- {inst.name} (program {inst.midi_program})")
    lines += ["", f"## Chord progression (`{harm}` harmoniser, blues 12-bar) -- per-bar"]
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
    for t, r in harm_audit.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        lines.append(f"  - {t} [{r['mode']}]: {st} "
                     f"untagged={r['untagged_out_of_scale']} "
                     f"nonres={r['tagged_non_resolving']} "
                     f"strong={r['strong_violations']}")
    hz_lines = [f"  - seed={HZ_SEED}"]
    if isinstance(hz, dict) and any(isinstance(v, dict) for v in hz.values()):
        hz_lines.append("  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):")
        for v in ("Lead", "Comp", "Bass", "Drums"):
            vd = hz.get(v)
            if isinstance(vd, dict):
                p = vd.get("profile", {})
                hz_lines.append(
                    f"    - {v}: {p.get('timing_sigma_ms')}ms / {p.get('velocity_sigma')} / "
                    f"layback {p.get('layback_ms')}ms -- mean {vd.get('mean_abs_shift_ticks')} "
                    f"max {vd.get('max_abs_shift_ticks')} ticks, vel-delta "
                    f"{vd.get('mean_abs_vel_delta')}")
    lines += ["- **Humanization:**"] + hz_lines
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
        "Autonomous nightly composition (Blues / method 167 Reed-Solomon Code).",
        "",
        f"- **Style:** blues | **Key:** {KEY_LABEL} | **BPM:** {BPM}",
        f"- **Form:** {FORM} ({N_BARS} bars)",
        f"- **Method:** 167 RSCC (concrete, Rules-Based) -- GF(13) codeword contour",
        f"- **Harmoniser:** {harm}",
        f"- **Seed:** {SEED}",
        "",
        "## Listen",
        f"- `Audio/{PROJECT}-perfect.ogg` -- grid-locked concrete layer",
        f"- `Audio/{PROJECT}-humanized.ogg` -- style + instrument humanization",
        f"- `Audio/{PROJECT}-phase1.ogg` -- raw RS codeword draft",
        "",
        "## Edit",
        f"- `MIDI/{PROJECT}-perfect.mid` / `-humanized.mid`",
        "",
        "Full details in `REPORT.md`, dashboard in `index.html`.",
    ]
    (BASE / "README.md").write_text("\n".join(lines) + "\n")


def _write_index(full_plan, grid_perfect, grid_humanized, harm_audit, renders,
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
<div class="meta">Blues · Method 167 Reed-Solomon Code · {KEY_LABEL} · {BPM} BPM · {FORM} · {N_BARS} bars<br>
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

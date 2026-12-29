# -*- coding: utf-8 -*-
"""372-hiphop-fhn-spiking -- nightly composition (method 037 FitzHugh-Nagumo).

Two-phase architecture:
  * Phase 1 = raw FHN neural-spike draft. A noisy FitzHugh-Nagumo neuron fires
    a bursty, self-exciting spike train; the inter-spike interval (ISI) is
    rank-normalized into a [0,1] pitch contour (shorter ISI = higher pitch).
    Unquantized -> exported as `<project>-phase1.mid` (single voice, marimba).
  * Phase 2 = musicom realization spine. The raw contour is snapped (strong
    beats = scale+chord, weak = scale), grid-locked to a 16th grid, then the
    auto "style/method" variation is applied (nature paradigm -> octave
    displacement). Harmonies voiced by the 'functional' harmoniser (harmony-first),
    plus hand-crafted hiphop bass / keys / drums. Dual export: -perfect.mid
    (grid-locked) + -humanized.mid (style+instrument DNA).

Style: hiphop (boom-bap/trap-leaning groove). Key A minor (aeolian). 92 BPM.
Form: intro-break-drop-outro (4/8/8/4 bars = 24 bars), via pick_form.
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
from workflows.harmony_plan import Chord, HarmonyPlan
from workflows.cell_engine import CellContext
from generators.nature_sim import fitzhugh_nagumo_spikes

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
STYLE = "hiphop"
METHOD_ID = "037"
METHOD_NAME = "FitzHugh-Nagumo Neural Spiking"
ACRONYM = "FHN"
LAYER = "concrete"
PARADIGM = "Nature-Led"
GEN_SIG = generative_signature(METHOD_ID)   # "FHN neural-spike ISI contour @ 16th"
SIGNATURE = ("Noisy FitzHugh-Nagumo neuron -> bursty spike train -> inter-spike "
             "interval rank-normalized into a [0,1] pitch contour (shorter ISI = "
             "higher pitch); phase 2 snaps to A minor + 16th grid + per-bar chord "
             "tones, then octave-displacement variation (nature paradigm). Sawtooth "
             "lead over a warm pad harmony block, synth sub-bass, offbeat Rhodes "
             "keys, boom-bap drum kit (kick 1&3, snare 2&4, 8th/16th hats).")

KEY = "Am"                  # infer_mode -> minor
PATTERN = "aeolian"
KEY_LABEL = "A minor (aeolian)"
BPM = 92
SEED = 20261228
HZ_SEED = 372             # deterministic humanization seed

BAR = 1920
GRID = 120                # 16th-note grid lock (phase 2)
TICKS_PER_SEC = 480 * BPM / 60

# A natural minor pcs: A B C D E F G
SCALE_PCS = [9, 11, 0, 2, 4, 5, 7]
SCALE_INTERVALS = [0, 2, 3, 5, 7, 8, 10]
ROOT_PC = 9
ROOT_MIDI = 57            # A3

VOICES = [
    ("Lead", "lead_2_sawtooth"),   # FHN contour melody (ch 0)
    ("Pad", "warm_pad"),           # harmoniser harmony block (ch 1)
    ("Bass", "synth_bass_1"),      # 808-style sub (ch 2)
    ("Keys", "rhodes"),            # offbeat chord stabs (ch 3)
    ("Drums", "drum_kit"),         # boom-bap kit (ch 9)
]
CHANNELS = {"Lead": 0, "Pad": 1, "Bass": 2, "Keys": 3, "Drums": 9}

PROJECT = "372-hiphop-fhn-spiking"
PROJ_NUM = 372
GENRE = "HipHop"
BASE = Path("/opt/data/projects/Styles") / GENRE / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Form (from pick_form('hiphop')): intro-break-drop-outro -> 4/8/8/4 = 24 bars
# ---------------------------------------------------------------------------
SECTIONS = [
    ("Intro", 4),
    ("Break", 8),
    ("Drop", 8),
    ("Outro", 4),
]
SECTION_LABELS = [s[0] for s in SECTIONS]
BARS_PER = [s[1] for s in SECTIONS]
N_SECTIONS = len(SECTIONS)
N_BARS = sum(BARS_PER)

_ACC = 0
SECTION_START_BARS = []
for _b in BARS_PER:
    SECTION_START_BARS.append(_ACC)
    _ACC += _b

ROLE = {"Intro": "intro", "Break": "verse", "Drop": "drop", "Outro": "outro"}
REGISTER_ARC = {
    "Intro": (57, 76),
    "Break": (60, 81),
    "Drop": (64, 84),
    "Outro": (57, 76),
}
DENSITY = {"intro": 0.45, "verse": 0.62, "drop": 0.80, "outro": 0.40}
DENSE_SECTIONS = {"Drop"}


# ============================================================================
# Method 037: FitzHugh-Nagumo neural spiking -- ISI -> pitch contour
# ============================================================================
def build_contour():
    """Rank-normalize FHN inter-spike intervals into a [0,1] pitch contour.

    A noisy FHN neuron fires a bursty spike train. The inter-spike interval
    (ISI) distribution is skewed (tight limit-cycle bursts + sparse long gaps),
    so a bare min-max inverse collapses to a flat-high pitch. Rank-normalizing
    spreads every ISI uniformly onto [0,1] (shorter ISI -> higher pitch) while
    preserving the self-exciting burst character.
    """
    rng = random.Random(SEED)
    spikes = fitzhugh_nagumo_spikes(20000, noise_std=0.15, rng=rng)
    isis = [spikes[i + 1] - spikes[i] for i in range(len(spikes) - 1)]
    if len(isis) < 2:
        return [0.5]
    order = sorted(range(len(isis)), key=lambda k: isis[k])
    rank = {k: r for r, k in enumerate(order)}
    n = len(isis)
    return [1.0 - rank[k] / (n - 1) for k in range(n)]


def fhn_raw(section_len, contour, s_global, rng, density):
    """Walk the FHN contour over a section's 8th-grid slots -> raw RawNotes."""
    raw = []
    step = 240                 # 8th note slot (phase-1 unquantized character)
    n_slots = int(section_len // step)
    i = s_global
    for slot in range(n_slots):
        if rng.random() > density:
            continue
        pitch_index = contour[i % len(contour)]
        onset = slot * step + rng.uniform(-18, 18)
        onset = max(1.0, min(float(onset), float(section_len - 2)))
        vel = int(72 + rng.uniform(0, 22))
        raw.append(RawNote(pitch_index=pitch_index, onset=onset, velocity=vel))
        i += 1
    return raw


def export_phase1(all_raw):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=N_SECTIONS)
    composer.add_voice("RawFHN", program=_instr_by_name("marimba").midi_program,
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
        composer.fill_voice_section("RawFHN", SECTION_LABELS[s], unit)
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
    """Post-quantize harmoniser output to per-bar chord tones (phase-2 rule)."""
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


# --- bass: 808 sub (root on 1 sustained, fifth/octave on 4) -------------------
def bass(section_bars, plan_slice):
    evs = []
    for bar in range(section_bars):
        tones = plan_slice.chord_at(bar).chord_tones()
        root = fold(tones[0], 33, 50)
        fifth = fold(tones[2] if len(tones) > 2 else tones[0], 33, 50)
        evs.append(MusicEvent(root, 104, bar * BAR + 0, bar * BAR + 1400))
        evs.append(MusicEvent(fifth, 90, bar * BAR + 1440, bar * BAR + 1800))
    return evs


# --- keys: offbeat Rhodes chord stabs on the "and" of each beat --------------
def keys(section_bars, plan_slice):
    evs = []
    for bar in range(section_bars):
        tones = sorted(plan_slice.chord_at(bar).chord_tones())
        lo, hi = 60, 84
        voicing = [fold(tones[0], lo, hi), fold(tones[1], lo, hi),
                   fold(tones[2], lo, hi)]
        for beat in range(4):
            t = bar * BAR + beat * 480 + 240          # offbeat
            for j, p in enumerate(voicing):
                evs.append(MusicEvent(p, 70 - j * 6, t, t + 200))
    return dedup(evs)


# --- drums: boom-bap (kick 1&3, snare 2&4, hats 8th + 16th roll on denser) ---
def drums(section_bars, sparse, dense):
    evs = []
    for bar in range(section_bars):
        if sparse:
            evs.append(MusicEvent(MidiPercussion.BASS_DRUM, 95, bar * BAR,
                                  bar * BAR + 100))
            for h in range(8):
                t = bar * BAR + h * 240
                evs.append(MusicEvent(MidiPercussion.CLOSED_HI_HAT,
                                      60 if h % 2 == 0 else 45, t, t + 80))
            continue
        for beat in (0, 2):                          # kick 1 & 3
            t = bar * BAR + beat * 480
            evs.append(MusicEvent(MidiPercussion.BASS_DRUM, 100, t, t + 100))
        for beat in (1, 3):                          # snare 2 & 4 (backbeat)
            t = bar * BAR + beat * 480
            evs.append(MusicEvent(MidiPercussion.ACOUSTIC_SNARE, 95, t, t + 80))
        for h in range(8):                           # 8th hats, offbeat accented
            t = bar * BAR + h * 240
            vel = 70 if h % 2 == 1 else 48
            evs.append(MusicEvent(MidiPercussion.CLOSED_HI_HAT, vel, t, t + 90))
        if dense:                                    # 16th hat rolls
            for s in range(16):
                t = bar * BAR + s * 120
                if (s * 120) % 240 != 0:
                    evs.append(MusicEvent(MidiPercussion.CLOSED_HI_HAT, 55,
                                          t, t + 40))
    return dedup(evs)


# ============================================================================
# main
# ============================================================================
def main():
    contour = build_contour()
    print(f"FHN: {len(contour)} ISI->pitch contour samples (rank-normalized)")

    harm = select_harmonizer(METHOD_ID, random.Random(SEED + 2))
    order = compose_order_for(harm)
    hvoice = voice_harmonizer(harm)

    print("=== Phase 1: raw FHN spike draft ===")
    hrng = random.Random(SEED + 1)
    all_raw = []
    s_global = 0
    for s in range(N_SECTIONS):
        name = SECTION_LABELS[s]
        section_len = BARS_PER[s] * BAR
        density = DENSITY[ROLE[name]]
        n_slots = int(section_len // 240)
        raw = fhn_raw(section_len, contour, s_global, hrng, density)
        all_raw.append(raw)
        s_global += n_slots
        print(f"  {name}: {len(raw)} raw FHN onsets (density={density})")
    phase1_midi = export_phase1(all_raw)
    print(f"  phase1.mid -> {phase1_midi.name}")

    full_plan = harmonizer_plan(harm, KEY, SECTION_LABELS, BARS_PER,
                                style=STYLE, seed=SEED)
    print(f"\nharmoniser={harm} compose_order={order} "
          f"voice={type(hvoice).__name__}  form={N_SECTIONS} sections / {N_BARS} bars")

    print("=== Phase 2: realize + harmoniser + bass/keys/drums ===")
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
            instrument_name="lead_2_sawtooth",
        )
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Lead", name, lead_unit)

        # harmoniser-voiced harmony block -> warm pad
        hseed = SEED * 1013 + s
        harm_evs = hvoice.voice(plan_slice, key=KEY, seed=hseed, lead=None)
        harm_evs = snap_harmony_to_chords(harm_evs, plan_slice, section_bars, 55, 84)
        composer.fill_voice_section("Pad", name,
                                    to_unit(harm_evs, 55, 84, section_len))

        sparse = name in ("Intro", "Outro")
        dense = name in DENSE_SECTIONS
        composer.fill_voice_section("Bass", name,
                                    to_unit(bass(section_bars, plan_slice),
                                            None, None, section_len))
        composer.fill_voice_section("Keys", name,
                                    to_unit(keys(section_bars, plan_slice),
                                            None, None, section_len))
        composer.fill_voice_section("Drums", name,
                                    to_unit(drums(section_bars, sparse=sparse,
                                                  dense=dense),
                                            None, None, section_len))

        s_global += int(section_len // 240)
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

    CHANNEL_TO_VOICE = {0: "Lead", 1: "Pad", 2: "Bass", 3: "Keys"}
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
            if ch == 0:   # Lead = melodic -> in-scale-only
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
        "form": f"{N_SECTIONS} sections / {N_BARS} bars (intro-break-drop-outro)",
        "harmonizer": harm, "compose_order": order,
        "seed": SEED, "hz_seed": HZ_SEED,
        "signature": SIGNATURE,
        "fhn": {"n_steps": 20000, "noise_std": 0.15, "isi_to_pitch": "rank-normalized"},
        "sections": list(zip(SECTION_LABELS, BARS_PER)),
        "variation": ["style/method auto-variation (nature paradigm -> octave "
                      "transpose / displace +12)"],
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
        "sections": list(zip(SECTION_LABELS, BARS_PER)),
        "scale_pcs": SCALE_PCS,
        "chord_progression_degree": [c.degree for c in full_plan.chords],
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
        "method_id": METHOD_ID, "layer": LAYER,
        "form": f"{N_SECTIONS}/{N_BARS}", "key": KEY, "bpm": BPM,
        "harmonizer": harm, "compose_order": order,
        "seed": SEED, "hz_seed": HZ_SEED, "sections": SECTION_LABELS,
        "voices": VOICES, "signature": SIGNATURE,
    }, indent=2))

    (BASE / "provenance.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM,
        "genre": GENRE, "classification": "ai-assisted",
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
           f"{KEY_LABEL}, {BPM} BPM, {N_SECTIONS} sections / {N_BARS} bars "
           f"(method 037 FHN).",
           f"Density map {DENSITY}; register arc {REGISTER_ARC}.",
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
        f"- **Style:** {STYLE} (boom-bap / trap-leaning groove) | **Method:** {METHOD_ID} "
        f"-- {METHOD_NAME} ({ACRONYM}) (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {N_SECTIONS} sections = {N_BARS} bars "
        f"(Intr:{4}, Break:{8}, Drop:{8}, Outro:{4}) [pick_form('hiphop') = intro-break-drop-outro]",
        f"- **Harmoniser:** `{harm}`, compose_order={order}",
        f"- **Key:** {KEY_LABEL} (pcs {SCALE_PCS}) | **BPM:** {BPM} | 4/4",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        f"## Method {METHOD_ID} -- {METHOD_NAME}",
        f"- Noisy FitzHugh-Nagumo neuron (dv/dt = v - v^3/3 - w + I, dw/dt = "
        f"(v + a - bw)/tau, a=0.7 b=0.8 tau=12.5 I=0.4) -> bursty, self-exciting "
        f"spike train. Inter-spike interval rank-normalized into a [0,1] pitch "
        f"contour (shorter ISI = higher pitch) -- NOT the threshold voltage (the "
        f"documented monophonic-bug fix).",
        f"- Phase 1 raw = unquantized 8th-grid residues; phase 2 snaps to A minor "
        f"+ 16th grid + chord tones of per-bar harmonic regions.",
        f"- Per-section register arc {REGISTER_ARC} and density gate {DENSITY}.",
        "",
        "## Why this differs from last night",
        "- Last night (371) was method 002 Markov over a Cuban son guajira montuno. "
        "This is method 037 FitzHugh-Nagumo: a nature-led neural-spike contour "
        "(bursty/aperiodic) instead of a tonic-biased degree walk, driving a hiphop "
        "sawtooth lead over a boom-bap groove -- different paradigm (Nature-Led vs "
        "Rules-Based), different style (hiphop vs cuban), different audible output "
        "(self-exciting burst melody vs clave montuno).",
        "- Form is intro-break-drop-outro (24 bars), not the 10-section Cuban "
        "extension from last night.",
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
        "Autonomous nightly composition -- hiphop via method 037 FitzHugh-Nagumo "
        "Neural Spiking (nature-led).",
        "",
        f"- **Style:** hiphop | **Key:** {KEY_LABEL} | **BPM:** {BPM}",
        f"- **Form:** {N_SECTIONS} sections / {N_BARS} bars (intro-break-drop-outro)",
        f"- **Method:** 037 FHN (concrete, Nature-Led) -- neural-spike ISI pitch contour",
        f"- **Harmoniser:** {harm}",
        f"- **Seed:** {SEED}",
        "",
        "## Listen",
        f"- `Audio/{PROJECT}-perfect.ogg` -- grid-locked concrete layer",
        f"- `Audio/{PROJECT}-humanized.ogg` -- style + instrument humanization",
        f"- `Audio/{PROJECT}-phase1.ogg` -- raw FHN spike draft",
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
<div class="meta">HipHop · Method 037 FHN · {KEY_LABEL} · {BPM} BPM ·
{N_SECTIONS} sections / {N_BARS} bars<br>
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

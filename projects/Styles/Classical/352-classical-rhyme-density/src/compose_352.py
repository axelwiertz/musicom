# -*- coding: utf-8 -*-
"""352 — Classical Rhyme Density Control composition (method 009).

Two-phase: phase 1 = raw rhyme-density draft — a fixed 4-note "rhyme" contour
recurs at a CONTROLLED density (high in A, low in B) interleaved with a
developmental random walk (the "non-rhyme" line).  This is the poetic analogy:
rhyme density = how often the motto recurs; AABB-couple steadiness in A, free
verse in B.  Pitch is raw [0,1] height, onsets lightly jittered (off-grid = the
point of phase 1).  -> phase 2 = realization spine (snap to G major + grid-lock
+ classical style variation) + chordarp harmoniser (ChordDrivenArranger
chord/arp/bass routed to string pad / harp / cello) + timpani anchor.
Dual-version export (perfect + humanized), mastered to classical loudness.

Style: classical | Key: G major | 120 BPM | 3 x 8-bar = 24 bars (ABA form).
Method 009: Rhyme Density Control (Rules-Based, concrete layer).
"""
from __future__ import annotations

import json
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
from workflows.harmony_method import (harmonizer_plan, voice_harmonizer,
                                      compose_order_for)

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import by_name as _instr_by_name  # noqa: E402

from utilities.env import fluidsynth_bin
from sound.render.fluidsynth import discover_soundfont
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

# ============================================================================
# Configuration
# ============================================================================
STYLE = "classical"
METHOD_ID = "009"
METHOD_NAME = "Rhyme Density Control"
LAYER = "concrete"
PARADIGM = "Rules-Based"
SIGNATURE = ("Fixed 4-note 'rhyme' contour recurs at controlled density "
             "(A=0.80 / B=0.35 / A=0.75) interleaved with a developmental "
             "random walk; G-major classical realization @ 16th")
KEY = "G"
PATTERN = "major"
KEY_LABEL = "G major"
BPM = 120
FORM = "aba"
SECTION_NAMES = ["A", "B", "A"]
SECTION_LABELS = ["A1", "B", "A2"]
BARS_PER = [8, 8, 8]                    # 3 x 8 = 24 bars
HARMONIZER = "chordarp"                 # chord+arp+bass — differs from last night
COMPOSE_ORDER = compose_order_for(HARMONIZER)   # "harmony-first"
SEED = 2026121823
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                              # 16th-note grid lock
SLOT = 120                              # 16 pulses / bar

# G major pitch classes: G A B C D E F#
SCALE_PCS = [7, 9, 11, 0, 2, 4, 6]
ROOT_PC = 7
ROOT_MIDI = 55                          # G3

# Classical quartet + harp + timpani
VOICES = [
    ("Lead", "violin"),
    ("Pad", "string_ensemble"),
    ("Bass", "cello"),
    ("Arp", "harp"),
    ("Timpani", "timpani"),
]

# per-section melody profile (register arc: statement / lift / return)
SECTION_PROFILE = [
    (67, 91),   # A1  (statement)
    (71, 94),   # B   (contrast, lifted)
    (65, 89),   # A2  (return, resolved)
]

# rhyme density per section (the method's core control knob)
RHYME_DENSITY = [0.80, 0.35, 0.75]

# The "rhyme" — a fixed 4-note arch contour at fixed 16th positions.
RHYME = [0.30, 0.55, 0.42, 0.28]
RHYME_POS = [0, 3, 6, 9]                # 16th-slot onsets within the bar

PROJECT = "352-classical-rhyme-density"
BASE = Path("/opt/data/projects/Styles/Classical") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

rng = random.Random(SEED)


def _clamp01(x):
    return max(0.0, min(1.0, x))


# ============================================================================
# Method 009: Rhyme Density Control — raw phase-1 generator
# ============================================================================
def rhyme_density_raw(section_len, register, rng, density):
    """Emit RawNotes: 'rhyme bars' repeat the motif (perfect or slant rhyme);
    'free bars' are a developmental random walk.  density = P(rhyme bar)."""
    lo, hi = register
    raw = []
    n_bars = section_len // BAR
    dev = rng.uniform(0.30, 0.70)
    n_rhyme = 0
    for bar in range(n_bars):
        base = bar * BAR
        if rng.random() < density:
            n_rhyme += 1
            # perfect rhyme (verbatim) or slant rhyme (slightly transposed)
            trans = rng.choice([0.0, 0.0, 0.0, 0.06, -0.05])
            for k, pos in enumerate(RHYME_POS):
                if rng.random() < 0.92:
                    onset = base + pos * SLOT
                    raw.append(RawNote(
                        pitch_index=_clamp01(RHYME[k] + trans),
                        onset=float(onset + rng.randint(-20, 21)),
                        velocity=rng.randint(74, 98)))
        else:
            # free/developmental bar: dense random-walk fill (the non-rhyme line)
            for slot in range(16):
                if rng.random() < 0.55:
                    onset = base + slot * SLOT
                    dev = _clamp01(dev + rng.uniform(-0.14, 0.14))
                    raw.append(RawNote(
                        pitch_index=dev, onset=float(onset),
                        velocity=rng.randint(68, 92)))
    return raw


def export_phase1(all_raw, all_reg):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=len(SECTION_LABELS))
    composer.add_voice("RawLead", program=_instr_by_name("violin").midi_program,
                       channel=0)
    for name in SECTION_LABELS:
        composer.add_section(name, bars=8)
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        lo, hi = all_reg[s]
        evs = []
        for r in all_raw[s]:
            pitch = int(round(lo + r.pitch_index * (hi - lo)))
            onset = int(round(r.onset))
            onset = max(1, min(onset, section_len - 2))
            evs.append(MusicEvent(pitch, r.velocity, onset,
                                  min(onset + rng.randint(150, 260),
                                      section_len - 1)))
        evs.sort(key=lambda e: (e.start_tick, e.end_tick))
        unit = MusicUnit()
        for e in evs:
            unit.add_event(e)
        unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("RawLead", name, unit)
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


def _in_register(note, lo, hi):
    while note < lo:
        note += 12
    while note > hi:
        note -= 12
    return note


# ============================================================================
# Chordarp harmoniser: chord -> Pad, melody(arp) -> Arp, bass -> Bass
# ============================================================================
def chordarp_voices(plan_slice, seed):
    from sound.generators.chord_arranger import ChordDrivenArranger
    chords = [(c.root_midi, c.quality) for c in plan_slice.chords]
    arr = ChordDrivenArranger(bpm=BPM, bars=len(chords), seed=seed)
    # swing=0 + ratchet=0 keeps every onset grid-locked (perfect audit == 0)
    raw = arr.generate(chords, macros={"swing": 0.0, "ratchet": 0.0})
    chord_evs, arp_evs, bass_evs = [], [], []
    for e in raw:
        ev = MusicEvent(e["pitch"], e["vel"], e["start_tick"],
                        min(e["start_tick"] + e["duration_ticks"],
                            section_len_of(plan_slice)))
        if e["track"] == "chord":
            chord_evs.append(ev)
        elif e["track"] == "melody":
            arp_evs.append(ev)
        elif e["track"] == "bass":
            bass_evs.append(ev)
    return chord_evs, arp_evs, bass_evs


def section_len_of(plan_slice):
    return len(plan_slice.chords) * BAR


# ============================================================================
# Phase 2: realize spine + chordarp harmony + classical band
# ============================================================================
def build_phase2(all_raw, all_reg, full_plan):
    channels = {"Lead": 0, "Pad": 1, "Bass": 2, "Arp": 3, "Timpani": 4}
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=len(SECTION_LABELS))
    for vname, iname in VOICES:
        composer.add_voice(vname, program=_instr_by_name(iname).midi_program,
                           channel=channels[vname])
    for name in SECTION_LABELS:
        composer.add_section(name, bars=8)

    hv = voice_harmonizer(HARMONIZER)  # ChordArpHarmonizer

    REG_TIMPANI = (43, 55)

    bar_offset = 0
    for s, name in enumerate(SECTION_LABELS):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        lo, hi = SECTION_PROFILE[s]
        from workflows.cell_engine import CellContext

        def make_ctx(reg, vidx, iname, harmony_plan):
            tones = tuple(harmony_plan.chord_at(0).chord_tones()) if harmony_plan else ()
            return CellContext(
                key=KEY, pattern=PATTERN,
                chord_tones=tones,
                register=reg, density=1.0,
                root_midi=ROOT_MIDI,
                section_bars=section_bars, section_len=section_len,
                bar_ticks=BAR, seed=SEED, style=STYLE,
                harmony_plan=harmony_plan, voice_idx=vidx,
                instrument_name=iname,
            )

        # --- Lead (violin): rhyme-density montage, snap+grid+vary ----------
        lead_ctx = make_ctx((lo, hi), 0, "violin", plan_slice)
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Lead", name, lead_unit)

        # --- chordarp voices (Pad / Arp / Bass) ----------------------------
        cseed = SEED * 1017 + s
        chord_evs, arp_evs, bass_evs = chordarp_voices(plan_slice, cseed)

        def to_unit(evs):
            u = MusicUnit()
            for e in evs:
                e.end_tick = min(e.end_tick, section_len)
                u.add_event(e)
            u.add_event(MusicEvent(0, 0, section_len, section_len))
            return u

        composer.fill_voice_section("Pad", name, to_unit(chord_evs))
        composer.fill_voice_section("Arp", name, to_unit(arp_evs))
        composer.fill_voice_section("Bass", name, to_unit(bass_evs))

        # --- Timpani: chord root on 1, fifth on 3 --------------------------
        timp_evs = []
        for b in range(section_bars):
            ch = plan_slice.chord_at(b)
            tones = list(ch.chord_tones())
            root = _in_register(tones[0], REG_TIMPANI[0], REG_TIMPANI[1])
            fifth = _in_register(tones[0] + 7, REG_TIMPANI[0], REG_TIMPANI[1])
            base = b * BAR
            timp_evs.append(MusicEvent(root, 92, base, base + 420))
            timp_evs.append(MusicEvent(fifth, 78, base + 960, base + 1200))
        composer.fill_voice_section("Timpani", name, to_unit(timp_evs))

        bar_offset += section_bars

    ok, msg = composer.validate()
    assert ok, f"phase2 validate failed: {msg}"
    return composer


# ============================================================================
# Audits (read-only mido)
# ============================================================================
def grid_audit(midi_path):
    import mido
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
    import mido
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


def harmony_audit(midi_path, chord_pcs_by_bar):
    import mido
    mid = mido.MidiFile(str(midi_path))
    results = {}
    names = ["Lead", "Pad", "Bass", "Arp", "Timpani"]
    for i, track in enumerate(mid.tracks[1:]):
        ch = None
        for m in track:
            if getattr(m, "channel", None) is not None and m.type == "note_on":
                ch = m.channel
                break
        notes = []
        t = 0
        for m in track:
            t += m.time
            if getattr(m, "channel", None) == 9 or m.type == "program_change":
                continue
            if m.type == "note_on" and m.velocity > 0:
                notes.append({"pitch": m.note, "start_tick": t, "end_tick": t + 240})
        pitched = [n for n in notes if n["pitch"] > 0]
        vname = names[i] if i < len(names) else f"track{i+1}"
        if not pitched:
            results[vname] = {"audible": 0, "passes": True}
            continue
        # ch 0 = melodic (lead): in-scale-only (variation may move strong beats)
        if ch == 0:
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=None,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
            mode = "in-scale-only"
        else:
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
            mode = "in-chord"
        results[vname] = {
            "audible": r.audible, "passes": r.passes, "channel": ch,
            "mode": mode, "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations,
        }
    return results


# ============================================================================
# Render + master
# ============================================================================
def render_and_master(midi_path, out_name):
    sf = discover_soundfont()
    wav = AUDIO_DIR / f"{out_name}.wav"
    ogg = AUDIO_DIR / f"{out_name}.ogg"
    r = subprocess.run(
        [fluidsynth_bin(), "-ni", "-g", "1.2", "-F", str(wav), sf, str(midi_path)],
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
         "-codec:a", "libopus", "-application", "voip", "-b:a", "48k", str(ogg)],
        capture_output=True, text=True)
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


# ============================================================================
# Main
# ============================================================================
def main():
    n_bars = sum(BARS_PER)

    print("=== Phase 1: raw rhyme-density draft ===")
    all_raw, all_reg = [], []
    lrng = random.Random(SEED + 1)
    for s in range(len(SECTION_LABELS)):
        lo, hi = SECTION_PROFILE[s]
        section_len = BARS_PER[s] * BAR
        raw = rhyme_density_raw(section_len, (lo, hi), lrng, RHYME_DENSITY[s])
        all_raw.append(raw)
        all_reg.append((lo, hi))
        print(f"  {SECTION_LABELS[s]}: {len(raw)} raw notes "
              f"(density={RHYME_DENSITY[s]})")
    phase1_midi = export_phase1(all_raw, all_reg)
    print(f"  phase1.mid -> {phase1_midi.name}")

    full_plan = harmonizer_plan(HARMONIZER, KEY, SECTION_NAMES, BARS_PER,
                                style=STYLE, seed=SEED)

    print("\n=== Phase 2: realize + chordarp + classical band ===")
    composer = build_phase2(all_raw, all_reg, full_plan)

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
    print("\n=== Audits ===")
    grid_perfect = grid_audit(perfect_path)
    grid_humanized = grid_audit(humanized_path)
    drift = zero_drift_audit(perfect_path)
    print(f"  perfect grid:     off16={grid_perfect['off_16']}/{grid_perfect['total']}")
    print(f"  humanized grid:   off16={grid_humanized['off_16']}/{grid_humanized['total']}")
    print(f"  zero-drift:       distinct={drift['distinct_lengths']}")
    harm = harmony_audit(perfect_path, chord_pcs_by_bar)
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t}: {st} untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    # --- render + master ----------------------------------------------------
    print("\n=== Render + master ===")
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
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "hz_seed": HZ_SEED, "signature": SIGNATURE,
        "rhyme": RHYME, "rhyme_pos": RHYME_POS, "rhyme_density": RHYME_DENSITY,
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi), classification="ai-generated",
            generator=f"musicom {METHOD_NAME} (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
            parameters=prov_meta)

    # --- summary + params ---------------------------------------------------
    summary = {
        "project": PROJECT, "style": STYLE, "method_id": METHOD_ID,
        "method": METHOD_NAME, "layer": LAYER, "paradigm": PARADIGM,
        "signature": SIGNATURE, "key": KEY, "bpm": BPM, "form": FORM,
        "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "hz_seed": HZ_SEED, "bars": n_bars,
        "sections": list(zip(SECTION_LABELS, BARS_PER)),
        "scale_pcs": SCALE_PCS, "rhyme": RHYME, "rhyme_density": RHYME_DENSITY,
        "chord_progression_pcs": [sorted(set(t % 12 for t in c.chord_tones()))
                                  for c in full_plan.chords],
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm,
        "humanize": hz, "renders": renders,
    }
    (ANALYSIS_DIR / "summary.json").write_text(
        json.dumps(summary, indent=2, default=str))
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": 352, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM, "key": KEY,
        "bpm": BPM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "sections": SECTION_LABELS, "voices": VOICES,
        "rhyme": RHYME, "rhyme_density": RHYME_DENSITY, "signature": SIGNATURE,
    }, indent=2))

    # --- grid visualization -------------------------------------------------
    viz = ["# Grid visualization — 352 Classical Rhyme Density",
           "G major, 120 BPM, 3 x 8-bar sections (ABA).",
           "Rhyme Density Control (method 009): fixed rubric contour +",
           "controlled recurrence density (A=0.80, B=0.35, A=0.75).",
           "█ = rhyme motif onset, . = free developmental slot", ""]
    for s, name in enumerate(SECTION_LABELS):
        row = "".join("█" if k in RHYME_POS else "." for k in range(16))
        viz.append(f"{name:4s} rhyme 16th:[{row}]  contour={RHYME}  "
                   f"density={RHYME_DENSITY[s]}")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_report(n_bars, full_plan, grid_perfect, grid_humanized, drift,
                  harm, hz, renders)
    _write_readme(n_bars, full_plan)

    print("\n=== DONE ===")
    return summary


def _write_report(n_bars, full_plan, grid_perfect, grid_humanized, drift, harm,
                  hz, renders):
    lines = [
        f"# REPORT — {PROJECT}",
        "",
        f"- **Project:** {PROJECT} (352)",
        f"- **Style:** {STYLE}",
        f"- **Method:** {METHOD_ID} — {METHOD_NAME} (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {FORM} — {len(SECTION_LABELS)} x {BARS_PER[0]} bars = {n_bars} bars",
        f"- **Harmoniser:** `{HARMONIZER}`, compose_order={COMPOSE_ORDER} (source: template — chord+arp+bass arranger)",
        f"- **Key:** {KEY_LABEL} ({SCALE_PCS}) | **BPM:** {BPM}",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        "## Why this piece differs from last night",
        "- 350 was a CONCRETE isorhythmic method (032 talea x color) with "
        "`functional` close-triad pad; tonight is a fresh CONCRETE method (009 "
        "Rhyme Density Control) with `chordarp` chord+arp+bass texture — a "
        "different method paradigm AND a richer, spread harmony texture.",
        "",
        "## Method 009 — Rhyme Density Control",
        f"- **Rhyme** (motto): {RHYME} — a fixed 4-note arch contour at 16th "
        f"positions {RHYME_POS}.",
        f"- **Density** (the control knob): {RHYME_DENSITY} per section — the "
        "rhyme recurs densely in A (0.80/0.75) and thins to near free-verse in "
        "B (0.35).",
        "- Each bar is a **rhyme bar** (motto recurs, perfect or slant/transposed) "
        "or a **free bar** (developmental random walk).",
        "- Poetic analogy: AABB-couplet steadiness in A vs free verse in B.",
        "",
        "## Voices (instrument registry)",
    ]
    for vname, iname in VOICES:
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** — {inst.name} (program {inst.midi_program})")
    lines += ["", "## Chord progression (chordarp harmoniser) — per-bar pitch classes"]
    for b, ch in enumerate(full_plan.chords):
        pcs = sorted(set(t % 12 for t in ch.chord_tones()))
        lines.append(f"- bar {b:2d}: {pcs}  (tones {sorted(ch.chord_tones())})")
    lines += ["", "## Verification"]
    lines += [
        f"- **Grid (perfect):** off-16th = {grid_perfect['off_16']}/{grid_perfect['total']} (must be 0)",
        f"- **Grid (humanized):** off-16th = {grid_humanized['off_16']}/{grid_humanized['total']} (must be > 0)",
        f"- **Zero-drift:** distinct track lengths = {drift['distinct_lengths']} (must be 1)",
        "- **Harmony audit (perfect):**",
    ]
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        lines.append(f"  - {t} [{r['mode']}]: {st} untagged={r['untagged_out_of_scale']} "
                     f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")
    hz_lines = []
    if isinstance(hz, dict):
        for k in ("seed", "style", "profiles", "stats", "per_voice"):
            if k in hz:
                hz_lines.append(f"  - {k}: {hz[k]}")
    lines += ["- **Humanization:**"]
    lines += hz_lines or [f"  - seed={HZ_SEED}"]
    lines += ["", "## Renders (mastered)"]
    for out, rep in renders.items():
        lines.append(f"- {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
                     f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s "
                     f"(target {rep['target_lufs']} LUFS)")
    lines += ["", "## Files",
              "- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)",
              "- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)",
              "- Analysis/: `summary.json`, `grid_visualization.txt`",
              "- `README.md`, `params.json`, `REPORT.md`"]
    (BASE / "REPORT.md").write_text("\n".join(lines) + "\n")


def _write_readme(n_bars, full_plan):
    lines = [
        f"# {PROJECT}",
        "",
        f"Autonomous nightly composition (Classical / method 009 Rhyme Density Control).",
        "",
        f"- **Style:** classical | **Key:** G major | **BPM:** {BPM}",
        f"- **Form:** ABA (3 x 8 bars = {n_bars} bars)",
        f"- **Method:** 009 (concrete, Rules-Based) — density-controlled motto recurrence",
        f"- **Harmoniser:** chordarp (chord + arp + bass)",
        f"- **Seed:** {SEED}",
        "",
        "## Listen",
        "- `Audio/{PROJECT}-perfect.ogg` — grid-locked concrete layer",
        "- `Audio/{PROJECT}-humanized.ogg` — style + instrument humanization",
        "- `Audio/{PROJECT}-phase1.ogg` — raw rhyme-density draft",
        "",
        "## Edit",
        "- `MIDI/{PROJECT}-perfect.mid` / `-humanized.mid`",
        "",
        "Full details in `REPORT.md`.",
    ]
    (BASE / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()

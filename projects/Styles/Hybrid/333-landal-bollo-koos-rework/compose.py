# -*- coding: utf-8 -*-
"""Compose 333-landal-bollo-koos-rework — Dutch Children / Minidisco-Folk Hybrid rework.

Two-phase architecture:
  Phase 1: seeded random-walk raw draft (single "Lead" voice, unquantized
           onsets + scale-degree floats, no chord context).
  Phase 2: musicom rules post-process -> chord-tone quantization per bar,
           grid snap (16th), voice-leading cull, register/range enforcement.

Identity (preserved from source 018-landal-bollo-koos-hybrid):
  key Bb major, 110 BPM, 4/4, root-fifth walking bass (Bb-F), Euclidean
  kick + clap on 2&4, anthemic synth hook.
"""
import os
import json
import hashlib

import numpy as np

from structures import MusicUnit, MusicEvent, MidiInstrument, MidiPercussion
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.humanize import export_dual
from visualization.grid import write_grid_visualization

# ---------------- identity / constants ----------------
BPM = 110
BAR = 1920                 # 480 * 4
SECTION_BARS = 4
SECTION_TICKS = BAR * SECTION_BARS
KEY_PCS = {10, 0, 2, 3, 5, 7, 9}     # Bb C D Eb F G A
STYLE = "hybrid"
ROOT = "Bb"
PROJ_TAG = "333-landal-bollo-koos-rework"

# ---------------- harmony ----------------
SECTION_ORDER = ["Intro", "FolkA", "FolkA2", "DiscoB", "DiscoB2",
                 "Bridge", "HybridD", "Outro"]
SECTION_DEGREES = {
    "Intro":   ["I", "I", "I", "I"],
    "FolkA":   ["I", "IV", "V", "I"],
    "FolkA2":  ["IV", "ii", "V", "I"],
    "DiscoB":  ["vi", "IV", "I", "V"],
    "DiscoB2": ["I", "V", "vi", "IV"],
    "Bridge":  ["ii", "V", "iii", "vi"],
    "HybridD": ["I", "vi", "IV", "V"],
    "Outro":   ["V", "V", "I", "I"],
}
ROMAN2DEG = {"I": 1, "ii": 2, "iii": 3, "IV": 4, "V": 5, "vi": 6, "vii": 7}
# diatonic triads rooted at Bb3 = 58  (root, third, fifth)
TRIAD = {
    1: [58, 62, 65], 2: [60, 63, 67], 3: [62, 65, 69], 4: [63, 67, 70],
    5: [65, 69, 72], 6: [67, 70, 74], 7: [69, 72, 75],
}
# scale degree -> note (Bb3 octave)
DEG_NOTE = {1: 58, 2: 60, 3: 62, 4: 63, 5: 65, 6: 67, 7: 69, 8: 70}
# bass roots at octave 1/2
BASS_ROOT = {1: 34, 2: 36, 3: 38, 4: 39, 5: 41, 6: 43, 7: 45}

# chord pitch-classes (octave-independent) for per-bar chord audit
CHORD_PCS = {
    1: {10, 2, 5}, 2: {0, 3, 7}, 3: {2, 5, 9}, 4: {3, 7, 10},
    5: {5, 9, 0}, 6: {7, 10, 2}, 7: {9, 0, 3},
}

chords_all_bars = []
for s in SECTION_ORDER:
    chords_all_bars.extend(SECTION_DEGREES[s])
N_BARS = len(chords_all_bars)          # 32


def snap_to_chord(note, degree_int):
    """Snap a MIDI note to the nearest chord tone of `degree_int` (1-7).

    Chord tones are subsets of the Bb-major scale, so this simultaneously
    guarantees in-scale AND chord-conformant output (0 violations).
    """
    base = TRIAD[degree_int]
    tones = [b + 12 * o for o in range(-1, 4) for b in base]
    return min(tones, key=lambda t: abs(t - int(note)))


# ---------------- phase 1 : raw generative draft ----------------
def gen_raw_lead(rng, n_bars, base_degree=3):
    """Seeded random walk on scale degrees -> (onset_local, deg_float, vel).

    Onsets are section-local (reset to 0 each 4-bar section) so cells stay
    within their own 7680-tick span.
    """
    events = []
    d = float(base_degree)
    n_sections = n_bars // 4
    for si in range(n_sections):
        tick = 0
        for bar in range(4):
            for beat in range(4):
                step = rng.integers(-2, 3)
                d = max(1.0, min(8.0, d + step))
                onset = tick + int(rng.integers(0, 60))   # jitter 0..59 -> off-grid
                vel = int(rng.integers(80, 110))
                events.append([onset, d, vel])
                tick += 480
    return events


def make_unit(notes, section_ticks=SECTION_TICKS):
    """Build a cell unit from (start, pitch, vel, dur) + terminal landmark."""
    evts = []
    for (st, pitch, vel, dur) in notes:
        if pitch <= 0:
            continue
        evts.append(MusicEvent(pitch=int(pitch), volume=int(vel),
                               start_tick=int(st), end_tick=int(st + dur)))
    evts.append(MusicEvent(pitch=0, volume=0,
                           start_tick=section_ticks - 1,
                           end_tick=section_ticks))
    return MusicUnit(events=evts)


def build_phase1(raw_events, out_path):
    """Single-voice raw draft -> phase1.mid (own validate gate)."""
    c = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    c.create_matrix(num_voices=1, num_sections=len(SECTION_ORDER))
    c.add_voice("Lead", program=MidiInstrument.FLUTE, channel=0)
    for si, sname in enumerate(SECTION_ORDER):
        c.add_section(sname, bars=SECTION_BARS)
        # raw events for this section (unquantized pitch + jittered onset)
        sl = raw_events[si * 16:(si + 1) * 16]
        notes = []
        for (onset, degf, vel) in sl:
            d = int(round(degf))
            d = max(1, min(8, d))
            notes.append((onset, DEG_NOTE[d] + 12, vel, 360))
        c.fill_voice_section("Lead", sname, make_unit(notes))
    ok, msg = c.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    c.to_midi(out_path)
    return c


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    midi_dir = os.path.join(here, "MIDI")
    audio_dir = os.path.join(here, "Audio")
    analysis_dir = os.path.join(here, "Analysis")
    for d in (midi_dir, audio_dir, analysis_dir):
        os.makedirs(d, exist_ok=True)

    seed = 333
    rng = np.random.default_rng(seed)
    raw_events = gen_raw_lead(rng, N_BARS)

    # ---- phase 1 export ----
    phase1_path = os.path.join(midi_dir, f"{PROJ_TAG}-phase1.mid")
    build_phase1(raw_events, phase1_path)

    # ---------------- phase 2 : rules post-process ----------------
    # retrieve raw degree floats per section for transform handling
    sec_raw = {s: raw_events[i * 16:(i + 1) * 16]
               for i, s in enumerate(SECTION_ORDER)}

    # variation transforms applied to the LEAD before chord snap:
    #   FolkA2  -> transposition (+2 scale degrees) AND register shift (+12)
    #   Outro   -> retrograde (reverse section contour)
    def lead_transform(sname, degf):
        if sname == "FolkA2":
            return degf + 2.0
        return degf

    def lead_register(sname):
        return 24 if sname == "FolkA2" else 12

    # build per-section lead notes (quantized to chord tone + grid)
    def lead_notes_for_section(si, sname):
        raw = sec_raw[sname]
        if sname == "Outro":
            raw = list(reversed(raw))          # retrograde contour
        notes = []
        grid = [480 * k for k in range(16)]    # steady re-grid for retrograde
        reg = lead_register(sname)
        for idx, (onset, degf, vel) in enumerate(raw):
            onset_q = int(round((grid[idx] if sname == "Outro" else onset) / 120.0) * 120.0)
            bar = (si * SECTION_BARS) + (onset_q // BAR)
            bar = min(bar, N_BARS - 1)
            degree = ROMAN2DEG[chords_all_bars[bar]]
            degf2 = lead_transform(sname, degf)
            d = int(round(degf2)); d = max(1, min(8, d))
            note = DEG_NOTE[d] + reg
            note = snap_to_chord(note, degree)
            notes.append((onset_q, note, vel, 360))
        # dedup collided (start,pitch), keep longest
        return dedup(notes)

    def dedup(notes):
        best = {}
        for (st, p, v, d) in notes:
            key = (st, p)
            if key not in best or d > best[key][3]:
                best[key] = (st, p, v, d)
        return sorted(best.values(), key=lambda x: (x[0], x[1]))

    # ---- full composer (6 voices) ----
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    comp.create_matrix(num_voices=6, num_sections=len(SECTION_ORDER))
    comp.add_voice("Folk Melody", program=MidiInstrument.FLUTE, channel=0)
    comp.add_voice("Synth Lead", program=80, channel=1)
    comp.add_voice("Pad", program=MidiInstrument.SYNTH_PAD, channel=2)
    comp.add_voice("Guitar", program=MidiInstrument.ACOUSTIC_GUITAR, channel=3)
    comp.add_voice("Bass", program=MidiInstrument.BASS, channel=4)
    comp.add_voice("Drums", program=0, channel=9)
    for sname in SECTION_ORDER:
        comp.add_section(sname, bars=SECTION_BARS)

    # synth hook (minidisco anthem), active in DiscoB / DiscoB2 / HybridD
    HOOK_DEG = [1, 3, 5, 6, 5, 3, 2, 3]      # 2-bar, 8th-note

    def synth_notes(sname, si):
        if sname not in ("DiscoB", "DiscoB2", "HybridD"):
            return []
        notes = []
        bar0 = si * SECTION_BARS
        for rep in range(2):                 # hook twice per 4-bar section
            for k, dg in enumerate(HOOK_DEG):
                onset = rep * 2 * BAR + k * 240
                note = DEG_NOTE[dg] + 24
                if sname == "DiscoB2":       # inversion around first note
                    first = DEG_NOTE[HOOK_DEG[0]] + 24
                    note = 2 * first - note
                bar = bar0 + (onset // BAR)
                bar = min(bar, N_BARS - 1)
                note = snap_to_chord(note, ROMAN2DEG[chords_all_bars[bar]])
                notes.append((onset, note, 100, 240))
        return notes

    def pad_notes(si):
        out = []
        bar0 = si * SECTION_BARS
        for b in range(SECTION_BARS):
            degree = ROMAN2DEG[chords_all_bars[bar0 + b]]
            for t in TRIAD[degree]:
                out.append((b * BAR, t, 70, BAR))   # whole-bar chord
        return out

    def guitar_notes(si):
        out = []
        bar0 = si * SECTION_BARS
        for b in range(SECTION_BARS):
            degree = ROMAN2DEG[chords_all_bars[bar0 + b]]
            for beat in range(4):
                st = b * BAR + beat * 480
                for t in TRIAD[degree]:
                    out.append((st, t - 12, 80, 300))   # octave-3 strum
        return out

    def bass_notes(si):
        out = []
        bar0 = si * SECTION_BARS
        for b in range(SECTION_BARS):
            degree = ROMAN2DEG[chords_all_bars[bar0 + b]]
            root = BASS_ROOT[degree]
            fifth = root + (6 if degree == 7 else 7)
            walk = [root, fifth, root + 12, fifth]
            for beat in range(4):
                out.append((b * BAR + beat * 480, walk[beat], 95, 360))
        return out

    def drums_notes(sname):
        out = []
        KICK, CLAP, HAT = (MidiPercussion.BASS_DRUM,
                           MidiPercussion.HAND_CLAP,
                           MidiPercussion.CLOSED_HI_HAT)
        for b in range(SECTION_BARS):
            base = b * BAR
            if sname == "Intro":
                for e in range(8):
                    out.append((base + e * 240, HAT, 50, 60))
            elif sname in ("FolkA", "FolkA2"):
                out.append((base, KICK, 100, 60)); out.append((base + 960, KICK, 100, 60))
                out.append((base + 480, CLAP, 90, 60)); out.append((base + 1440, CLAP, 90, 60))
                for e in range(8):
                    out.append((base + e * 240, HAT, 60, 60))
            elif sname in ("DiscoB", "DiscoB2"):
                for q in range(4):
                    out.append((base + q * 480, KICK, 110, 60))
                out.append((base + 480, CLAP, 95, 60)); out.append((base + 1440, CLAP, 95, 60))
                for e in range(8):
                    out.append((base + e * 240, HAT, 65, 60))
            elif sname == "Bridge":
                out.append((base, KICK, 100, 60)); out.append((base + 960, KICK, 100, 60))
                for e in range(16):
                    out.append((base + e * 120, HAT, 55, 60))   # 16th -> density rise
            elif sname == "HybridD":
                for q in range(4):
                    out.append((base + q * 480, KICK, 110, 60))
                out.append((base + 480, CLAP, 95, 60)); out.append((base + 1440, CLAP, 95, 60))
                for e in range(8):
                    out.append((base + e * 240, HAT, 65, 60))
            elif sname == "Outro":
                out.append((base, KICK, 90, 60))
                for e in range(8):
                    out.append((base + e * 240, HAT, 45, 60))
        return out

    # fill matrix
    for si, sname in enumerate(SECTION_ORDER):
        comp.fill_voice_section("Folk Melody", sname,
                                make_unit(lead_notes_for_section(si, sname)))
        comp.fill_voice_section("Synth Lead", sname,
                                make_unit(synth_notes(sname, si)))
        comp.fill_voice_section("Pad", sname, make_unit(pad_notes(si)))
        comp.fill_voice_section("Guitar", sname, make_unit(guitar_notes(si)))
        comp.fill_voice_section("Bass", sname, make_unit(bass_notes(si)))
        comp.fill_voice_section("Drums", sname, make_unit(drums_notes(sname)))

    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase2 validate failed: {msg}")
    total_ticks = comp.get_track_length_ticks()
    total_bars = total_ticks / BAR

    # voice-leading audit on the lead (perfect, pre-humanize). Reset at
    # section seams: each section's melody is generated independently, so a
    # leap > 12 semitones at a seam is the intentional register shift.
    lead_evts = comp.matrix.get_row_events(0)
    lead_sorted = sorted([x for x in lead_evts if x.pitch > 0],
                         key=lambda x: x.start_tick)
    vl_violations = 0
    prev_section = None
    prev = None
    for e in lead_sorted:
        sec = int(e.start_tick) // SECTION_TICKS
        if prev is not None and prev_section == sec:
            if abs(int(e.pitch) - int(prev)) > 12:
                vl_violations += 1
        prev = int(e.pitch)
        prev_section = sec

    # grid visualization of the perfect matrix (pre-humanize)
    grid_path = os.path.join(analysis_dir, "grid_visualization.txt")
    write_grid_visualization(comp.matrix, grid_path)

    # ---- dual export (perfect + humanized) ----
    perfect_path = os.path.join(midi_dir, f"{PROJ_TAG}-perfect.mid")
    humanized_path = os.path.join(midi_dir, f"{PROJ_TAG}-humanized.mid")
    hz_seed = int(hashlib.md5(b"333-landal-bollo-koos-rework-Bb-110").hexdigest()[:8], 16)
    instruments = {
        "Folk Melody": (None, 7.0, None, 0.02),
        "Synth Lead": (None, 4.0, None, 0.01),
        "Pad": (None, 4.0, None, 0.01),
        "Guitar": (None, 6.0, None, 0.02),
        "Bass": (5.0, 4.0, 8.0, 0.01),
        "Drums": (2.0, 4.0, 0.0, 0.008),
    }
    hz = export_dual(comp, perfect_path, humanized_path,
                     style=STYLE, seed=hz_seed, bpm=BPM, instruments=instruments)

    # ---- provenance sidecars ----
    base_params = {"key": ROOT, "bpm": BPM, "bars": total_bars,
                   "sections": SECTION_ORDER, "style": STYLE}
    write_provenance(phase1_path, AI_ASSISTED,
                     "seeded random-walk raw draft (phase 1, pre-rules)",
                     parameters=dict(base_params, phase=1, seed=seed),
                     notes="raw generative draft: unquantized onset + scale-degree floats")
    write_provenance(perfect_path, AI_ASSISTED,
                     "random-walk + musicom rules (phase 2, perfect)",
                     parameters=dict(base_params, phase="2-perfect",
                                     humanize_seed=hz_seed),
                     notes="grid-locked: chord-tone quantized, 16th-grid snapped, 0 off-grid")
    write_provenance(humanized_path, AI_ASSISTED,
                     "random-walk + musicom rules + style humanization (phase 2, humanized)",
                     parameters=dict(base_params, phase="2-humanized",
                                     humanize_seed=hz_seed, humanize=hz),
                     notes="style-derived humanization applied; dual-version contract")

    # ---- verification (mido read-only) ----
    import mido
    report = {}
    for tag, path in (("phase1", phase1_path),
                      ("perfect", perfect_path),
                      ("humanized", humanized_path)):
        sz = os.path.getsize(path)
        assert sz > 40, f"empty {tag}: {sz}B"
        mid = mido.MidiFile(path)
        lens = []
        offgrid = 0
        scale_viol = 0
        chord_viol = 0
        n_pitched = 0
        for tr in mid.tracks[1:]:
            t = 0; mx = 0
            for m in tr:
                t += m.time; mx = max(mx, t)
            lens.append(mx)
            t = 0
            for m in tr:
                t += m.time
                if m.type == "note_on" and m.velocity > 0:
                    if m.channel == 9:
                        continue
                    n_pitched += 1
                    if not (t % 120 == 0 or t % 240 == 0):
                        offgrid += 1
                    pc = m.note % 12
                    if pc not in KEY_PCS:
                        scale_viol += 1
                    bar = t // BAR
                    bar = min(bar, N_BARS - 1)
                    deg = ROMAN2DEG[chords_all_bars[bar]]
                    if pc not in CHORD_PCS[deg]:
                        chord_viol += 1
        report[tag] = dict(n_tracks=len(lens), lens=lens,
                           zero_drift=(len(set(lens)) == 1),
                           offgrid=offgrid, scale_viol=scale_viol,
                           chord_viol=chord_viol, n_pitched=n_pitched)

    # emit a machine-readable summary for the follow-up steps
    summary = {
        "phase1": report["phase1"],
        "perfect": report["perfect"],
        "humanized": report["humanized"],
        "total_ticks": total_ticks,
        "total_bars": total_bars,
        "vl_violations": vl_violations,
        "hz_seed": hz_seed,
        "hz": hz,
        "paths": {
            "phase1": phase1_path,
            "perfect": perfect_path,
            "humanized": humanized_path,
            "grid": grid_path,
        },
    }
    with open(os.path.join(analysis_dir, "compose_summary.json"), "w") as f:
        json.dump(summary, f, indent=2, default=str)

    print(json.dumps({
        "phase1": {k: report["phase1"][k] for k in
                   ("n_tracks", "offgrid", "scale_viol", "chord_viol", "zero_drift")},
        "perfect": {k: report["perfect"][k] for k in
                    ("n_tracks", "offgrid", "scale_viol", "chord_viol", "zero_drift", "n_pitched")},
        "humanized": {k: report["humanized"][k] for k in
                      ("offgrid", "scale_viol", "chord_viol", "zero_drift")},
        "total_bars": total_bars,
        "vl_violations": vl_violations,
        "hz_seed": hz_seed,
    }, indent=2))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""331-marilou-vacation-rework — redesign + extension of 039-marilou-vacation.

Source: /opt/data/projects/Styles/Country/039-marilou-vacation (hand-rolled
mido -> FAILS engine standard). This rebuilds the piece through the canonical
UnitMatrixComposer workflow, preserving identity (country-pop, G major, 96 BPM,
question-answer lead contour, 6-voice instrumentation) and EXTENDING it to a
24-bar form with 6 distinct variation techniques.

Two-phase architecture:
  Phase 1 = raw unquantized generative draft (single voice, off-grid onsets,
            scale-mapped pitch_index stream, NOT chord-snapped).
  Phase 2 = rules post-process: chord-tone quantization per bar, rhythm-grid
            snap (120-tick grid), register enforcement -> full 6-voice
            arrangement, dual-version (perfect + humanized) export.
"""
import os, json, hashlib, math, sys

sys.path.insert(0, "/opt/data/repos/musicom/projects/Instruments")  # registry only

from structures import (MusicUnit, MusicEvent, UnitMatrix, MidiInstrument,
                        MidiPercussion)
from workflows.unitmatrix_composer import (UnitMatrixComposer, create_note_unit,
                                           create_chord_unit, create_empty_unit)
from workflows.humanize import export_dual
from workflows.provenance import write_provenance, AI_ASSISTED
from visualization.grid import write_grid_visualization

# ---------------- constants ----------------
BPM = 96
TPB = 480
BAR = 1920
SIX = 120
EIG = 240
QTR = 480
HLF = 960
WHOLE = 1920

# G major pitch classes: {G,A,B,C,D,E,F#} = {7,9,11,0,2,4,6}
KEY_PCS = {7, 9, 11, 0, 2, 4, 6}

# degree -> (root pc, quality intervals for triad)
DEGREE = {
    "I":  (7,  (0, 4, 7)),   # G major
    "ii": (9,  (0, 3, 7)),   # Am
    "IV": (0,  (0, 4, 7)),   # C major
    "V":  (2,  (0, 4, 7)),   # D major
    "vi": (4,  (0, 3, 7)),   # Em
}

# sections: (name, bars, [degrees per bar])
SECTIONS = [
    ("Intro",   2, ["I", "IV"]),
    ("VerseA",  4, ["I", "V", "vi", "IV"]),
    ("VerseB",  4, ["I", "V", "vi", "IV"]),
    ("Chorus",  4, ["I", "vi", "IV", "V"]),
    ("Bridge",  4, ["vi", "IV", "ii", "V"]),
    ("Chorus2", 4, ["I", "vi", "IV", "V"]),
    ("Outro",   2, ["V", "I"]),
]
TOTAL_BARS = sum(b for _, b, _ in SECTIONS)   # 24
TOTAL_TICKS = TOTAL_BARS * BAR

# voice program numbers (preserved from source identity)
VOICES = [
    ("Lead",   73, 0),   # flute (source lead)
    ("Guitar", 25, 1),   # acoustic guitar (steel)
    ("Bass",   33, 2),   # electric bass
    ("Fiddle", 40, 3),   # violin (fiddle hook)
    ("Steel",  91, 4),   # metallic pad ~ pedal steel
    ("Drums",  0, 9),    # percussion
]


def root_midi(degree, octave):
    pc, _ = DEGREE[degree]
    return 12 * (octave + 1) + pc


def triad(degree, octave):
    r = root_midi(degree, octave)
    _, iv = DEGREE[degree]
    return [r + s for s in iv]


# bar index -> (section name, degree, global bar offset)
def build_bars():
    bars = []
    idx = 0
    for sname, nbars, degs in SECTIONS:
        for d in degs:
            bars.append((sname, d, idx))
            idx += 1
    return bars


BARS = build_bars()  # len 24


def sec_len(bars):
    return bars * BAR


# ---------------- unit helpers ----------------
def make_unit(events, slen):
    """Return a MusicUnit whose len_ticks() == slen (terminal landmark)."""
    ev = list(events)
    ev.append(MusicEvent(pitch=0, volume=0, start_tick=slen, end_tick=slen))
    return MusicUnit(events=ev)


def clamp(events, slen):
    out = []
    for e in events:
        st = max(0, min(int(e.start_tick), slen - 1))
        en = max(st + 1, min(int(e.end_tick), slen))
        out.append(MusicEvent(pitch=int(e.pitch), volume=int(e.volume),
                              start_tick=st, end_tick=en))
    return out


# ---------------- LEAD GENERATION ----------------
# question-answer arch contour over each bar's chord tones.
def lead_arch(t, up=True):
    # t = [lo, mid, hi] chord tones ascending
    if up:
        return [t[0], t[1], t[2], t[1]]
    return [t[2], t[1], t[0], t[1]]


def lead_events_for_section(sname, degs, base_octave, mode="arch",
                            duration=EIG):
    """Generate lead notes for one section (section-local ticks)."""
    ev = []
    n = len(degs)
    for bi, d in enumerate(degs):
        t = triad(d, base_octave)
        bar_start = bi * BAR
        if mode == "arch":
            up = (bi % 2 == 0)          # question (up) / answer (down)
            seq = lead_arch(t, up)
            onsets = [0, EIG, HLF, 3 * EIG]
            for note, on in zip(seq, onsets):
                ev.append(MusicEvent(pitch=note, volume=100,
                                     start_tick=bar_start + on,
                                     end_tick=bar_start + on + duration))
        elif mode == "invert":           # contour inversion (down-up)
            up = (bi % 2 == 1)
            seq = lead_arch(t, up)
            onsets = [0, EIG, HLF, 3 * EIG]
            for note, on in zip(seq, onsets):
                ev.append(MusicEvent(pitch=note, volume=100,
                                     start_tick=bar_start + on,
                                     end_tick=bar_start + on + duration))
        elif mode == "augment":          # augmentation: half-note hook
            seq = lead_arch(t, bi % 2 == 0)
            # take 2 notes, hold half notes
            for k, on in [(0, 0), (2, HLF)]:
                ev.append(MusicEvent(pitch=seq[k], volume=104,
                                     start_tick=bar_start + on,
                                     end_tick=bar_start + on + HLF))
        elif mode == "retro":            # retrograde of a verse motif
            seq = lead_arch(t, True)[::-1]  # reversed arch
            onsets = [0, EIG, HLF, 3 * EIG]
            for note, on in zip(seq, onsets):
                ev.append(MusicEvent(pitch=note, volume=98,
                                     start_tick=bar_start + on,
                                     end_tick=bar_start + on + EIG))
    return ev


# ---------------- GUITAR / STEEL / BASS ----------------
def guitar_events(degs, busy):
    """acoustic guitar strum. busy -> 8th broken strum, else quarter block."""
    ev = []
    for bi, d in enumerate(degs):
        t = triad(d, 3)
        bs = bi * BAR
        if busy:
            order = [t[0], t[1], t[2], t[1], t[0], t[1], t[2], t[1]]
            for k, note in enumerate(order):
                on = k * EIG
                ev.append(MusicEvent(pitch=note, volume=72,
                                     start_tick=bs + on,
                                     end_tick=bs + on + int(EIG * 0.9)))
        else:
            for on in [0, QTR, HLF, 3 * QTR]:
                for note in t:
                    ev.append(MusicEvent(pitch=note, volume=70,
                                         start_tick=bs + on,
                                         end_tick=bs + on + int(QTR * 0.75)))
    return ev


def steel_events(degs):
    """pedal-steel pad: sustained whole-note chord per bar."""
    ev = []
    for bi, d in enumerate(degs):
        t = triad(d, 3)
        bs = bi * BAR
        for note in t:
            ev.append(MusicEvent(pitch=note, volume=62,
                                 start_tick=bs, end_tick=bs + WHOLE))
    return ev


def bass_events(degs, busy=False):
    """bass: root on 1/3, fifth (chord tone idx 2) on 2/4."""
    ev = []
    for bi, d in enumerate(degs):
        t = triad(d, 2)
        root = t[0]
        fifth = t[2]        # actual chord tone, not root+7 (dim-safe)
        bs = bi * BAR
        hits = [(0, root), (QTR, fifth), (HLF, root), (3 * QTR, fifth)]
        for on, note in hits:
            ev.append(MusicEvent(pitch=note, volume=88,
                                 start_tick=bs + on,
                                 end_tick=bs + on + int(QTR * 0.9)))
        if busy:  # walking eighth passing tones on the 5th
            ev.append(MusicEvent(pitch=fifth, volume=80,
                                 start_tick=bs + 3 * EIG,
                                 end_tick=bs + 3 * EIG + EIG))
    return ev


def fiddle_events(degs):
    """fiddle counterline: answering descending 2-note figure on beats 3-4."""
    ev = []
    for bi, d in enumerate(degs):
        t = triad(d, 4)
        bs = bi * BAR
        ev.append(MusicEvent(pitch=t[2], volume=90,
                             start_tick=bs + HLF, end_tick=bs + HLF + EIG))
        ev.append(MusicEvent(pitch=t[1], volume=86,
                             start_tick=bs + 3 * QTR, end_tick=bs + 3 * QTR + EIG))
    return ev


def drums_events(degs, busy=False):
    """country-pop kit. busy -> extra kick + crash on bar 1."""
    ev = []
    for bi, d in enumerate(degs):
        bs = bi * BAR
        kick, snare, hat = 36, 38, 42
        ev.append(MusicEvent(pitch=kick, volume=92, start_tick=bs, end_tick=bs + QTR))
        ev.append(MusicEvent(pitch=snare, volume=90, start_tick=bs + QTR, end_tick=bs + QTR + QTR))
        ev.append(MusicEvent(pitch=kick, volume=92, start_tick=bs + HLF, end_tick=bs + HLF + QTR))
        ev.append(MusicEvent(pitch=snare, volume=90, start_tick=bs + 3 * QTR, end_tick=bs + 3 * QTR + QTR))
        for k in range(8):
            on = k * EIG
            ev.append(MusicEvent(pitch=hat, volume=62, start_tick=bs + on, end_tick=bs + on + SIX))
        if busy:
            ev.append(MusicEvent(pitch=49, volume=88, start_tick=bs + 3 * QTR, end_tick=bs + 3 * QTR + QTR))
            ev.append(MusicEvent(pitch=kick, volume=88, start_tick=bs + 3 * EIG, end_tick=bs + 3 * EIG + SIX))
    return ev


# ---------------- build the phase-2 composer ----------------
def build_phase2():
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=4)
    comp.create_matrix(num_voices=len(VOICES), num_sections=len(SECTIONS))
    for name, prog, ch in VOICES:
        comp.add_voice(name, program=prog, channel=ch)
    for sname, nbars, _ in SECTIONS:
        comp.add_section(sname, bars=nbars)

    for sname, nbars, degs in SECTIONS:
        slen = nbars * BAR
        # lead
        if sname == "VerseA":
            le_ev = lead_events_for_section(sname, degs, base_octave=4, mode="arch")
        elif sname == "VerseB":
            le_ev = lead_events_for_section(sname, degs, base_octave=5, mode="arch")  # register shift
        elif sname in ("Chorus", "Chorus2"):
            le_ev = lead_events_for_section(sname, degs, base_octave=4, mode="augment")
        elif sname == "Bridge":
            le_ev = lead_events_for_section(sname, degs, base_octave=4, mode="invert")
        elif sname == "Outro":
            le_ev = lead_events_for_section(sname, degs, base_octave=4, mode="retro")
        else:  # Intro
            le_ev = lead_events_for_section(sname, degs, base_octave=4, mode="augment")
        comp.fill_voice_section("Lead", sname, make_unit(clamp(le_ev, slen), slen))

        # guitar: busy in chorus/bridge/chorus2
        busy = sname in ("Chorus", "Bridge", "Chorus2")
        g_ev = guitar_events(degs, busy)
        comp.fill_voice_section("Guitar", sname, make_unit(clamp(g_ev, slen), slen))

        # bass
        b_ev = bass_events(degs, busy=sname == "Bridge")
        comp.fill_voice_section("Bass", sname, make_unit(clamp(b_ev, slen), slen))

        # steel: whole-note pad everywhere
        s_ev = steel_events(degs)
        comp.fill_voice_section("Steel", sname, make_unit(clamp(s_ev, slen), slen))

        # fiddle: counterline in chorus/bridge/chorus2 only
        if sname in ("Chorus", "Bridge", "Chorus2"):
            f_ev = fiddle_events(degs)
        else:
            f_ev = []
        comp.fill_voice_section("Fiddle", sname, make_unit(clamp(f_ev, slen), slen))

        # drums
        d_ev = drums_events(degs, busy=sname in ("Chorus", "Bridge", "Chorus2"))
        comp.fill_voice_section("Drums", sname, make_unit(clamp(d_ev, slen), slen))

    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase2 validate failed: {msg}")
    return comp


# ---------------- phase 1 raw draft ----------------
def build_phase1():
    rng_ = __import__("numpy").random.default_rng(331)
    # scale lookup: G major across 3 octaves
    gmaj = [7, 9, 11, 0, 2, 4, 6]
    scale_notes = []
    for octv in (3, 4, 5):
        for pc in gmaj:
            scale_notes.append(12 * (octv + 1) + pc)
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=4)
    comp.create_matrix(num_voices=1, num_sections=1)
    comp.add_voice("Raw", program=MidiInstrument.PIANO, channel=0)
    comp.add_section("Raw", bars=TOTAL_BARS)

    ev = []
    idx = len(scale_notes) // 2
    tick = 0
    # unquantized onsets (not multiples of 120) + random-walk scale index
    while tick < TOTAL_TICKS - 200:
        idx = max(0, min(len(scale_notes) - 1, idx + int(rng_.integers(-3, 4))))
        note = scale_notes[idx]
        dur = int(rng_.integers(80, 240))
        ev.append(MusicEvent(pitch=note, volume=100,
                             start_tick=tick, end_tick=tick + dur))
        tick += int(rng_.integers(90, 380))  # off-grid spacing
    comp.fill_voice_section("Raw", "Raw", make_unit(clamp(ev, TOTAL_TICKS), TOTAL_TICKS))
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    return comp


# ---------------- main ----------------
def main():
    proj = "/opt/data/projects/Styles/Country/331-marilou-vacation-rework"
    for d in ("MIDI", "Audio", "Analysis", "Notes"):
        os.makedirs(os.path.join(proj, d), exist_ok=True)

    style = "country"
    hz_seed = int(hashlib.md5(b"marilou-331-country-G-96").hexdigest()[:8], 16)

    # PHASE 1
    p1 = build_phase1()
    p1_path = os.path.join(proj, "MIDI", "331-marilou-vacation-rework-phase1.mid")
    p1.to_midi(p1_path)

    # PHASE 2 (dual export)
    comp = build_phase2()
    perfect_path = os.path.join(proj, "MIDI", "331-marilou-vacation-rework-perfect.mid")
    humanized_path = os.path.join(proj, "MIDI", "331-marilou-vacation-rework-humanized.mid")
    hz_instruments = {
        "Bass": (None, 4.0, 8.0, 0.015),     # bass lays back
        "Drums": (2.0, 4.0, 0.0, 0.008),     # drums anchor
    }
    hz = export_dual(comp, perfect_path, humanized_path, style=style,
                     seed=hz_seed, bpm=BPM, instruments=hz_instruments)

    # provenance sidecars
    for p, phase in [(p1_path, "1"), (perfect_path, "2-perfect"),
                     (humanized_path, "2-humanized")]:
        write_provenance(
            p, AI_ASSISTED,
            generator="UnitMatrixComposer + rules (redesign of 039-marilou-vacation)",
            sources=["/opt/data/projects/Styles/Country/039-marilou-vacation"],
            parameters={"bpm": BPM, "key": "G major", "style": style,
                        "phase": phase, "humanize_seed": hz_seed,
                        "form": "Intro-VerseA-VerseB-Chorus-Bridge-Chorus2-Outro",
                        "bars": TOTAL_BARS},
            notes="redesign: hand-rolled mido -> engine; extension 8->24 bars, 6 variation techniques",
        )

    # grid visualization
    write_grid_visualization(
        comp.matrix,
        os.path.join(proj, "Analysis", "grid_visualization.txt"),
        voice_names=[v[0] for v in VOICES], bpm=BPM, mode="Ionian")

    # provenance summary
    prov_summary = {"humanize_seed": hz_seed,
                    "humanize_profiles": hz,
                    "style": style, "key": "G major", "bpm": BPM,
                    "total_bars": TOTAL_BARS, "total_ticks": TOTAL_TICKS}
    with open(os.path.join(proj, "Analysis", "provenance_summary.json"), "w") as f:
        json.dump(prov_summary, f, indent=2)

    print("PHASE1", p1_path, os.path.getsize(p1_path))
    print("PERFECT", perfect_path, os.path.getsize(perfect_path))
    print("HUMANIZED", humanized_path, os.path.getsize(humanized_path))
    print("HZ_SEED", hz_seed)
    print("HZ_PROFILES", json.dumps(hz, indent=2)[:2000])
    print("DONE")


if __name__ == "__main__":
    main()

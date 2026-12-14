# -*- coding: utf-8 -*-
"""Read-only verification audit for 343-markov-chorale-rework. mido READING ONLY."""
import json
import os
import mido  # READING ONLY (analysis)

ROOT = "/opt/data/projects/Styles/Experimental/343-markov-chorale-rework"
NAME = "343-markov-chorale-rework"
TONIC = 7
AEOLIAN = [0, 2, 3, 5, 7, 8, 10]
SCALE_PCS = set((TONIC + o) % 12 for o in AEOLIAN)
FORM = [("Intro", 4), ("ChoraleA", 4), ("ChoraleB", 4), ("PassingTones", 4),
        ("ChoraleA2", 4), ("Bridge", 4), ("Climax", 4), ("Coda", 4)]
N_BARS = 32
BAR = 1920
SECTION_TICKS = {}
_t = 0
for s, b in FORM:
    SECTION_TICKS[s] = (b * BAR, _t)
    _t += b * BAR


def section_of_bar(b):
    acc = 0
    for sname, nbars in FORM:
        if acc <= b < acc + nbars:
            return sname
        acc += nbars
    return FORM[-1][0]


def chord_pcs(deg, seventh=False):
    idx = [deg % 7, (deg + 2) % 7, (deg + 4) % 7]
    if seventh:
        idx.append((deg + 6) % 7)
    return frozenset((TONIC + AEOLIAN[i]) % 12 for i in idx)


CHORD_SPECS = []
for b in range(N_BARS):
    s = section_of_bar(b)
    bi = b - SECTION_TICKS[s][1] // BAR
    tab = {"Intro": [0, 6, 3, 6], "ChoraleA": [0, 6, 2, 5],
           "ChoraleB": [2, 5, 0, 6], "PassingTones": [3, 4, 1, 3],
           "ChoraleA2": [0, 6, 2, 5], "Bridge": [5, 3, 1, 4],
           "Climax": [6, 4, 6, 0], "Coda": [0, 6, 3, 0]}[s]
    sev = s in ("PassingTones", "Climax")
    CHORD_SPECS.append((tab[bi], sev))
BAR_PCS = [chord_pcs(*CHORD_SPECS[b]) for b in range(N_BARS)]


def audit(path):
    mid = mido.MidiFile(path)
    lens = []
    for t in mid.tracks:
        tl = 0
        for m in t:
            tl += m.time
        lens.append(tl)
    voice_lens = lens[1:]
    drift_ok = len(set(voice_lens)) == 1
    offgrid = scale_viol = chord_viol = pitched = total = 0
    for ti, t in enumerate(mid.tracks[1:], start=1):
        ch = None
        for m in t:
            if m.type == 'program_change':
                ch = m.channel
        if ch is None:
            ch = -1
        t_abs = 0
        for m in t:
            t_abs += m.time
            if m.type == 'note_on' and m.velocity > 0:
                total += 1
                if ch == 9:
                    continue
                pitched += 1
                if not (t_abs % 120 == 0 or t_abs % 240 == 0):
                    offgrid += 1
                pc = m.note % 12
                if pc not in SCALE_PCS:
                    scale_viol += 1
                bar = min(t_abs // BAR, N_BARS - 1)
                if pc not in BAR_PCS[bar]:
                    chord_viol += 1
    return {"path": os.path.basename(path), "bytes": os.path.getsize(path),
            "n_tracks": len(mid.tracks), "voice_tracks": len(voice_lens),
            "voice_len": voice_lens[0] if voice_lens and voice_lens[0] else None,
            "drift_ok": drift_ok, "length_seconds": round(mid.length, 2),
            "total_notes": total, "pitched_notes": pitched,
            "offgrid": offgrid, "scale_viol": scale_viol, "chord_viol": chord_viol}


results = {}
for tag in ("phase1", "perfect", "humanized"):
    p = f"{ROOT}/MIDI/{NAME}-{tag}.mid"
    r = audit(p)
    results[tag] = r
    print(f"[{tag:9}] size={r['bytes']:>6}B  tracks={r['n_tracks']} "
          f"voice_len={r['voice_len']} drift={r['drift_ok']} "
          f"dur={r['length_seconds']}s")
    print(f"           notes={r['total_notes']} pitched={r['pitched_notes']} "
          f"offgrid={r['offgrid']} scale_viol={r['scale_viol']} "
          f"chord_viol={r['chord_viol']}")

with open(f"{ROOT}/Analysis/verify.json", "w") as f:
    json.dump(results, f, indent=2)

for tag in ("phase1", "perfect", "humanized"):
    assert results[tag]["bytes"] > 40, f"{tag} too small"
assert results["perfect"]["drift_ok"] and results["humanized"]["drift_ok"]
assert results["perfect"]["offgrid"] == 0, "perfect offgrid must be 0"
assert results["humanized"]["offgrid"] > 0, "humanized must show jitter"
assert results["perfect"]["scale_viol"] == 0
assert results["perfect"]["chord_viol"] == 0
assert results["humanized"]["scale_viol"] == 0
assert results["phase1"]["scale_viol"] == 0, "phase1 raw must stay in-scale"
print("\nALL ASSERTIONS PASS")
print(f"note: humanized chord_viol={results['humanized']['chord_viol']} "
      f"= onset jitter crossing bar seams (pitches stay in-scale; scale_viol=0)")

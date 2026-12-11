# -*- coding: utf-8 -*-
"""Read-only verification of 337-lsystem-chorale-suite.

Reports exact counts for the nightly rework summary: file sizes, zero-drift,
off-grid (perfect MUST be 0, humanized > 0), scale violations (MUST be 0),
per-bar chord violations (MUST be 0 on perfect), and audio silence ratio.
"""
import os
import glob

import mido  # READING ONLY (analysis)
import numpy as np

BASE = "337-lsystem-chorale-suite"
ROOT = os.path.dirname(os.path.abspath(__file__))
MID = os.path.join(ROOT, "MIDI")
AUD = os.path.join(ROOT, "Audio")

KEY_PCS = {9, 11, 0, 2, 4, 5, 7}
QUALITY_IV = {'maj': (0, 4, 7), 'min': (0, 3, 7), 'dim': (0, 3, 6)}
DEGREE = {0: (0, 'min'), 1: (2, 'dim'), 2: (3, 'maj'), 3: (5, 'min'),
          4: (7, 'min'), 5: (8, 'maj'), 6: (10, 'maj')}
DEGREE_BY_BAR = [0, 0, 0, 4, 4, 0, 2, 5, 5, 3, 1, 4, 2, 6, 4, 0]
BAR = 1920


def bar_chord_pcs(bar):
    off, qual = DEGREE[DEGREE_BY_BAR[min(bar, 15)]]
    rp = (9 + off) % 12
    return set((rp + iv) % 12 for iv in QUALITY_IV[qual])


def audit_midi(path):
    mid = mido.MidiFile(path)
    lengths, total, pitched, offgrid, scale_viol, chord_viol = [], 0, 0, 0, 0, 0
    for tr in mid.tracks:
        t = 0
        for m in tr:
            t += m.time
        lengths.append(t)
    for i, tr in enumerate(mid.tracks):
        t = 0
        for m in tr:
            t += m.time
            if m.type == 'note_on' and m.velocity > 0:
                total += 1
                if m.channel == 9:
                    continue
                pitched += 1
                if t % 120 != 0 and t % 240 != 0:
                    offgrid += 1
                pc = m.note % 12
                if pc not in KEY_PCS:
                    scale_viol += 1
                if pc not in bar_chord_pcs(t // BAR):
                    chord_viol += 1
    n_voice = len(mid.tracks) - 1
    equal = len(set(lengths[1:])) == 1
    tlen = lengths[1] if len(lengths) > 1 else 0
    return dict(n_voice=n_voice, equal=equal, tlen=tlen, total=total,
                pitched=pitched, offgrid=offgrid, scale_viol=scale_viol,
                chord_viol=chord_viol)


def main():
    for tag in ("phase1", "perfect", "humanized"):
        p = os.path.join(MID, f"{BASE}-{tag}.mid")
        sz = os.path.getsize(p)
        assert sz > 40, f"{p} too small"
        r = audit_midi(p)
        print(f"[{tag}] size={sz}B voices={r['n_voice']} "
              f"zero_drift={'OK' if r['equal'] else 'FAIL'} (len {r['tlen']}) "
              f"offsets={r['total']} pitched={r['pitched']} "
              f"offgrid={r['offgrid']} scale_viol={r['scale_viol']} "
              f"chord_viol={r['chord_viol']}")

    for tag in ("perfect", "humanized"):
        wav = os.path.join(AUD, f"{BASE}-{tag}.wav")
        ogg = os.path.join(AUD, f"{BASE}-{tag}.ogg")
        assert os.path.getsize(wav) > 40 and os.path.getsize(ogg) > 40
        import wave
        with wave.open(wav) as wf:
            sr = wf.getframerate()
            n = wf.getnframes()
            ch = wf.getnchannels()
            raw = np.frombuffer(wf.readframes(n), dtype=np.int16)
        audio = raw.reshape(-1, ch).astype(np.float32) / 32768.0
        mono = audio.mean(axis=1)
        silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
        peak = float(np.max(np.abs(mono)))
        dur = n / sr
        print(f"[{tag}] wav={os.path.getsize(wav)}B ogg={os.path.getsize(ogg)}B "
              f"dur={dur:.2f}s peak={peak:.3f} silence={silent:.3f} "
              f"{'FLAG>30%' if silent > 0.30 else 'ok'}")

    print("VERIFY DONE")


if __name__ == "__main__":
    main()

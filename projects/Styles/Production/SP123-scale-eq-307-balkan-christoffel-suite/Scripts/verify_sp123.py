# -*- coding: utf-8 -*-
"""Corrected verification for SP-123 ScaleEQ (isolate the key-lock effect).

The first run compared MASTERED output vs RAW dry — the mastering's global
gain reduction dominated the band ratios (all <1). This script re-runs ScaleEQ
(pre-master) on the dry reference and measures the in-key boost / out-key cut
DIFFERENTIAL normalised by the EQ's own global gain, over a full chromatic
probe set, so the key-lock fingerprint is isolated from level.

Verdict: PASS iff in-key fundamental bands are boosted MORE than the overall
level (ratio_in > global_gain_ratio) AND in-key > out-key (net key concentration).
"""
import json
import time
from pathlib import Path

import numpy as np

from sound.effects.scale_eq import ScaleEQ, note_freq
from sound.utils.io import read_wav, write_wav

SR = 44100
OUT = Path("/opt/data/repos/musicom/projects/Styles/Production/"
           "SP123-scale-eq-307-balkan-christoffel-suite")
dry_wav = OUT / "dry_full_mix_sp001_reference.wav"

ROOT_MIDI = 62
SCALE = "dorian"
BOOST_DB, CUT_DB, Q = 4.0, -4.0, 30.0
MIDI_LO, MIDI_HI = 36, 96

# absolute in-key pcs for D dorian: D E F G A B C
IN_KEY_PCS = {2, 4, 5, 7, 9, 11, 0}

audio, sr = read_wav(str(dry_wav))
audio = np.asarray(audio, dtype=np.float64)
dry_mono = 0.5 * (audio[:, 0] + audio[:, 1])

t0 = time.time()
eq = ScaleEQ(sample_rate=SR)
wet = eq.process(audio, root=ROOT_MIDI, scale=SCALE, boost_db=BOOST_DB,
                 cut_db=CUT_DB, q=Q, midi_lo=MIDI_LO, midi_hi=MIDI_HI,
                 low_shelf_mid_db=2.0, high_shelf_side_db=1.5)
wet_mono = 0.5 * (np.asarray(wet)[:, 0] + np.asarray(wet)[:, 1])
wet_pre = OUT / "premaster_sp123_scale_eq.wav"
write_wav(str(wet_pre), np.asarray(wet, dtype=np.float32), SR, normalize=False)
print("ScaleEQ (pre-master) done in %.1f s; peak dry %.3f -> wet %.3f"
      % (time.time() - t0, float(np.max(np.abs(dry_mono))),
         float(np.max(np.abs(wet_mono)))), flush=True)


def band_energy(sig, midi):
    f = note_freq(midi)
    w0 = 2.0 * np.pi * f / SR
    alpha = np.sin(w0) / (2.0 * 15.0)
    cw = np.cos(w0)
    b0, b1, b2 = alpha, 0.0, -alpha
    a0, a1, a2 = 1.0 + alpha, -2.0 * cw, 1.0 - alpha
    s1 = s2 = 0.0
    out = np.empty_like(sig)
    for i in range(len(sig)):
        xi = sig[i]
        yi = (b0 * xi + s1) / a0
        s1 = b1 * xi - a1 * yi + s2
        s2 = b2 * xi - a2 * yi
        out[i] = yi
    return float(np.sqrt(np.mean(out ** 2)))


# chromatic probe D3 (50) .. D5 (74) = 25 semitones, classify in/out key
probes = range(50, 75)
rows = {}
sum_in_dry = sum_in_wet = sum_out_dry = sum_out_wet = 0.0
for m in probes:
    d = band_energy(dry_mono, m)
    w = band_energy(wet_mono, m)
    in_key = (m % 12) in IN_KEY_PCS
    rows[m] = {"pc": m % 12, "in_key": in_key,
               "dry": round(d, 5), "wet": round(w, 5),
               "ratio": round(w / (d + 1e-9), 3)}
    if in_key:
        sum_in_dry += d ** 2; sum_in_wet += w ** 2
    else:
        sum_out_dry += d ** 2; sum_out_wet += w ** 2

global_gain = float(np.sqrt(np.mean(wet_mono ** 2)) / (np.sqrt(np.mean(dry_mono ** 2)) + 1e-9))

in_ratio = [rows[m]["ratio"] for m in probes if (m % 12) in IN_KEY_PCS]
out_ratio = [rows[m]["ratio"] for m in probes if (m % 12) not in IN_KEY_PCS]
mean_in = float(np.mean(in_ratio))
mean_out = float(np.mean(out_ratio))

frac_in_dry = sum_in_dry / (sum_in_dry + sum_out_dry + 1e-9)
frac_in_wet = sum_in_wet / (sum_in_wet + sum_out_wet + 1e-9)

verdict = "PASS" if (mean_in > mean_out and mean_in > global_gain) else "FAIL"

print("global gain (EQ alone): %.3f" % global_gain, flush=True)
print("in-key  mean band ratio: %.3f (n=%d)" % (mean_in, len(in_ratio)), flush=True)
print("out-key mean band ratio: %.3f (n=%d)" % (mean_out, len(out_ratio)), flush=True)
print("in-key energy fraction: dry %.4f -> wet %.4f" % (frac_in_dry, frac_in_wet), flush=True)
print("KEY-LOCK VERDICT: %s" % verdict, flush=True)

out_json = {
    "global_gain_eq_alone": round(global_gain, 4),
    "mean_in_key_band_ratio": round(mean_in, 4),
    "mean_out_key_band_ratio": round(mean_out, 4),
    "in_key_energy_fraction_dry": round(frac_in_dry, 4),
    "in_key_energy_fraction_wet": round(frac_in_wet, 4),
    "christom_probe_rows": rows,
    "peak_dry": float(np.max(np.abs(dry_mono))),
    "peak_wet_premaster": float(np.max(np.abs(wet_mono))),
    "key_lock_verdict": verdict,
}
(OUT / "Analysis" / "key_lock_verify.json").write_text(json.dumps(out_json, indent=2))
print("WROTE Analysis/key_lock_verify.json")

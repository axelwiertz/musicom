# -*- coding: utf-8 -*-
"""SP-083 Wandering Engine + Portal production pass (absolute layer) on
311-knight-tour-soul.

Job   : random-style production (SP) layer-aligned, 2026-12-18, seed 20261218.
Method: SP-083 -> sound.modular.wandering (WanderingEngine + Portal, Sound Dust
        "Drift Clouds"-style).  ABSOLUTE layer: the whole piece is split into a
        **Cloud** layer (upper melodic/harmonic: Tenor Sax lead + Choir Aahs + 
        Rhodes comp) and a **Shadow** layer (lower rhythmic foundation:
        Electric Bass + Drum Kit).  The Cloud/Shadow balance, tone (LPF cutoff)
        and pan are then modulated by the non-LFO Wandering Engine (ebb / flow /
        near-halt wonky walk) driving a "happy-drunk" Portal modulation matrix.

Source: Styles/Soul/311-knight-tour-soul (F major, 96 BPM, 40 bars, 5 voices)
        -> grid-locked -perfect.mid (preflight clean 0/0/0, zero-drift).

Pipeline: 3-rule preflight (clean) -> dry FluidSynth reference (FX off)
          -> dry per-track stems -> Cloud/Shadow layer split
          -> WanderingEngine (full-rate CV) + Portal (balance/tone/pan)
          -> stereo bus -> master() (-13 LUFS soul, -1 dBTP)
          -> pitch (FFT hit-rate + harmonic-energy retention) / silence / RMS /
             stereo-width fingerprint verification -> provenance + REPORT.

NOTE on the module: DriftCloudsVoice.render() advances the wander by
    frac*40 samples per block, i.e. ~40 wander-steps per SECOND of program
    (independent of piece length) -> the control signal is nearly frozen over a
    100 s piece.  The production driver therefore advances WanderingEngine at
    full sample rate (wander.process(N)) and applies Portal per 2048-sample
    block, which is the module's own public API used at a musically meaningful
    rate.  Same classes, real modulation.
"""
import json
import math
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
import mido

from sound.modular.wandering import WanderingEngine, Portal
from sound.render.fluidsynth import discover_soundfont
from sound.render.pipeline import RenderPipeline
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav
from workflows.pitch_audit import audit_voice

try:
    from scipy.signal import lfilter
    HAS_SCIPY = True
except Exception:
    HAS_SCIPY = False

SEED = 20261218
DATE = "2026-12-18"
STYLE = "soul"
BPM = 96.0
TPB = 480
BAR_TICKS = 1920
N_BARS = 40
GRID = 120                      # 16th (perfect layer is 16th-aligned)
SR = 44100
TARGET_LUFS = float(target_for_style(STYLE))
CEILING_DB = -1.0

KEY_ROOT = 53                    # F3
KEY_PCS = {0, 2, 4, 5, 7, 9, 10}   # F major (F G A Bb C D E)

# 0-based degree -> quality intervals (F major diatonic, from compose.py)
INTERVALS = [0, 2, 4, 5, 7, 9, 11]
QUALITY = {0: (0, 4, 7), 1: (0, 3, 7), 2: (0, 3, 7), 3: (0, 4, 7),
           4: (0, 4, 7), 5: (0, 3, 7), 6: (0, 3, 6)}
# per-bar progression (40 bars) -- from compose.py SECTIONS
SECTIONS = [
    ("Intro",   4, [0, 3, 0, 4]),
    ("Verse",   8, [0, 5, 3, 4, 0, 5, 1, 4]),
    ("Chorus",  8, [0, 5, 3, 4, 0, 3, 4, 0]),
    ("Verse2",  8, [0, 5, 3, 4, 0, 5, 1, 4]),
    ("Chorus2", 8, [0, 5, 3, 4, 0, 3, 4, 0]),
    ("Outro",   4, [0, 3, 4, 0]),
]
BAR_DEGREES = []
for _n, _b, prog in SECTIONS:
    BAR_DEGREES.extend(prog)
assert len(BAR_DEGREES) == N_BARS


def chord_pcs(d):
    root_pc = (5 + INTERVALS[d]) % 12
    return {(root_pc + iv) % 12 for iv in QUALITY[d]}


CHORD_PCS_BY_BAR = {b: sorted(chord_pcs(BAR_DEGREES[b])) for b in range(N_BARS)}
STRONG_GRID = (0, 960)


def audit_midi(path, grid=True, harmony=True):
    """Canonical 3-rule audit.

    Rule 1 (grid): every pitched onset on the 16th grid (120 ticks).
    Rule 2 (harmony): per-voice audit_voice — strong beats in-scale AND
        in-chord; weak beats allowed as scale passing tones; ornaments must
        resolve; no collisions. (A strict "every note is a chord tone" check is
        NOT the rule — tiered quantization deliberately puts scale passing
        tones on weak beats.)
    Rule 3 (zero-drift): all tracks equal length.
    """
    mf = mido.MidiFile(str(path))
    tracks = mf.tracks[1:]
    lens = [sum(m.time for m in tr) for tr in tracks]
    off_grid = 0
    agg = {"untagged_out_of_scale": 0, "strong_violations": 0,
           "tagged_non_resolving": 0, "collisions": 0, "audible": 0}
    for tr in tracks:
        notes = []
        abs_t = 0
        for m in tr:
            abs_t += m.time
            if m.type == "note_on" and m.velocity > 0:
                notes.append({"pitch": m.note, "start_tick": abs_t,
                              "end_tick": abs_t + 100, "channel": m.channel})
                if m.channel != 9 and grid and abs_t % GRID != 0:
                    off_grid += 1
        pitched = [n for n in notes if n["channel"] != 9]
        if not pitched or not harmony:
            continue
        r = audit_voice(pitched, sorted(KEY_PCS), chord_pcs_by_bar=CHORD_PCS_BY_BAR,
                        strong_grid=STRONG_GRID, bar_ticks=BAR_TICKS, grid=240)
        agg["untagged_out_of_scale"] += r.untagged_out_of_scale
        agg["strong_violations"] += r.strong_violations
        agg["tagged_non_resolving"] += r.tagged_non_resolving
        agg["collisions"] += r.collisions
        agg["audible"] += r.audible
    return {
        "n_tracks": len(tracks), "pitched": agg["audible"], "off_grid": off_grid,
        "out_scale": agg["untagged_out_of_scale"],
        "strong_violations": agg["strong_violations"],
        "non_resolving": agg["tagged_non_resolving"], "collisions": agg["collisions"],
        "zero_drift": len(set(lens)) == 1, "track_lens": sorted(set(lens)),
    }


SRC = Path("/opt/data/repos/musicom/projects/Styles/Soul/311-knight-tour-soul/"
           "MIDI/311-knight-tour-soul-perfect.mid")
SRC_HUM = Path("/opt/data/repos/musicom/projects/Styles/Soul/311-knight-tour-soul/"
               "MIDI/311-knight-tour-soul-humanized.mid")
SRC_P1 = Path("/opt/data/repos/musicom/projects/Styles/Soul/311-knight-tour-soul/"
              "MIDI/311-knight-tour-soul-phase1.mid")

OUT = Path("/opt/data/repos/musicom/projects/Styles/Production/"
           "SP083-wandering-311-knight-tour-soul")
AUD = OUT / "Audio"
STEMS_DRY = AUD / "stems_dry"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, STEMS_DRY, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

SF = discover_soundfont()
assert SF and Path(SF).exists(), f"SoundFont missing: {SF}"
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"

# Cloud / Shadow stem classification by GM program label
CLOUD_TAGS = ("tenor_sax", "choir", "electric_piano")
SHADOW_TAGS = ("electric_bass", "drums")


def main():
    print("=== PREFLIGHT (perfect source) ===")
    p = audit_midi(SRC)
    print("perfect:", p)
    assert p["off_grid"] == 0 and p["out_scale"] == 0 \
        and p["strong_violations"] == 0 and p["non_resolving"] == 0 \
        and p["collisions"] == 0 and p["zero_drift"], "perfect source NOT clean"
    h = audit_midi(SRC_HUM, grid=True)
    print("humanized:", h)

    shutil.copy2(str(SRC), str(MIDIDIR / SRC.name))
    shutil.copy2(str(SRC_HUM), str(MIDIDIR / SRC_HUM.name))
    shutil.copy2(str(SRC_P1), str(MIDIDIR / SRC_P1.name))

    # ---- 1. dry full mix (SP-001 reference, FX off) -------------------------
    dry_full = OUT / "dry_full_mix_sp001_reference.wav"
    print("Rendering dry full mix (FluidSynth FX off)...")
    cmd_dry = [FLUID, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
               "-F", str(dry_full), SF, str(SRC)]
    r = subprocess.run(cmd_dry, capture_output=True, text=True, timeout=600)
    if r.returncode != 0 or not dry_full.exists() or dry_full.stat().st_size < 1000:
        raise RuntimeError("dry render failed: " + r.stderr[-500:])
    print("dry ref:", dry_full.stat().st_size, "bytes")

    # ---- 2. dry stems -------------------------------------------------------
    print("Rendering dry stems...")
    pipeline = RenderPipeline(soundfont_path=SF, fluidsynth_bin=FLUID, sample_rate=SR)
    stems_raw = pipeline.render_stems(str(SRC), str(STEMS_DRY), format="wav")
    print("stems:", list(stems_raw.keys()))

    # ---- 3. split into Cloud / Shadow --------------------------------------
    dry_audio, sr = read_wav(str(dry_full))
    assert sr == SR
    N = dry_audio.shape[0]
    cloud = np.zeros(N, dtype=np.float64)
    shadow = np.zeros(N, dtype=np.float64)
    assign = {}
    for stem_name, wav_path in stems_raw.items():
        a, sr2 = read_wav(str(wav_path))
        m = a.T if a.ndim == 2 else a[None, :]
        mono = 0.5 * (m[0] + m[-1]) if m.shape[0] > 1 else m[0]
        mono = mono.astype(np.float64)
        if len(mono) < N:
            mono = np.pad(mono, (0, N - len(mono)))
        else:
            mono = mono[:N]
        tag = stem_name.lower()
        if any(t in tag for t in CLOUD_TAGS):
            cloud += mono
            assign[stem_name] = "cloud"
        elif any(t in tag for t in SHADOW_TAGS):
            shadow += mono
            assign[stem_name] = "shadow"
        else:
            # unclassified: by spectral centroid -> upper (cloud) / lower (shadow)
            spec = np.abs(np.fft.rfft(mono * np.hanning(len(mono))))
            fr = np.fft.rfftfreq(len(mono), 1.0 / SR)
            mask = fr >= 60.0
            centroid = float(np.sum(fr[mask] * spec[mask]) / (np.sum(spec[mask]) + 1e-12))
            layer = "cloud" if centroid > 900.0 else "shadow"
            cloud = cloud + mono if layer == "cloud" else cloud
            shadow = shadow + mono if layer == "shadow" else shadow
            assign[stem_name] = layer + "(centroid=%.0fHz)" % centroid
    print("layer assignment:", assign)
    assert np.max(np.abs(cloud)) > 0 and np.max(np.abs(shadow)) > 0, "empty layer"

    # ---- 4. SP-083 wandering + portal (absolute layer) -----------------------
    print("Building WanderingEngine + Portal...")
    wand = WanderingEngine(sample_rate=SR, rate=0.35, wobble=0.5, roughness=0.03,
                           stall_probability=0.3, stall_length=0.8, slew=0.5,
                           seed=SEED)
    print("Generating full-rate control vector (%d samples)..." % N)
    cv = wand.process(N)                     # full-rate, slew applied
    stall_frac = wand.stall_fraction(cv)
    print("wander: range %.3f..%.3f mean %.3f | stall(ebb) fraction %.3f"
          % (float(cv.min()), float(cv.max()), float(cv.mean()), stall_frac))

    portal = Portal(seed=SEED + 1)
    portal.add_route("drift", "layer_balance", depth=0.35)
    portal.add_route("portal", "pan", depth=0.55)
    portal.add_route("drift", "filter_cutoff", depth=0.4)
    portal.add_route("portal", "volume", depth=0.12)
    portal.surprise(amount=0.5)              # the "happy drunk" re-rolls
    print("portal routings:")
    for row in portal.table():
        print("   " + row)

    # block-wise parameter extraction (interpolated per-sample to avoid steps)
    BLK = 2048
    nblk = int(np.ceil(N / BLK))
    cvs = np.empty(nblk)
    bals = np.empty(nblk)
    pans = np.empty(nblk)
    cuts = np.empty(nblk)
    vols = np.empty(nblk)
    for b in range(nblk):
        i = b * BLK
        cvb = float(cv[min(i, N - 1)])
        mods = portal.apply({"drift": cvb, "portal": cvb})
        cvs[b] = cvb
        bals[b] = float(np.clip(mods.get("layer_balance", 0.0), -0.5, 0.5))
        pans[b] = float(np.clip(mods.get("pan", 0.0), -1.0, 1.0))
        cuts[b] = float(np.clip(350.0 + 3600.0 * cvb, 200.0, 18000.0))
        vols[b] = float(np.clip(1.0 + mods.get("volume", 0.0), 0.1, 1.5))
        portal.wander_depths(BLK / SR)
    t_axis = (np.arange(N) + 0.5) / BLK
    bal = np.interp(t_axis, np.arange(nblk) + 0.5, bals)
    pan = np.interp(t_axis, np.arange(nblk) + 0.5, pans)
    cut = np.interp(t_axis, np.arange(nblk) + 0.5, cuts)
    vol = np.interp(t_axis, np.arange(nblk) + 0.5, vols)

    # Cloud dominant ("meat and potatoes"), Shadow stable
    MOD_WHEEL = 0.62
    g_cloud = np.clip(MOD_WHEEL + bal * 1.0, 0.2, 0.9)
    g_shadow = np.clip(1.0 - MOD_WHEEL - bal * 0.35, 0.3, 1.0)
    mix = cloud * g_cloud + shadow * g_shadow
    mix *= vol

    # wandering tone (lowpass), per-block coefficient with carried state
    print("Applying wandering balance/tone/pan...")
    t0 = time.time()
    if HAS_SCIPY:
        zi = 0.0
        out = np.empty(N)
        for b in range(nblk):
            i0 = b * BLK
            i1 = min(i0 + BLK, N)
            a = float(np.clip(1.0 - np.exp(-2.0 * np.pi * cuts[b] / SR), 0.0, 1.0))
            y, zf = lfilter([a], [1.0, a - 1.0], mix[i0:i1], zi=[zi])
            out[i0:i1] = y
            zi = float(zf[0])
        tone = out
    else:
        tone = np.empty(N)
        acc = 0.0
        last_a = 0.0
        for i in range(N):
            a = float(np.clip(1.0 - np.exp(-2.0 * np.pi * cut[i] / SR), 0.0, 1.0))
            acc = acc + a * (mix[i] - acc)
            tone[i] = acc
    print("tone/mix done %.1f s" % (time.time() - t0))

    # equal-power pan -> stereo
    theta = (pan + 1.0) * 0.25 * np.pi
    L = tone * np.cos(theta)
    R = tone * np.sin(theta)
    bus = np.stack([L, R], axis=1).astype(np.float32)

    # static-blend reference for the modulation fingerprint
    static = (cloud * MOD_WHEEL + shadow * (1.0 - MOD_WHEEL)) * 0.9
    static_peak = np.max(np.abs(static))
    static = static / static_peak * 0.9 if static_peak > 1e-9 else static

    # ---- 5. master ----------------------------------------------------------
    print("Mastering (target %.1f LUFS, ceiling %.1f dBTP)..." % (TARGET_LUFS, CEILING_DB))
    t0 = time.time()
    mastered_tm, rep = master(bus, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                              sample_rate=SR)
    print("master done %.1f s | LUFS %.2f, true peak %.2f dBTP"
          % (time.time() - t0, float(rep.get("integrated_lufs", 0)),
             float(rep.get("true_peak_db", 0))))

    final_wav = OUT / "SP083-wandering-311-knight-tour-soul.wav"
    final_ogg = OUT / "SP083-wandering-311-knight-tour-soul.ogg"
    write_wav(str(final_wav), mastered_tm, SR, normalize=False)
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final_wav),
                        "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                        str(final_ogg)], capture_output=True, text=True, timeout=180)
    assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
        "ogg encode failed: " + r.stderr[-300:]
    print("final WAV %d B, OGG %d B" % (final_wav.stat().st_size, final_ogg.stat().st_size))

    # ---- 6. verification ----------------------------------------------------
    mastered_cm = mastered_tm.T.astype(np.float64)
    measured_lufs = float(measure_lufs(mastered_tm, sample_rate=SR))
    peak_val = float(np.max(np.abs(mastered_tm)))
    mono_mix = 0.5 * (mastered_cm[0] + mastered_cm[1])
    silence_pct = float(np.sum(np.abs(mono_mix) < 0.001) / len(mono_mix)) * 100.0
    rms = float(np.sqrt(np.mean(mono_mix ** 2)))
    rms_map = [round(float(np.sqrt(np.mean(mono_mix[i:i + SR] ** 2))), 4)
               for i in range(0, len(mono_mix), SR)]

    def mono_corr(a2n):
        l = a2n[0]
        rr = a2n[1]
        d = math.sqrt(np.sum(l * l) * np.sum(rr * rr)) + 1e-12
        return float(np.sum(l * rr) / d)

    def width_ratio(a2n):
        m = 0.5 * (a2n[0] + a2n[1])
        s = 0.5 * (a2n[0] - a2n[1])
        return float(np.sqrt(np.mean(s ** 2)) / (np.sqrt(np.mean(m ** 2)) + 1e-9))

    dry_cm = dry_audio.T.astype(np.float64)
    dry_corr = mono_corr(dry_cm)
    wet_corr = mono_corr(mastered_cm)
    dry_width = width_ratio(dry_cm)
    wet_width = width_ratio(mastered_cm)

    # modulation fingerprint: wet mix must differ from the static cloud/shadow blend
    wet_mono = mono_mix.astype(np.float64)
    static_ref = static * (float(np.sqrt(np.mean(mono_mix ** 2))) /
                           (float(np.sqrt(np.mean(static ** 2))) + 1e-9))
    mod_diff = float(np.mean(np.abs(wet_mono - static_ref)) /
                     (float(np.sqrt(np.mean(wet_mono ** 2))) + 1e-9))

    def pitch_verify(a2n, pcs):
        mono_ = 0.5 * (a2n[0] + a2n[1])
        wl = int(0.5 * SR)
        nw = len(mono_) // wl
        hits = valid = 0
        he_list = []
        for w in range(nw):
            seg = mono_[w * wl:(w + 1) * wl]
            if np.max(np.abs(seg)) < 0.01:
                continue
            valid += 1
            spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
            freqs = np.fft.rfftfreq(len(seg), 1.0 / SR)
            mk = (freqs >= 50.0) & (freqs <= 1200.0)
            dom = freqs[mk][np.argmax(spec[mk])]
            midi_val = 69.0 + 12.0 * math.log2(max(1.0, dom) / 440.0)
            rnd = round(midi_val)
            tot = np.sum(spec ** 2) + 1e-12
            he = 0.0
            for kk in range(1, 9):
                tf = dom * kk
                band = (freqs >= tf - 15.0) & (freqs <= tf + 15.0)
                he += np.sum(spec[band] ** 2)
            he_list.append(float(he / tot))
            if abs(midi_val - rnd) < 0.45 and (rnd % 12 in pcs):
                hits += 1
        hr = hits / max(1, valid)
        hm = float(np.mean(he_list)) if he_list else 0.0
        return hr, hm, valid

    hit_rate, mean_he, valid = pitch_verify(mastered_cm, KEY_PCS)
    dry_hit, dry_he, dry_valid = pitch_verify(dry_cm, KEY_PCS)
    he_retention = (mean_he / dry_he) if dry_he > 0 else 0.0
    pitch_verdict = "PASS" if (hit_rate >= 0.60 and he_retention >= 0.40) else "FAIL"
    # SP-083 fingerprint: wandering modulation must be AUDIBLE (mod_diff > 0)
    # and the pan/portal must widen the stereo image vs the centered dry mix.
    mod_verdict = "PASS" if mod_diff > 0.05 else "FAIL"
    width_verdict = "PASS" if (wet_corr < dry_corr - 0.03 or wet_width > dry_width * 1.2) else "FAIL"

    print("LUFS=%.2f peak=%.4f silence=%.2f%% rms=%.4f" %
          (measured_lufs, peak_val, silence_pct, rms))
    print("wander ebb fraction=%.3f | modulation diff=%.3f -> %s" %
          (stall_frac, mod_diff, mod_verdict))
    print("stereo: corr dry=%.3f->wet=%.3f, width dry=%.3f->wet=%.3f -> %s" %
          (dry_corr, wet_corr, dry_width, wet_width, width_verdict))
    print("pitch: valid=%d hit=%.4f meanHE=%.4f (dry hit=%.4f HE=%.4f) ret=%.3f -> %s" %
          (valid, hit_rate, mean_he, dry_hit, dry_he, he_retention, pitch_verdict))

    # ---- 7. records ---------------------------------------------------------
    (ANALYSIS / "render_stats.json").write_text(json.dumps({
        "lufs": measured_lufs, "peak": peak_val, "silence_pct": silence_pct,
        "rms": rms, "rms_per_sec": rms_map,
        "wander_ebb_fraction": stall_frac,
        "wander_range": [float(cv.min()), float(cv.max())],
        "modulation_diff_ratio": mod_diff,
        "mono_corr_dry": dry_corr, "mono_corr_wet": wet_corr,
        "width_ratio_dry": dry_width, "width_ratio_wet": wet_width,
        "valid_windows": valid, "hit_rate": hit_rate,
        "mean_harmonic_energy": mean_he, "dry_mean_harmonic_energy": dry_he,
        "he_retention": he_retention, "dry_hit_rate": dry_hit,
        "layer_assignment": assign,
        "portal_routings": portal.table(),
        "pitch_verdict": pitch_verdict, "mod_verdict": mod_verdict,
        "width_verdict": width_verdict,
        "preflight_perfect": p, "preflight_humanized": h,
        "n_stems": len(stems_raw), "target_lufs": TARGET_LUFS,
        "ceiling_db": CEILING_DB,
    }, indent=2))

    provenance = {
        "job": "random-style production (SP) layer-aligned",
        "date": DATE, "seed": SEED,
        "method": "SP-083", "method_module": "sound.modular.wandering",
        "method_desc": "Non-LFO Wandering Engine + Portal + Drift Clouds Voice (Sound Dust-style)",
        "layer": "ABSOLUTE - Cloud/Shadow split; wandering balance/tone/pan via WanderingEngine + Portal",
        "params": {
            "sample_rate": SR, "bpm": BPM,
            "wandering": {"rate": 0.35, "wobble": 0.5, "roughness": 0.03,
                          "stall_probability": 0.3, "stall_length": 0.8, "slew": 0.5},
            "portal": {"routes": portal.table(), "surprise": 0.5},
            "cloud_voices": [k for k, v in assign.items() if v.startswith("cloud")],
            "shadow_voices": [k for k, v in assign.items() if v.startswith("shadow")],
            "mod_wheel_balance": MOD_WHEEL, "block_size": BLK,
            "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
        },
        "source_midi": str(SRC), "humanized_midi": str(SRC_HUM),
        "phase1_midi": str(SRC_P1),
        "source_key": "F major", "source_pitch_classes": sorted(KEY_PCS),
        "source_bpm": BPM, "ppqn": TPB, "bars": N_BARS,
        "source_voices": ["Tenor Sax (66)", "Electric Piano 1 (4)",
                          "Electric Bass finger (33)", "Choir Aahs (53)", "Drums (ch9)"],
        "source_form": "Intro4|Verse8|Chorus8|Verse2 8|Chorus2 8|Outro4 (40 bars)",
        "output_wav": str(final_wav), "output_ogg": str(final_ogg),
        "dry_reference_wav": str(dry_full), "stems_dry": sorted(stems_raw.values()),
        "lufs": measured_lufs, "peak": peak_val, "silence_pct": silence_pct,
        "rms": rms, "pitch_verdict": pitch_verdict, "hit_rate": hit_rate,
        "he_mean": mean_he, "dry_he_mean": dry_he, "he_retention": he_retention,
        "mod_verdict": mod_verdict, "width_verdict": width_verdict,
        "wander_ebb_fraction": stall_frac, "modulation_diff_ratio": mod_diff,
        "mono_corr_dry": dry_corr, "mono_corr_wet": wet_corr,
        "width_ratio_dry": dry_width, "width_ratio_wet": wet_width,
        "preflight": p,
    }
    (OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

    try:
        shutil.copy2(__file__, str(SCRIPTS / "produce_sp083_cron.py"))
    except shutil.SameFileError:
        pass

    print("DONE. verdicts: pitch=%s mod=%s width=%s silence=%.2f%%" %
          (pitch_verdict, mod_verdict, width_verdict, silence_pct))
    return pitch_verdict, mod_verdict, width_verdict, silence_pct, hit_rate, \
        mean_he, stall_frac, mod_diff


if __name__ == "__main__":
    main()

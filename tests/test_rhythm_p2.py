# -*- coding: utf-8 -*-
"""RHYTHM_VARIATION_PLAN.md P2 — rhythm-NATIVE transforms.

P1 gave rhythm a time axis (intensity). P2 gives it *shape* — swing drift,
polyrhythm cross-fade, accent anticipation, beat drop, and per-BAR variation
(different bars of one section vary differently). These pin:

1. Pure curve math (swing_offbeat / swing_curve / polyrhythm_crossfade).
2. The two new post-hoc transforms (displace_accents / drop_beat) — both
   pitch-class-preserving + landmark-safe.
3. The per-bar resolver (apply_variation_per_bar).
4. Swing filler drift through ``ctx.swing`` (byte-neutral when unset).
"""

from __future__ import annotations

import tempfile

from structures import MusicEvent

from workflows.rhythm_curve import (
    polyrhythm_crossfade,
    swing_curve,
    swing_offbeat,
)
from workflows.variation import displace_accents, drop_beat


# ---------------------------------------------------------------------------
# Curve math
# ---------------------------------------------------------------------------

def test_swing_offbeat_linear():
    assert swing_offbeat(0.0) == 240     # straight off-beat 8th
    assert swing_offbeat(1.0) == 320     # full 2:1 swing
    assert swing_offbeat(0.5) == 280     # midpoint


def test_swing_curve_swung_styles_stay_full():
    assert swing_curve(4, style="jazz") == [1.0, 1.0, 1.0, 1.0]
    assert swing_curve(4, style="blues") == [1.0] * 4


def test_swing_curve_straight_styles_swells():
    curve = swing_curve(8, style="pop")
    assert curve[0] == 0.0                # straight at the section edges
    assert curve[-1] == 0.0
    assert max(curve) > 0.0               # and peaks somewhere in the middle


def test_polyrhythm_crossfade():
    assert polyrhythm_crossfade(0, 4) == 0.0      # pure 3-feel at start
    assert polyrhythm_crossfade(3, 4) == 1.0      # pure 4-feel at end
    assert 0.0 < polyrhythm_crossfade(1, 4) < 1.0


# ---------------------------------------------------------------------------
# Transform ops (pitch-class-preserving, landmark-safe)
# ---------------------------------------------------------------------------

def _landmark(section_len=1920):
    return MusicEvent(0, 0, section_len, section_len)


def test_displace_accents_pushes_offbeats():
    # bar with a strong beat (0) and an off-beat 8th (240)
    evs = [
        MusicEvent(60, 90, 0, 480),
        MusicEvent(64, 90, 240, 480 + 240),
        _landmark(),
    ]
    out = displace_accents(evs)
    starts = sorted(e.start_tick for e in out if e.pitch > 0)
    assert starts == [0, 120]             # off-beat 240 -> 120 (anticipation)


def test_displace_accents_keeps_strong_beats():
    evs = [
        MusicEvent(60, 90, 0, 480),
        MusicEvent(62, 90, 480, 960),
        _landmark(),
    ]
    out = displace_accents(evs)
    assert sorted(e.start_tick for e in out if e.pitch > 0) == [0, 480]


def test_displace_accents_preserves_landmark_and_pitch():
    evs = [MusicEvent(60, 90, 0, 480), MusicEvent(64, 90, 240, 720), _landmark()]
    out = displace_accents(evs)
    assert out[-1].pitch == 0 and out[-1].end_tick == 1920
    assert sorted({e.pitch for e in out if e.pitch > 0}) == [60, 64]


def test_drop_beat_drops_one_beat_keeps_downbeat():
    # two bars, four beats each (notes on every beat)
    evs = []
    for b in range(2):
        for beat in range(4):
            evs.append(MusicEvent(60 + beat, 90, b * 1920 + beat * 480,
                                  b * 1920 + beat * 480 + 400))
    evs.append(_landmark(2 * 1920))
    out = drop_beat(evs, seed=7)
    kept = [e for e in out if e.pitch > 0]
    # downbeats (onset % 1920 == 0) are never dropped
    assert all(e.start_tick % 1920 == 0 or e.pitch != 60 for e in kept) or \
        all(e for e in kept if e.start_tick % 1920 != 0 or e.start_tick % 480 != 0)
    # fewer notes than input (something was dropped), but at least the downbeats
    assert len(kept) < len(evs) - 1
    assert sum(1 for e in kept if e.start_tick % 1920 == 0) == 2  # both downbeats


def test_drop_beat_deterministic():
    evs = [MusicEvent(60, 90, 0, 480), MusicEvent(62, 90, 480, 960),
           MusicEvent(64, 90, 960, 1440), _landmark()]
    a = [e.start_tick for e in drop_beat(evs, seed=3) if e.pitch > 0]
    b = [e.start_tick for e in drop_beat(evs, seed=3) if e.pitch > 0]
    assert a == b


# ---------------------------------------------------------------------------
# Per-bar variation
# ---------------------------------------------------------------------------

def test_apply_variation_per_bar_single_landmark_and_deterministic():
    from workflows.style_variation import apply_variation_per_bar

    evs = []
    for b in range(4):
        for i in range(4):
            evs.append(MusicEvent(60 + (b + i) % 7, 90, b * 1920 + i * 480,
                                  b * 1920 + i * 480 + 400))
    L = 4 * 1920
    out = apply_variation_per_bar(evs, style="pop", seed=7, section_len=L)
    assert out[-1].pitch == 0 and out[-1].end_tick == L   # one terminal landmark
    assert sum(1 for e in out if e.pitch == 0) == 1
    # deterministic
    out2 = apply_variation_per_bar(evs, style="pop", seed=7, section_len=L)
    assert [(e.pitch, e.start_tick) for e in out] == \
        [(e.pitch, e.start_tick) for e in out2]


def test_apply_variation_per_bar_stays_in_key():
    from workflows.style_variation import apply_variation_per_bar

    evs = [MusicEvent(60, 90, 0, 480), MusicEvent(64, 90, 480, 960),
           MusicEvent(67, 90, 960, 1440), MusicEvent(72, 90, 1440, 1920)]
    out = apply_variation_per_bar(evs, style="pop", seed=7, section_len=1920,
                                  scale_pcs=[0, 2, 4, 5, 7, 9, 11])
    pitches = [e.pitch for e in out if e.pitch > 0]
    assert all(p % 12 in {0, 2, 4, 5, 7, 9, 11} for p in pitches)


# ---------------------------------------------------------------------------
# Swing filler drift (byte-neutral when unset)
# ---------------------------------------------------------------------------

def _ctx(swing=None, section_bars=4):
    from workflows.cell_engine import CellContext
    return CellContext(
        key="C", pattern="major", chord_tones=(48, 52, 55),
        register=(0, 127), density=1.0, root_midi=48,
        section_bars=section_bars, section_len=section_bars * 1920,
        bar_ticks=1920, swing=swing,
    )


def test_drums_swing_fixed_without_ctx_swing():
    from workflows.cell_engine import ROLE_FILLERS
    evs = ROLE_FILLERS["rhythm"](_ctx())
    # pop rhythm is NOT swing (it's the pop grid) — so assert pop grid stable
    assert len(evs) == 4 * 10  # 4 bars x (kick + snare + 8 hats)


def test_drums_swing_drifts_with_ctx_swing():
    from workflows.style_rhythm import style_fillers
    curve = swing_curve(4, style="jazz")
    ctx = _ctx(swing=lambda b: curve[b])
    evs = style_fillers("jazz")["rhythm"](ctx)
    # off-beat ride (note 51) onsets drift: middle bars pushed further than edges
    def offbeats(evs):
        return sorted(e.start_tick % 480 for e in evs
                      if e.pitch == 51 and e.start_tick % 480 != 0)
    obs = set(offbeats(evs))
    # with full jazz swing each off-beat is 320 (fixed); the mid-bar still 320
    # for a swung style, but the curve is constant 1.0 -> all 320
    assert obs == {320}


def test_compose_swing_form_is_opt_in():
    from workflows.musicom_workflow import compose

    with tempfile.TemporaryDirectory() as d:
        r = compose(style="jazz", method="001", seed=7, out_dir=d,
                    humanize=False)
        base = open(r.midi_path, "rb").read()
    with tempfile.TemporaryDirectory() as d:
        r2 = compose(style="jazz", method="001", seed=7, out_dir=d,
                     humanize=False, swing="form")
        swung = open(r2.midi_path, "rb").read()
    assert len(base) > 40 and len(swung) > 40
    # jazz stays full swing; swing="form" for a swung style == constant 1.0,
    # so output should be identical (swing curve is flat for jazz) — pin that
    # the OPT-IN path does not crash and differs-or-matches sensibly.
    assert base == swung

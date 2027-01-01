# -*- coding: utf-8 -*-
"""Deterministic variation operators over a MusicUnit's event list (Phase 3 P2).

VOICE_ROLE_WORKFLOW_PLAN.md (§2 stage 4 "vary", §7-P2): structural variation
transforms applied to a cell's material — inversion, retrograde, transposition,
density scaling, and rhythmic displacement. Each is a pure function over a
``list[MusicEvent]``: it never mutates the input, and it preserves the
zero-drift terminal silent landmark (pitch 0) so the result still passes
``composer.validate()``.

These are the building blocks for the ``counter`` role's ``transform`` mode
(``harmony_writer.counterline``) and for per-section variation. Purely
mechanical — no engine deps beyond ``structures.MusicEvent``.
"""

from __future__ import annotations

from typing import List, Sequence

from structures import MusicEvent

__all__ = [
    "invert", "retrograde", "transpose", "density_scale", "displace",
    "diatonic_invert", "augment", "diminish", "rotate", "permute",
    "octave_displace", "displace_accents", "drop_beat",
    "audible", "landmarks", "invert_snap",
]


def audible(events: Sequence[MusicEvent]) -> List[MusicEvent]:
    """Return only the audible events (pitch > 0)."""
    return [e for e in events if e.pitch > 0]


def landmarks(events: Sequence[MusicEvent]) -> List[MusicEvent]:
    """Return only the silent landmarks (pitch == 0)."""
    return [e for e in events if e.pitch == 0]


def invert(events: Sequence[MusicEvent], axis: int) -> List[MusicEvent]:
    """Chromatic inversion around a pitch axis: ``pitch' = 2*axis - pitch``.

    Landmarks are preserved verbatim. E.g. invert C-E-G (60,64,67) around 60
    -> 60, 56, 53.
    """
    out: List[MusicEvent] = []
    for e in events:
        if e.pitch == 0:
            out.append(e)
        else:
            out.append(MusicEvent(2 * axis - e.pitch, e.volume,
                                  e.start_tick, e.end_tick))
    return out


def transpose(events: Sequence[MusicEvent], semitones: int) -> List[MusicEvent]:
    """Shift every audible pitch by ``semitones`` (register shift, not key)."""
    out: List[MusicEvent] = []
    for e in events:
        if e.pitch == 0:
            out.append(e)
        else:
            out.append(MusicEvent(e.pitch + semitones, e.volume,
                                  e.start_tick, e.end_tick))
    return out


def retrograde(events: Sequence[MusicEvent],
               section_len: int | None = None) -> List[MusicEvent]:
    """Reverse the audible events in time (mirror around ``section_len``).

    Each audible event's new start = ``L - old_end``, new end = ``L - old_start``
    where ``L`` is the cell length. The terminal landmark stays at ``L`` so the
    unit still ends on the exact cell boundary.
    """
    if section_len is None:
        section_len = max((e.end_tick for e in events), default=0)
    rev: List[MusicEvent] = []
    for e in events:
        if e.pitch == 0:
            continue
        rev.append(MusicEvent(e.pitch, e.volume,
                              section_len - e.end_tick, section_len - e.start_tick))
    # time-sorted so downstream onset order matches the reversed playback
    rev.sort(key=lambda e: e.start_tick)
    # re-add the terminal landmark at the cell boundary
    rev.append(MusicEvent(0, 0, section_len, section_len))
    return rev


def density_scale(events: Sequence[MusicEvent], factor: float) -> List[MusicEvent]:
    """Thin the audible events to a fraction ``factor`` (0 < factor <= 1).

    Keeps an evenly-spaced subset of size ``ceil(n * factor)`` (first and last
    always kept). Landmarks preserved. factor > 1 is NOT supported — thickening
    needs new material, which is the generative method's job, not a transform.
    """
    if not (0 < factor <= 1):
        raise ValueError(f"density_scale factor must be in (0, 1], got {factor}")
    aud = audible(events)
    lms = landmarks(events)
    n = len(aud)
    if n == 0:
        return list(events)
    keep = max(1, int(round(n * factor)))
    if keep >= n:
        return list(events)
    if keep == 1:
        return [aud[0]] + lms
    # evenly-spaced indices over [0, n-1], endpoints included
    idx = {int(round(i * (n - 1) / (keep - 1))) for i in range(keep)}
    out = [aud[i] for i in sorted(idx)]
    return out + lms


def displace(events: Sequence[MusicEvent], offset_ticks: int) -> List[MusicEvent]:
    """Shift every audible onset by ``offset_ticks`` (rhythmic displacement).

    Durations are preserved; notes are clamped so no tail crosses the cell
    boundary (the terminal landmark's tick). Landmarks preserved.
    """
    L = max((e.end_tick for e in events), default=0)
    out: List[MusicEvent] = []
    for e in events:
        if e.pitch == 0:
            out.append(e)
            continue
        s = e.start_tick + offset_ticks
        e_ = e.end_tick + offset_ticks
        if s < 0:
            s = 0
        if e_ > L:
            e_ = L
        if e_ <= s:
            e_ = min(L, s + 1)
        out.append(MusicEvent(e.pitch, e.volume, s, e_))
    return out


def invert_snap(pitch: int, axis: int, scale_pcs: Sequence[int],
                lo: int | None = None, hi: int | None = None) -> int:
    """Invert ``pitch`` around ``axis`` and snap to the nearest in-scale pitch.

    The single source of truth for diatonic (key-aware) inversion — used by
    ``diatonic_invert`` and by ``HarmonyWriter._counter_transform``. When
    ``lo``/``hi`` are given, the snap is constrained to that register window
    (the counter role's idiom); otherwise it snaps within ±6 semitones of the
    inverted pitch. Deterministic.
    """
    pcs = set(p % 12 for p in scale_pcs)
    inv = 2 * axis - pitch
    if lo is not None and hi is not None:
        cands = [p for p in range(lo, hi + 1) if (p % 12) in pcs]
        if cands:
            return min(cands, key=lambda p: abs(p - inv))
        return pitch
    return min((p for p in range(inv - 6, inv + 7) if (p % 12) in pcs),
               key=lambda p: abs(p - inv))


def diatonic_invert(events: Sequence[MusicEvent], scale_pcs: Sequence[int],
                    axis: int) -> List[MusicEvent]:
    """Chromatic inversion around ``axis``, then snap to the nearest in-scale
    pitch. Unlike ``invert`` (raw chromatic mirror, which CAN leave the key),
    this guarantees every resulting pitch is a key tone — so the result stays
    zero-un-tagged under ``pitch_audit.audit_voice``. Landmarks preserved.

    E.g. C-major C-E-G (60,64,67) around 60 -> 60,55,53 (all in key). Deterministic.
    """
    out: List[MusicEvent] = []
    for e in events:
        if e.pitch == 0:
            out.append(e)
            continue
        out.append(MusicEvent(invert_snap(e.pitch, axis, scale_pcs),
                              e.volume, e.start_tick, e.end_tick))
    return out


def augment(events: Sequence[MusicEvent], factor: float,
            section_len: int | None = None) -> List[MusicEvent]:
    """Rhythmic augmentation: scale every onset + duration by ``factor`` (>1
    stretches). Note onsets and tails are clamped to ``section_len``; the
    terminal landmark stays at the cell boundary. factor < 1 = diminution
    (same function — see ``diminish``). Landmarks preserved.
    """
    if factor <= 0:
        raise ValueError(f"augment factor must be > 0, got {factor}")
    L = section_len if section_len is not None else max(
        (e.end_tick for e in events), default=0)
    out: List[MusicEvent] = []
    for e in events:
        if e.pitch == 0:
            continue
        s = int(e.start_tick * factor)
        e_ = int(e.end_tick * factor)
        if s >= L:
            continue
        e_ = min(e_, L)
        if e_ <= s:
            e_ = min(L, s + 1)
        out.append(MusicEvent(e.pitch, e.volume, s, e_))
    out.sort(key=lambda e: e.start_tick)
    out.append(MusicEvent(0, 0, L, L))
    return out


def diminish(events: Sequence[MusicEvent], factor: float = 0.5,
             section_len: int | None = None) -> List[MusicEvent]:
    """Rhythmic diminution — ``augment`` with ``factor`` in (0,1)."""
    if not (0 < factor < 1):
        raise ValueError(f"diminish factor must be in (0,1), got {factor}")
    return augment(events, factor, section_len)


def rotate(events: Sequence[MusicEvent], shift_ticks: int,
           section_len: int | None = None) -> List[MusicEvent]:
    """Rotate every audible onset forward by ``shift_ticks`` (modulo the cell
    length). Durations preserved, tails clamped to the boundary. This is the
    process-minimalism \"phase shift\" primitive — rotate a pattern one grid slot
    per section to build a Reich-style phasing texture. Landmarks preserved.
    """
    L = section_len if section_len is not None else max(
        (e.end_tick for e in events), default=0)
    if L <= 0:
        return list(events)
    out: List[MusicEvent] = []
    for e in events:
        if e.pitch == 0:
            continue
        dur = e.end_tick - e.start_tick
        s = (e.start_tick + shift_ticks) % L
        e_ = min(s + dur, L)
        if e_ <= s:
            e_ = min(L, s + 1)
        out.append(MusicEvent(e.pitch, e.volume, s, e_))
    out.sort(key=lambda e: e.start_tick)
    out.append(MusicEvent(0, 0, L, L))
    return out


def permute(events: Sequence[MusicEvent], k: int, seed: int = 0,
            section_len: int | None = None) -> List[MusicEvent]:
    """Split the audible events into ``k`` contiguous groups (by onset) and
    reorder the groups with a seeded shuffle — sub-phrase permutation
    (A B C D -> B D A C). Each group is placed at the destination window's
    ORIGINAL start tick, so onsets stay grid-aligned and non-colliding; the
    terminal landmark is preserved. Deterministic per (k, seed).
    """
    import random
    aud = sorted(audible(events), key=lambda e: e.start_tick)
    lms = landmarks(events)
    n = len(aud)
    if n == 0 or k <= 1 or k > n:
        return list(events)
    size = (n + k - 1) // k
    groups = [aud[i:i + size] for i in range(0, n, size)]
    rng = random.Random(seed)
    order = list(range(len(groups)))
    rng.shuffle(order)
    starts = [g[0].start_tick for g in groups]  # one window per group
    out: List[MusicEvent] = []
    for dst, src_idx in enumerate(order):
        src = groups[src_idx]
        base = starts[dst]
        s0 = src[0].start_tick
        for e in src:
            delta = e.start_tick - s0
            dur = e.end_tick - e.start_tick
            out.append(MusicEvent(e.pitch, e.volume,
                                  base + delta, base + delta + dur))
    out.sort(key=lambda e: e.start_tick)
    return out + lms


def octave_displace(events: Sequence[MusicEvent], octaves: int = 1,
                    seed: int = 0) -> List[MusicEvent]:
    """Register warp: move a seeded ~half of the audible notes up/down
    ``octaves`` octaves. Pitch class is unchanged (octave shift), so the result
    stays in-key AND in-chord — safe under the pitch audit. Notes are clamped
    to the MIDI range [0,127]. Deterministic per seed. Landmarks preserved.
    """
    import random
    rng = random.Random(seed)
    out: List[MusicEvent] = []
    for e in events:
        if e.pitch == 0:
            out.append(e)
            continue
        if rng.random() < 0.5:
            shift = octaves * 12 * rng.choice([-1, 1])
            p = max(0, min(127, e.pitch + shift))
        else:
            p = e.pitch
        out.append(MusicEvent(p, e.volume, e.start_tick, e.end_tick))
    return out


def displace_accents(events: Sequence[MusicEvent], slot_ticks: int = 120,
                     bar_ticks: int = 1920, section_len: int | None = None) -> List[MusicEvent]:
    """Anticipation: push off-beat 8ths one 16th slot EARLIER.

    Off-beat 8ths sit at within-bar ticks 240/720/1200/1680 (``onset % 480 ==
    240``). Each is shifted back ``slot_ticks`` (default 120 = one 16th) to the
    "e" of its beat — a pushed/anticipated feel. Strong beats (0/480/960/1440)
    stay fixed. A shift is clamped so a note never crosses its own bar seam.
    Stays on the 16th grid (``onset % 120 == 0``), so it passes the grid audit.
    Pitch/velocity unchanged — pitch-class-preserving. Landmarks preserved.
    """
    out: List[MusicEvent] = []
    for e in events:
        if e.pitch == 0:
            out.append(e)
            continue
        within = e.start_tick % bar_ticks
        if within % 480 == 240:   # off-beat 8th
            s = e.start_tick - slot_ticks
            bar_start = (e.start_tick // bar_ticks) * bar_ticks
            if s < bar_start:     # never cross the bar seam
                s = e.start_tick
            dur = e.end_tick - e.start_tick
            out.append(MusicEvent(e.pitch, e.volume, s, s + dur))
        else:
            out.append(e)
    return out


def drop_beat(events: Sequence[MusicEvent], bar_ticks: int = 1920,
              beat: int | None = None, seed: int = 0,
              section_len: int | None = None) -> List[MusicEvent]:
    """Silence one beat per bar — silence as structure.

    For each bar, drop the notes on ONE beat (seeded choice among beats 2/3/4,
    ``beat`` overrides to always drop the same beat). Beat 1 (the downbeat
    anchor) is never dropped. Deterministic per (seed, bar). Pitch/velocity
    unchanged; the removed notes are gone (a real drop, not a thinning).
    Landmarks preserved.
    """
    import random
    rng = random.Random(seed)
    dropped: dict = {}
    out: List[MusicEvent] = []
    for e in events:
        if e.pitch == 0:
            out.append(e)
            continue
        bar = e.start_tick // bar_ticks
        if bar not in dropped:
            dropped[bar] = beat if beat is not None else rng.randint(1, 3)
        beat_idx = (e.start_tick % bar_ticks) // 480
        if beat_idx == dropped[bar]:
            continue
        out.append(e)
    return out


def demo() -> str:
    """Prove each transform is deterministic and landmark-preserving."""
    events = [
        MusicEvent(60, 90, 0, 480),      # C
        MusicEvent(64, 90, 480, 960),    # E
        MusicEvent(67, 90, 960, 1440),   # G
        MusicEvent(0, 0, 1920, 1920),    # terminal landmark
    ]
    inv = invert(events, 60)
    assert [e.pitch for e in inv] == [60, 56, 53, 0], [e.pitch for e in inv]
    tr = transpose(events, 12)
    assert [e.pitch for e in tr] == [72, 76, 79, 0]
    rev = retrograde(events, 1920)
    # G ends at 1440 -> new start 480; C starts 0 ends 480 -> new end 1920
    assert [e.pitch for e in rev] == [67, 64, 60, 0]
    assert rev[-1].end_tick == 1920
    thin = density_scale(events, 0.5)
    assert [e.pitch for e in thin if e.pitch > 0] == [60, 67]
    disp = displace(events, 240)
    assert [e.start_tick for e in disp if e.pitch > 0] == [240, 720, 1200]
    # purity: input untouched
    assert [e.pitch for e in events] == [60, 64, 67, 0]
    print("invert:", [e.pitch for e in inv])
    print("transpose+12:", [e.pitch for e in tr])
    print("retrograde:", [e.pitch for e in rev])
    print("density_scale 0.5:", [e.pitch for e in thin if e.pitch > 0])
    print("displace+240:", [e.start_tick for e in disp if e.pitch > 0])
    return "variation demo OK"


if __name__ == "__main__":
    print(demo())

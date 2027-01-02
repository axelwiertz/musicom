# -*- coding: utf-8 -*-
"""Shared realization spine (Phase 4 P0) — raw notes -> validated MusicUnit.

METHOD_CONTRACT_PLAN.md (§2.3): the method-agnostic post-processing every
composition method feeds into, so the cron stops re-writing snap/harmonize/audit
per night. Stages (each already shipped as a standalone module in Phase 3):

    snap       classify_weight + tiered snap (strong = scale+chord, weak = scale)
    harmonize  strong-beat chord-tone snap (folded into the tiered snap)
    vary       (no-op here; workflows.variation plugs in at P2)
    embellish  (no-op here; rules.ornament plugs in at P2)
    validate   zero-drift terminal landmark + (start,pitch) dedup

``realize()`` accepts BOTH raw ``RawNote`` (gets snapped) and already-realized
``MusicEvent`` (passed through — the ``DefaultMethod`` legacy fill). That
union is what keeps ``compose()`` byte-identical when the spine is adopted.

Pure module — engine deps only, deterministic.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Union

from structures import MusicEvent, MusicUnit
from utilities.constants import SCALE_PATTERNS

from workflows.cell_engine import CellContext
from workflows.method_contract import MethodOutput, RawNote

__all__ = ["realize", "realize_poly"]


def _nearest_scale_pitch(raw: float, scale_pcs: set) -> int:
    """Nearest MIDI pitch whose pitch class is in the scale, around ``raw``."""
    center = int(round(raw))
    return min((p for p in range(center - 6, center + 7) if (p % 12) in scale_pcs),
               key=lambda p: abs(p - raw))


def _pc_to_pitch(pc: int, lo: int, hi: int, bias: float) -> int:
    """Nearest MIDI pitch in ``[lo, hi]`` with pitch class ``pc``, biased by height.

    P0 structured channel: a method that names an explicit pitch class (serial
    row, sieve, spectral set) snaps into the register on that pc instead of
    relying on the scalar height map. If no pitch of that pc sits inside the
    window, the nearest pc outside is used (the scale/chord snap corrects it).
    """
    if hi < lo:
        return lo
    target = lo + bias * (hi - lo)
    candidates = [q for q in range(lo, hi + 1) if q % 12 == pc]
    if not candidates:
        base = lo + ((pc - lo) % 12)
        candidates = [base + 12 * k for k in range(-1, ((hi - lo) // 12) + 2)]
        candidates = [q for q in candidates if q > 0]
    return min(candidates, key=lambda q: abs(q - target))


def _snap(raw_pitch: float, weight: str, scale_pcs: set,
          chord_tones: Optional[List[int]]) -> int:
    """Strong = scale THEN chord (in-scale AND in-chord); weak = scale only.

    Mirrors ``ScaleQuantizer.tiered_quantize`` semantics, but against an
    arbitrary pitch-class set (so the full ``SCALE_PATTERNS`` catalogue works,
    not just ScaleQuantizer's built-in six scales).
    """
    pitch = _nearest_scale_pitch(raw_pitch, scale_pcs)
    if weight == "strong" and chord_tones:
        pitch = min(chord_tones, key=lambda c: abs(c - pitch))
    return pitch


def _resnap_strong(events, plan, pcs, bar_ticks, strong_grid):
    """F3: after time-transforming variation (rotate/permute/displace) moves
    STRONG notes across per-bar chord changes, re-snap each strong note to the
    chord active in its (new) bar so the in-chord invariant survives variation.

    Idempotent when notes are already in-chord (snap is a fixed point); no-op
    when ``plan`` is None. Pitch-0 landmarks are dropped (``_unit`` re-adds one).
    """
    if plan is None:
        return events
    out = []
    for e in events:
        if e.pitch <= 0:
            continue
        if _classify(e.start_tick, strong_grid, bar_ticks) == "strong":
            bar = int(e.start_tick) // bar_ticks
            ct = list(plan.chord_at(bar).chord_tones())
            if ct:
                p = _snap(float(e.pitch), "strong", pcs, ct)
                if p != e.pitch:
                    e = MusicEvent(p, e.volume, e.start_tick, e.end_tick)
        out.append(e)
    return out


def realize(method_output: Sequence[MethodOutput], ctx: CellContext,
            role: str = "lead", grid: int = 240,
            scale_pcs: Optional[Sequence[int]] = None,
            variation=None, method_id: Optional[str] = None,
            variation_seed: Optional[int] = None) -> MusicUnit:
    """Realize raw (or pre-realized) method output into a zero-drift MusicUnit.

    Raw ``RawNote`` -> mapped into ``ctx.register``, weight-classified from the
    onset grid, snapped to scale (and chord on strong beats), grid-locked to
    ``grid`` ticks, deduped by (start, pitch). ``MusicEvent`` -> passed through
    unchanged (already realized). A terminal silent landmark guarantees the
    unit ends exactly at ``ctx.section_len``.

    ``variation`` (Phase 3 P2 — METHOD/STYLE-DEPENDENT, opt-in): after
    snap/harmonize/grid-lock, apply structural/micro variation transforms.
    ``None`` = off (byte-neutral default — the golden-hash path). A string
    ``"style"``/``"method"``/``"both"`` resolves weighted (op, params) specs
    from ``workflows.style_variation`` given ``ctx.style`` + ``method_id``; a
    list of ``(op, params)`` tuples is applied verbatim. Every op is
    landmark-preserving and the in-key ops keep ``pitch_audit`` at 0.

    ``role`` is threaded through for the P2 vary/embellish stages; it does not
    change the P0 snap/harmonize behaviour.
    """
    if scale_pcs is None:
        scale_pcs = getattr(ctx, "scale_pcs", None) or SCALE_PATTERNS.get(ctx.pattern)
    if scale_pcs is None:
        raise ValueError(
            f"unknown pattern {ctx.pattern!r}; use one of {sorted(SCALE_PATTERNS)}")
    pcs = set(scale_pcs)
    strong_grid = tuple(ctx.strong_beat_grid)
    default_tones = list(ctx.chord_tones) if ctx.chord_tones else None
    plan = getattr(ctx, "harmony_plan", None)
    lo, hi = ctx.register
    section_len = ctx.section_len

    events: List[MusicEvent] = []
    seen: Dict[tuple, int] = {}

    for note in method_output:
        if isinstance(note, MusicEvent):
            # already realized -> pass through (DefaultMethod legacy fill)
            if note.pitch > 0:
                events.append(note)
            continue

        # RawNote -> snap + harmonize + grid-lock
        if note.pitch_class is not None:
            raw_pitch = _pc_to_pitch(note.pitch_class, lo, hi, note.pitch_index)
        else:
            raw_pitch = lo + note.pitch_index * (hi - lo)
        weight = _classify(note.onset, strong_grid, ctx.bar_ticks)
        chord_tones = default_tones
        if plan is not None:
            # per-bar harmony (HARMONIZATION_METHOD_PLAN.md P0): snap strong
            # beats to the chord active in THIS note's bar, not the section chord
            bar = int(note.onset) // ctx.bar_ticks
            chord_tones = list(plan.chord_at(bar).chord_tones())
        pitch = _snap(raw_pitch, weight, pcs, chord_tones)

        onset = int(round(note.onset / grid) * grid)
        if section_len:
            onset = max(0, min(onset, section_len - 1))
            end = min(onset + grid, section_len)
        else:
            end = onset + grid

        key = (onset, pitch)
        if key in seen:  # post-quantize collision (machine-gun repeat)
            continue
        seen[key] = 1
        events.append(MusicEvent(pitch, note.velocity, onset, end))

    if variation:
        from workflows.style_variation import apply_variation, resolve_variation
        vseed = variation_seed if variation_seed is not None \
            else (getattr(ctx, "seed", 0) or 0)
        # P2: "per-bar" (or "*-per-bar") resolves per BAR, not per section, so
        # different bars of the same section vary differently.
        if isinstance(variation, str) and variation.endswith("-per-bar"):
            _base = variation[: -len("-per-bar")] or "both"
            from workflows.style_variation import apply_variation_per_bar
            events = apply_variation_per_bar(
                events, style=getattr(ctx, "style", ""), method_id=method_id,
                seed=vseed, section_len=section_len, bar_ticks=ctx.bar_ticks,
                scale_pcs=list(pcs), key=getattr(ctx, "key", "C"))
            events = _resnap_strong(events, plan, pcs, ctx.bar_ticks, strong_grid)
            return _unit(events, section_len)
        if isinstance(variation, str):
            specs = resolve_variation(
                style=getattr(ctx, "style", ""), method_id=method_id,
                seed=vseed, n=1)
        else:
            specs = list(variation)
        for spec in specs:
            events = apply_variation(
                events, spec, section_len=section_len, scale_pcs=list(pcs),
                key=getattr(ctx, "key", "C"), register_lo=lo, seed=vseed)
        # variation ops may re-add a terminal landmark; strip all pitch-0 so
        # _unit() below emits exactly ONE landmark (zero-drift invariant).
        events = [e for e in events if e.pitch > 0]

    events = _resnap_strong(events, plan, pcs, ctx.bar_ticks, strong_grid)
    return _unit(events, section_len)


def realize_poly(voices: Sequence[Sequence[MethodOutput]], ctx: CellContext,
                 roles: Optional[Sequence[str]] = None, grid: int = 240,
                 scale_pcs: Optional[Sequence[int]] = None,
                 variation=None, method_id: Optional[str] = None,
                 variation_seed: Optional[int] = None) -> List[MusicUnit]:
    """Realize N correlated RawNote streams into N zero-drift ``MusicUnit``s.

    P0 (GENERATION_DIVERSITY_PLAN §2b): nature-led / spectral methods emit
    CORRELATED voices (a flock, an attractor's axes, a 2-D RD field). This maps
    ``realize`` over each stream so every voice still gets its own tiered snap +
    grid-lock + zero-drift landmark. The correlation lived in the *generation*
    (the method emitted related streams); realization is per-voice by design.

    ``voices[k]`` is the k-th correlated stream; ``roles[k]`` names its role
    (defaults to ``"lead"`` for every stream). Each stream is realized against
    the same ``ctx`` (same register/scale/chord context); per-role register
    assignment is a P1 concern (ROLE_REGISTER in ``method_adapters``).

    A single-voice cell method is the degenerate case: pass ``voices=[stream]``.
    """
    roles = roles or ["lead"] * len(voices)
    if len(roles) != len(voices):
        raise ValueError(f"len(roles)={len(roles)} != len(voices)={len(voices)}")
    units = []
    for stream, role in zip(voices, roles):
        units.append(realize(stream, ctx, role=role, grid=grid,
                             scale_pcs=scale_pcs, variation=variation,
                             method_id=method_id, variation_seed=variation_seed))
    return units


def _classify(onset: float, strong_grid: tuple, bar_ticks: int) -> str:
    from sound.synthesis.scale_quantizer import classify_weight
    return classify_weight(int(round(onset)), strong_grid, bar_ticks)


def _unit(events: List[MusicEvent], section_len: Optional[int]) -> MusicUnit:
    """Wrap events with a terminal silent landmark (zero-drift invariant)."""
    unit = MusicUnit()
    for e in events:
        unit.add_event(e)
    if section_len is None:
        section_len = max((e.end_tick for e in events), default=0)
    unit.add_event(MusicEvent(0, 0, section_len, section_len))
    return unit


def demo() -> str:
    """Prove raw notes realize to a validated, in-key, grid-locked unit."""
    from workflows.pitch_audit import audit_voice
    ctx = CellContext(
        key="C", pattern="major", chord_tones=(60, 64, 67),
        register=(60, 84), density=1.0, root_midi=48,
        section_bars=1, section_len=1920, bar_ticks=1920,
        voice_idx=0, instrument_name="Flute",
    )
    raw = [
        RawNote(pitch_index=0.55, onset=123.4, velocity=90),  # off-grid chromatic-ish
        RawNote(pitch_index=0.3, onset=500.0, velocity=90),
        RawNote(pitch_index=0.9, onset=960.0, velocity=90),   # strong beat -> chord
    ]
    unit = realize(raw, ctx, "lead", grid=240)
    notes = [e for e in unit.events if e.pitch > 0]
    r = audit_voice(unit.events, [0, 2, 4, 5, 7, 9, 11], strong_grid=(0, 960))
    print("realized pitches:", [e.pitch for e in notes])
    print("onsets:", [e.start_tick for e in notes], "(all % 240 == 0:",
          all(e.start_tick % 240 == 0 for e in notes), ")")
    print("audit:", r.summary())
    assert r.passes, r.summary()
    assert all(e.start_tick % 240 == 0 for e in notes)
    return "realize_spine demo OK"


if __name__ == "__main__":
    print(demo())

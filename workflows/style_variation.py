# -*- coding: utf-8 -*-
"""Method/style-dependent variation resolution (Phase 3 P2 → adopted).

A variation is a deterministic structural/micro transform applied to a musicom
cell's realized events AFTER snap/harmonize/grid-lock and BEFORE the zero-drift
landmark wrap. Until now the only transforms were ``workflows.variation`` (5
orphaned operators) and they were never method- or style-aware, and never wired
into the realization spine.

This module answers two questions at once:

  1. WHICH operators are idiomatic for a given style?  (style affinity)
  2. WHICH operators are idiomatic for a given method paradigm?  (method affinity)

Both are declared tables; ``resolve_variation`` blends them (style-first,
method-second) into a deterministic-per-seed list of (op, params) specs, and
``apply_variation`` dispatches them over a list of ``MusicEvent``.

Byte-neutrality: nothing here runs unless ``realize_spine.realize(variation=...)``
is asked for it. The default (``variation=None``) path is untouched, so the pop
golden-hash gates stay green.

Pure module — stdlib + ``workflows.variation`` + ``structures`` only.
"""

from __future__ import annotations

import random
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from structures import MusicEvent

from workflows.variation import (
    augment, density_scale, diatonic_invert, diminish, displace, invert,
    octave_displace, permute, retrograde, rotate, transpose,
)

__all__ = [
    "VARIATION_OPS", "VARIATION_BY_STYLE", "PARADIGM_BY_METHOD",
    "VARIATION_BY_PARADIGM", "resolve_variation", "apply_variation",
    "default_axis",
]


# ---------------------------------------------------------------------------
# Operator catalogue: name -> (callable, takes_section_len, takes_scale, takes_seed)
# ---------------------------------------------------------------------------

VARIATION_OPS: Dict[str, Tuple[Callable, bool, bool, bool]] = {
    #        name                  fn             len   scale seed
    "invert":           (invert,           False, False, False),
    "diatonic_invert":  (diatonic_invert,  False, True,  False),
    "retrograde":       (retrograde,       True,  False, False),
    "transpose":        (transpose,        False, False, False),
    "density_scale":    (density_scale,    False, False, False),
    "displace":         (displace,         False, False, False),
    "augment":          (augment,          True,  False, False),
    "diminish":         (diminish,         True,  False, False),
    "rotate":           (rotate,           True,  False, False),
    "permute":          (permute,          False, False, True),
    "octave_displace":  (octave_displace,  False, False, True),
}


def default_axis(key: str = "C", register_lo: int = 60) -> int:
    """A stable inversion axis: the tonic pitch in a mid register. Key names
    are handled crudely (leading letter, optional accidental ignored) — good
    enough for an axis heuristic that only needs to be deterministic."""
    letter = key.strip()[0].upper()
    pcs = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    pc = pcs.get(letter, 0)
    # place the tonic pc into [register_lo, register_lo+12)
    axis = register_lo + ((pc - register_lo) % 12)
    return axis


# ---------------------------------------------------------------------------
# Style affinity: style -> weighted (op, params) candidates
# ---------------------------------------------------------------------------

VARIATION_BY_STYLE: Dict[str, List[Tuple[str, Dict, float]]] = {
    # groove / rhythmic styles -> displacement + register warp + thinning
    "jazz": [
        ("displace", {"offset_ticks": 320}, 0.30),    # swing the off-beat
        ("transpose", {"semitones": 12}, 0.20),
        ("octave_displace", {"octaves": 1}, 0.20),
        ("diminish", {"factor": 0.5}, 0.15),
        ("density_scale", {"factor": 0.7}, 0.15),
    ],
    "blues": [
        ("displace", {"offset_ticks": 320}, 0.30),
        ("transpose", {"semitones": 12}, 0.25),
        ("density_scale", {"factor": 0.75}, 0.25),
        ("octave_displace", {"octaves": 1}, 0.20),
    ],
    "funk": [
        ("displace", {"offset_ticks": 120}, 0.35),
        ("density_scale", {"factor": 0.8}, 0.30),
        ("rotate", {"shift_ticks": 480}, 0.20),
        ("transpose", {"semitones": 12}, 0.15),
    ],
    "groove": [
        ("displace", {"offset_ticks": 120}, 0.35),
        ("density_scale", {"factor": 0.8}, 0.30),
        ("rotate", {"shift_ticks": 480}, 0.20),
        ("transpose", {"semitones": 12}, 0.15),
    ],
    "disco": [
        ("rotate", {"shift_ticks": 480}, 0.30),
        ("density_scale", {"factor": 0.8}, 0.30),
        ("transpose", {"semitones": 12}, 0.25),
        ("octave_displace", {"octaves": 1}, 0.15),
    ],
    "house": [
        ("rotate", {"shift_ticks": 480}, 0.30),
        ("density_scale", {"factor": 0.75}, 0.30),
        ("transpose", {"semitones": 12}, 0.25),
        ("octave_displace", {"octaves": 1}, 0.15),
    ],
    "techno": [
        ("rotate", {"shift_ticks": 240}, 0.35),
        ("density_scale", {"factor": 0.7}, 0.35),
        ("octave_displace", {"octaves": 1}, 0.15),
        ("transpose", {"semitones": 12}, 0.15),
    ],
    # structural / contrapuntal styles -> crab + augmentation + permutation.
    # NOTE: pitch-class-CHANGING transforms (invert / diatonic_invert) are
    # deliberately EXCLUDED from auto-resolution — they can move a strong-beat
    # chord tone off the chord and break the tiered in-chord audit. They remain
    # available as explicit ops for the counter role (in-key audit) / chromatic
    # contexts. Everything below preserves the pitch set (time/octave only).
    "classical": [
        ("retrograde", {}, 0.30),
        ("augment", {"factor": 2.0}, 0.20),
        ("permute", {"k": 2}, 0.20),
        ("transpose", {"semitones": 12}, 0.15),
        ("octave_displace", {"octaves": 1}, 0.15),
    ],
    "baroque": [
        ("retrograde", {}, 0.30),
        ("augment", {"factor": 2.0}, 0.25),
        ("permute", {"k": 2}, 0.20),
        ("transpose", {"semitones": 12}, 0.15),
        ("octave_displace", {"octaves": 1}, 0.10),
    ],
    "choral": [
        ("augment", {"factor": 2.0}, 0.30),
        ("transpose", {"semitones": 12}, 0.25),
        ("retrograde", {}, 0.25),
        ("octave_displace", {"octaves": 1}, 0.20),
    ],
    # process / textural styles -> phase shift + thinning + register
    "minimal": [
        ("rotate", {"shift_ticks": 480}, 0.35),
        ("density_scale", {"factor": 0.6}, 0.30),
        ("transpose", {"semitones": 12}, 0.20),
        ("octave_displace", {"octaves": 1}, 0.15),
    ],
    "ambient": [
        ("density_scale", {"factor": 0.5}, 0.35),
        ("octave_displace", {"octaves": 1}, 0.30),
        ("augment", {"factor": 2.0}, 0.20),
        ("transpose", {"semitones": 12}, 0.15),
    ],
    # folk / pop / singable -> lift + register, keep the tune intact
    "pop": [
        ("transpose", {"semitones": 12}, 0.35),
        ("octave_displace", {"octaves": 1}, 0.30),
        ("displace", {"offset_ticks": 240}, 0.20),
        ("density_scale", {"factor": 0.85}, 0.15),
    ],
    "folk": [
        ("transpose", {"semitones": 12}, 0.30),
        ("octave_displace", {"octaves": 1}, 0.25),
        ("density_scale", {"factor": 0.8}, 0.25),
        ("rotate", {"shift_ticks": 960}, 0.20),
    ],
}

# conservative fallback: only the two audit-safe, always-in-key ops
_DEFAULT_STYLE = [
    ("transpose", {"semitones": 12}, 0.6),
    ("octave_displace", {"octaves": 1}, 0.4),
]


# ---------------------------------------------------------------------------
# Method affinity: paradigm -> weighted (op, params) candidates
# ---------------------------------------------------------------------------

# The 9 code-implemented methods, tagged by paradigm (see musicom-method-master-map)
# P1 promoted methods added 2026-12-15: 037 FHN + 043 strange attractor are
# nature-led (emergent dynamics), NOT stochastic walks.
PARADIGM_BY_METHOD: Dict[str, str] = {
    "001": "rules",       # Skeleton-First
    "002": "stochastic",  # Markov
    "003": "stochastic",  # Genetic
    "010": "stochastic",  # Hierarchical Diffusion (Markov base)
    "012": "rules",       # Euclidean
    "018": "rules",       # Schillinger
    "023": "stochastic",  # Tendency Masking
    "037": "nature",      # FitzHugh-Nagumo neural spiking
    "040": "stochastic",  # Perlin (smoothed random)
    "043": "nature",      # Strange Attractor trajectory
    "079": "rules",       # Tintinnabuli
}

VARIATION_BY_PARADIGM: Dict[str, List[Tuple[str, Dict, float]]] = {
    # probabilistic methods already vary per-note -> subtle micro variation only
    "stochastic": [
        ("transpose", {"semitones": 12}, 0.35),
        ("octave_displace", {"octaves": 1}, 0.30),
        ("displace", {"offset_ticks": 120}, 0.20),
        ("density_scale", {"factor": 0.85}, 0.15),
    ],
    # deterministic/structural methods -> crab + augmentation + permutation.
    # (pitch-class-changing invert/diatonic_invert excluded — see style table
    # note; these stay explicit-only for the counter / chromatic contexts.)
    "rules": [
        ("retrograde", {}, 0.25),
        ("augment", {"factor": 2.0}, 0.20),
        ("permute", {"k": 2}, 0.20),
        ("transpose", {"semitones": 12}, 0.20),
        ("density_scale", {"factor": 0.85}, 0.15),
    ],
    # nature/emergent methods -> motion, phase, register
    "nature": [
        ("rotate", {"shift_ticks": 480}, 0.30),
        ("displace", {"offset_ticks": 240}, 0.25),
        ("density_scale", {"factor": 0.7}, 0.25),
        ("octave_displace", {"octaves": 1}, 0.20),
    ],
    # AI/deep methods -> post-filter (transpose + thinning)
    "ai": [
        ("transpose", {"semitones": 12}, 0.4),
        ("density_scale", {"factor": 0.8}, 0.3),
        ("octave_displace", {"octaves": 1}, 0.3),
    ],
}

_DEFAULT_PARADIGM = [
    ("transpose", {"semitones": 12}, 0.5),
    ("octave_displace", {"octaves": 1}, 0.5),
]


# ---------------------------------------------------------------------------
# Resolution
# ---------------------------------------------------------------------------

def _weighted_pick(candidates: Sequence[Tuple[str, Dict, float]],
                   rng: random.Random) -> Optional[Tuple[str, Dict]]:
    names = [c[0] for c in candidates]
    weights = [c[2] for c in candidates]
    if not names or sum(weights) <= 0:
        return None
    name = rng.choices(names, weights=weights, k=1)[0]
    params = dict(next(c[1] for c in candidates if c[0] == name))
    return name, params


def resolve_variation(style: str = "", method_id: Optional[str] = None,
                      seed: int = 0, n: int = 1,
                      ) -> List[Tuple[str, Dict]]:
    """Resolve up to ``n`` variation specs (op, params) for a (style, method).

    Style first, method second: style candidates carry weight 2, method
    (paradigm) candidates weight 1, so a strong style affinity dominates but a
    method can still inject its idiom when the style is unknown/unset.
    Deterministic for a given seed (fresh ``random.Random(seed)`` each call).
    Unknown style -> conservative default (transpose + octave_displace).
    """
    rng = random.Random(seed)
    style_key = (style or "").lower()
    style_cands = VARIATION_BY_STYLE.get(style_key, _DEFAULT_STYLE)
    paradigm = PARADIGM_BY_METHOD.get(method_id or "", "stochastic")
    method_cands = VARIATION_BY_PARADIGM.get(paradigm, _DEFAULT_PARADIGM)

    specs: List[Tuple[str, Dict]] = []
    used: set = set()
    for _ in range(n):
        pick = None
        for _ in range(4):  # bounded retry to de-duplicate op names
            cand = _weighted_pick(style_cands, rng) \
                or _weighted_pick(method_cands, rng)
            if cand is None:
                break
            if cand[0] not in used:
                pick = cand
                break
        if pick is None:
            break
        used.add(pick[0])
        specs.append(pick)
    return specs


def apply_variation(events: Sequence[MusicEvent], spec: Tuple[str, Dict],
                    section_len: Optional[int] = None,
                    scale_pcs: Optional[Sequence[int]] = None,
                    key: str = "C", register_lo: int = 60, seed: int = 0,
                    ) -> List[MusicEvent]:
    """Apply ONE variation spec to an event list (pure, returns a new list)."""
    name, params = spec
    fn, needs_len, needs_scale, needs_seed = VARIATION_OPS[name]
    kwargs = dict(params)
    if needs_len:
        kwargs.setdefault("section_len", section_len)
    if needs_scale:
        if scale_pcs is None:
            from utilities.constants import SCALE_PATTERNS
            scale_pcs = SCALE_PATTERNS.get("major")
        kwargs.setdefault("scale_pcs", scale_pcs)
        kwargs.setdefault("axis", kwargs.get("axis", default_axis(key, register_lo)))
    if needs_seed:
        kwargs.setdefault("seed", seed)
    # retrograde needs section_len too but is marked (len, False, ...)
    if name == "retrograde" and section_len is not None:
        kwargs.setdefault("section_len", section_len)
    return fn(list(events), **kwargs)


def demo() -> str:
    """Prove resolution is deterministic and ops apply landmark-safe."""
    evs = [MusicEvent(60, 90, 0, 480), MusicEvent(64, 90, 480, 960),
           MusicEvent(67, 90, 960, 1440), MusicEvent(0, 0, 1920, 1920)]
    C = [0, 2, 4, 5, 7, 9, 11]
    for seed in range(3):
        specs = resolve_variation("jazz", "002", seed=seed, n=2)
        out = list(evs)
        for s in specs:
            out = apply_variation(out, s, section_len=1920, scale_pcs=C, key="C")
        assert out[-1].pitch == 0 and out[-1].end_tick == 1920, (seed, specs)
        print(f"seed={seed} specs={[s[0] for s in specs]} "
              f"-> pitches={[e.pitch for e in out if e.pitch > 0]}")
    # determinism
    a = resolve_variation("jazz", "002", seed=7, n=3)
    b = resolve_variation("jazz", "002", seed=7, n=3)
    assert a == b
    return "style_variation demo OK"


if __name__ == "__main__":
    print(demo())

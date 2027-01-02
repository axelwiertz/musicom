# -*- coding: utf-8 -*-
"""HarmonizationMethod — harmonisation as a selectable method chain (P0).

HARMONIZATION_METHOD_PLAN.md P0. Harmonisation follows the same abstract →
concrete journey as the melody, but with its OWN selected method, and can be
sourced WITH or WITHOUT the composition method's phase-1 output.

Contract (parallel to ``CellMethod``):

    plan(ctx...) -> HarmonyPlan      # abstract: WHAT chords, per bar
    voice(plan, ...) -> [MusicEvent] # concrete: raw harmony notes

``source`` is the "include / without phase-1" switch:
  * ``"method"``   — derive the plan FROM the composition method's phase-1 raw
  * ``"template"`` — plan from a functional template / ABS walk / melody

Four concrete harmonisers fold existing assets (no re-invention):

  * ``FunctionalHarmonizer`` — style-flavored progression, or a seeded
    tonal-gravity degree walk (one chord per bar) — the default path,
    re-encoded as a method. No style + seed=0 -> deterministic I–V–vi–IV
    (major) / i–VI–III–VII (minor) baseline.
  * ``SATBHarmonizer``        — ``HarmonyWriter`` voice-led SATB (melody-derived).
  * ``ChordArpHarmonizer``    — ``ChordDrivenArranger`` chord/arp/bass.
  * ``AbstractHarmonizer``    — ``rules.subset_network`` ABS-002 subset walk.

``voice()`` returns already-realized ``MusicEvent`` (grid-locked, deterministic)
for the rule-based harmonisers — the same passthrough contract as
``DefaultMethod``, so ``realize_spine`` can consume it unchanged.

Pure module; the concrete voice-leaders (harmony_writer / chord_arranger) are
imported lazily at call time.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence

from structures import MusicEvent

from rules.harmony import (PROGRESSIONS, DIATONIC_QUALITY, DIATONIC_QUALITY_MINOR,
                           degree_offset, infer_mode, parse_degree, tonic_offset)
from workflows.harmony_plan import Chord, HarmonyPlan

__all__ = [
    "HarmonizationProfile", "HarmonizationMethod",
    "FunctionalHarmonizer", "SATBHarmonizer", "ChordArpHarmonizer",
    "AbstractHarmonizer", "HARMONIZERS", "harmonizer_plan",
    "HARMONY_PROFILES", "profile_for_method", "plan_from_method",
    "select_harmonizer", "compose_order_for", "voice_harmonizer",
]


@dataclass(frozen=True)
class HarmonizationProfile:
    """Per-method harmonisation descriptor (phase_semantics + source)."""
    method_id: str
    source: str              # "method" | "template"
    phase_semantics: str     # "progression"|"band"|"rhythm"|"contour"|"none"
    harmonizer: str          # "functional"|"satb"|"chordarp"|"abstract"


# ---------------------------------------------------------------------------
# Module-level helpers: degree-space plan builders (P1 method adapters)
# ---------------------------------------------------------------------------

# 002/010 Markov: transition weights over the seven diatonic degrees. The same
# "state weights -> probabilistic path" character as the melodic Markov adapter,
# applied to CHORD space instead of pitch_index.
_MARKOV_TRANSITIONS = {
    "I":  [("V", 3), ("vi", 2), ("IV", 2), ("ii", 1), ("iii", 1)],
    "ii": [("V", 4), ("IV", 2), ("vii", 1), ("I", 1)],
    "iii": [("vi", 3), ("IV", 2), ("ii", 2), ("I", 1)],
    "IV": [("V", 3), ("I", 2), ("ii", 2), ("vii", 1)],
    "V":  [("I", 4), ("vi", 2), ("iii", 1)],
    "vi": [("IV", 3), ("ii", 2), ("V", 2), ("I", 1)],
    "vii": [("I", 4), ("iii", 2), ("vi", 1)],
}


# degree index -> roman spelling, per mode (1..7). Used both to label resolved
# chords and to spell the seeded functional walk.
_DEGREE_SPELL = {
    "major": {1: "I", 2: "ii", 3: "iii", 4: "IV", 5: "V", 6: "vi", 7: "vii"},
    "minor": {1: "i", 2: "ii", 3: "III", 4: "iv", 5: "v", 6: "VI", 7: "VII"},
}


def _degrees_to_plan(degrees, key: str) -> HarmonyPlan:
    """Roman degree list -> per-bar Chord plan, resolved in the KEY's mode.

    The KEY's mode is authoritative (the nightly job fixes key+mode and snaps
    the melody to its pitch classes, so harmony MUST match it). The degree list
    is a SHAPE (scale degrees); root + quality resolve via the mode's diatonic
    triads, and the ``degree`` label is re-spelled to that mode. This is exact
    for the diminished vii° (major) / ii° (minor) and the major subtonic VII
    (minor), which a case-based maj/min rule gets wrong.
    """
    mode = infer_mode(key)
    base = 48 + tonic_offset(key)
    qual_table = DIATONIC_QUALITY_MINOR if mode == "minor" else DIATONIC_QUALITY
    spell = _DEGREE_SPELL[mode]
    chords = []
    for deg in degrees:
        idx, _ = parse_degree(deg)              # 0-based scale degree index
        root = base + degree_offset(deg, mode)
        qual = qual_table.get(idx + 1, "maj")
        label = spell.get(idx + 1, deg)         # honest, mode-resolved spelling
        chords.append(Chord(root_midi=root, quality=qual, degree=label))
    return HarmonyPlan(chords=tuple(chords))


def _force_cadence(degrees) -> list:
    """Close the progression V -> I (last two bars)."""
    out = list(degrees)
    if len(out) >= 2:
        out[-2], out[-1] = "V", "I"
    return out


def _plan_markov(total: int, seed: int) -> list:
    """002/010: weighted Markov walk over the seven diatonic degrees."""
    rng = __import__("random").Random(seed)
    cur = "I"
    out = [cur]
    for _ in range(total - 1):
        nxt, weights = zip(*_MARKOV_TRANSITIONS[cur])
        cur = rng.choices(nxt, weights=weights)[0]
        out.append(cur)
    return _force_cadence(out)


def _plan_tendency(total: int, seed: int) -> list:
    """023: harmonic band — corridor widens from tonic toward IV/V mid-piece.

    Degrees ordered by harmonic distance from the tonic; the reachable band
    narrows to I at the intro/outro and widens to {I,V,IV} mid-piece (a
    children's-march reading of the tendency-mask corridor)."""
    rng = __import__("random").Random(seed)
    band = ["I", "V", "IV", "vi", "ii", "iii", "vii"]
    degrees = []
    for b in range(total):
        p = b / max(total - 1, 1)          # 0..1 across the piece
        arc = 1 - abs(2 * p - 1)           # 0 at ends, 1 in the middle
        reach = round(2 * arc)             # 0 (I only) .. 2 (I, V, IV)
        degrees.append(band[rng.randint(0, reach)])
    return _force_cadence(degrees)


def _plan_skeleton(total: int, seed: int) -> list:
    """001: strong bars = I, weak bars = passing chord (IV/vi)."""
    rng = __import__("random").Random(seed)
    degrees = []
    for b in range(total):
        if b % 4 in (0, 2):                        # strong bars -> tonic
            degrees.append("I")
        else:                                      # weak bars -> passing
            degrees.append(rng.choice(["IV", "vi"]))
    return _force_cadence(degrees)


_METHOD_PLAN_BUILDERS = {
    "001": _plan_skeleton,
    "002": _plan_markov,
    "010": _plan_markov,     # Hierarchical Diffusion — Markov base
    "023": _plan_tendency,
}


# ---------------------------------------------------------------------------
# Seeded functional (tonal-gravity) degree walk — the "functional" default that
# is NOT the hardcoded pop loop. Degree index 1..7; transition weights encode
# tonal gravity (tonic -> {V,vi,IV,...}, dominant -> tonic, ...). The diminished
# triads (vii° in major, ii° in minor) are excluded from the walk so every
# emitted chord is a clean maj/min triad the case-based quality rule resolves.
# ---------------------------------------------------------------------------

# transition weights by degree index (1..7). Mirrors _MARKOV_TRANSITIONS but in
# index space so one table serves both modes.
_FUNC_TRANSITIONS = {
    1: [(5, 4), (6, 3), (4, 3), (2, 1), (3, 1)],   # I  -> V, vi, IV, ii, iii
    2: [(5, 4), (4, 2), (1, 1)],                    # ii -> V, IV, I
    3: [(6, 3), (4, 2), (2, 2), (1, 1)],            # iii -> vi, IV, ii, I
    4: [(5, 3), (1, 2), (2, 2)],                    # IV -> V, I, ii
    5: [(1, 4), (6, 2), (3, 1)],                    # V  -> I, vi, iii
    6: [(4, 3), (2, 2), (5, 2), (1, 1)],            # vi -> IV, ii, V, I
    7: [(1, 4), (3, 2), (6, 1)],                    # vii -> I, iii, vi
}

# safe triad degree indices per mode (exclude the diminished triad).
_SAFE_MAJOR = (1, 2, 3, 4, 5, 6)
_SAFE_MINOR = (1, 3, 4, 5, 6, 7)


def _seeded_functional_degrees(total: int, mode: str, seed: int) -> list:
    """A seeded tonal-gravity walk over safe triads, closed with a cadence.

    Deterministic per seed; different seeds (almost always) yield different
    progressions. Cadence: V->I (major) / iv->i (minor, plagal). Returns a list
    of roman spells (mode-appropriate case).
    """
    rng = __import__("random").Random(seed or 0)
    safe = _SAFE_MAJOR if mode == "major" else _SAFE_MINOR
    spell = _DEGREE_SPELL[mode]
    out = [1]                                   # start on the tonic
    for _ in range(total - 1):
        opts = [(n, w) for (n, w) in _FUNC_TRANSITIONS.get(out[-1], [(1, 1)])
                if n in safe]
        if not opts:
            opts = [(1, 1)]
        ns, ws = zip(*opts)
        out.append(rng.choices(ns, weights=ws)[0])
    if total >= 2:                              # cadence closure
        out[-2] = 5 if mode == "major" else 4   # V (major) / iv (minor)
        out[-1] = 1                             # I (major) / i (minor)
    return [spell[i] for i in out]


class HarmonizationMethod:
    """The harmonisation contract (structural, not runtime-enforced)."""

    id = "functional"
    source = "template"
    phase_semantics = "progression"
    # COMPOSITION_SEQUENCE_PLAN.md P1: which element is composed FIRST.
    # harmony-first = establish the plan, then derive lead/arp/bass on top;
    # lead-first    = compose the lead, then harmonise under it (melody-derived).
    compose_order = "harmony-first"

    def plan(self, key: str, section_names: Sequence[str],
             bars_per: Sequence[int], style: str = "", seed: int = 0,
             phase1=None) -> HarmonyPlan:
        """Abstract: WHAT chords, one per bar, tiled over all sections."""
        raise NotImplementedError

    def voice(self, plan: HarmonyPlan, key: str = "C", seed: int = 0,
              lead: Optional[Sequence[dict]] = None,
              ctx=None) -> List[MusicEvent]:
        """Concrete: raw harmony notes (already realized for rule-based)."""
        raise NotImplementedError


# ---------------------------------------------------------------------------
# Functional — style progression, or seeded tonal-gravity walk (one chord/bar)
# ---------------------------------------------------------------------------

class FunctionalHarmonizer(HarmonizationMethod):
    """Template harmony: style-flavored or seeded functional progression.

    Resolution order in ``plan()``:

      1. a ``PROGRESSIONS`` flavor matching the style -> tile that loop per bar
         (style-correct; a 4-chord loop cycling is idiomatic, not monotony);
      2. no flavor and ``seed == 0`` -> deterministic tonal default
         (I-V-vi-IV major / i-VI-III-VII minor) — the backward-compatible
         baseline pinned by the P0 gate tests;
      3. no flavor and ``seed != 0`` -> a seeded tonal-gravity degree walk
         (varied per seed, cadence-closed).
    """

    id = "functional"
    source = "template"
    phase_semantics = "progression"

    def plan(self, key, section_names, bars_per, style="", seed=0, phase1=None):
        total = sum(bars_per)
        # 1. style -> progression flavor (substring match; composite names
        #    precede their stems in PROGRESSIONS, so specific wins).
        flavor = None
        for flavor_name, degrees in PROGRESSIONS.items():
            if flavor_name in (style or "").lower():
                flavor = degrees
                break
        if flavor is not None:
            degrees = [flavor[b % len(flavor)] for b in range(total)]
        elif not seed:
            # deterministic tonal default (backward-compatible baseline)
            mode = infer_mode(key)
            default = (["i", "VI", "III", "VII"] if mode == "minor"
                       else ["I", "V", "vi", "IV"])
            degrees = [default[b % len(default)] for b in range(total)]
        else:
            # seeded functional (tonal-gravity) walk, cadence-closed
            degrees = _seeded_functional_degrees(total, infer_mode(key), seed)
        return _degrees_to_plan(degrees, key)

    def voice(self, plan, key="C", seed=0, lead=None, ctx=None):
        """Sustained pad block per bar (the harmony layer)."""
        evs: List[MusicEvent] = []
        bar_ticks = 1920
        for b, chord in enumerate(plan.chords):
            base = b * bar_ticks
            for t in chord.chord_tones()[:3]:
                evs.append(MusicEvent(t, 60, base, base + bar_ticks))
        return evs


# ---------------------------------------------------------------------------
# Abstract — ABS-002 subset walk, one chord per bar
# ---------------------------------------------------------------------------

class AbstractHarmonizer(HarmonizationMethod):
    """Abstract-layer harmony: a 12TET subset walk under a tension curve."""

    id = "abstract"
    source = "template"
    phase_semantics = "progression"

    def plan(self, key, section_names, bars_per, style="", seed=0, phase1=None):
        from rules.subset_network import PatternNetwork, standard_patterns
        from rules.realize import realize_tonal_cluster
        from rules.harmony import tonic_offset
        rng = __import__("random").Random(seed or 0)
        lib = PatternNetwork(standard_patterns())
        anchor_ids = ["maj0", "min9", "maj5", "min2", "dom70", "maj70"]
        net = PatternNetwork([lib.patterns[i] for i in anchor_ids])
        total = max(sum(bars_per), 2)
        curve = [1.5 * i / (total - 1) for i in range(total)]
        walk = net.walk("maj0", total, rng=rng, tension_curve=curve, home="maj0")
        # F1: the subset walk is C-anchored (base C3). Transpose to the KEY so
        # the progression centres on the key's tonic instead of always C.
        shift = tonic_offset(key or "C")
        chords = []
        for pid in walk:
            tones = tuple(t + shift for t in realize_tonal_cluster(lib.patterns[pid]))
            chords.append(Chord(root_midi=tones[0], quality="maj", tones=tones))
        return HarmonyPlan(chords=tuple(chords))

    def voice(self, plan, key="C", seed=0, lead=None, ctx=None):
        # Register-spread subset block: the root stays in the bass octave, the
        # remaining subset tones are voiced an octave+ above the close stack.
        # Distinct from FunctionalHarmonizer's close triad pad (the whole point
        # of the abstract harmoniser is a widening voicing over the walked subsets).
        evs: List[MusicEvent] = []
        bar_ticks = 1920
        for b, chord in enumerate(plan.chords):
            base = b * bar_ticks
            tones = list(chord.chord_tones())
            if not tones:
                continue
            root = min(tones)
            evs.append(MusicEvent(root, 60, base, base + bar_ticks))
            upper: set = set()
            for t in tones[1:]:
                t2 = t
                while t2 < 60:
                    t2 += 12
                while t2 > 84:
                    t2 -= 12
                upper.add(t2)
            for t in sorted(upper):
                evs.append(MusicEvent(t, 56, base, base + bar_ticks))
        return evs


# ---------------------------------------------------------------------------
# SATB — HarmonyWriter voice-led four-part (melody-derived)
# ---------------------------------------------------------------------------

class SATBHarmonizer(HarmonizationMethod):
    """Melody-derived harmony: HarmonyWriter diatonic triads + voice-leading."""

    id = "satb"
    source = "template"
    phase_semantics = "contour"
    # melody-derived: the lead must be composed BEFORE the harmony, so voice()
    # has a melody to harmonise under.
    compose_order = "lead-first"

    def plan(self, key, section_names, bars_per, style="", seed=0, phase1=None):
        # SATB derives chords FROM the lead, so without a lead there is no
        # independent plan — fall back to the functional template.
        return FunctionalHarmonizer().plan(key, section_names, bars_per, style, seed)

    def voice(self, plan, key="C", seed=0, lead=None, ctx=None):
        from sound.generators.harmony_writer import HarmonyWriter
        if not lead:
            return []
        hw = HarmonyWriter(key=key, style=4, seed=seed or 0)
        parts = hw.harmonize(list(lead))
        evs: List[MusicEvent] = []
        for vname, line in parts.items():
            if vname == "soprano":          # soprano doubles the melody
                continue
            for e in line:
                evs.append(MusicEvent(e["pitch"], e["volume"],
                                      e["start_tick"], e["end_tick"]))
        return evs


# ---------------------------------------------------------------------------
# ChordArp — ChordDrivenArranger chord/arp/bass (progression-derived)
# ---------------------------------------------------------------------------

class ChordArpHarmonizer(HarmonizationMethod):
    """Progression-derived harmony: UNA-style chord + arp + bass tracks."""

    id = "chordarp"
    source = "template"
    phase_semantics = "rhythm"

    def plan(self, key, section_names, bars_per, style="", seed=0, phase1=None):
        return FunctionalHarmonizer().plan(key, section_names, bars_per, style, seed)

    def voice(self, plan, key="C", seed=0, lead=None, ctx=None):
        from sound.generators.chord_arranger import ChordDrivenArranger
        chords = [(c.root_midi, c.quality) for c in plan.chords]
        arr = ChordDrivenArranger(bpm=120, bars=len(chords), seed=seed or 0)
        raw = arr.generate(chords)
        evs: List[MusicEvent] = []
        for e in raw:
            if e["track"] == "chord":       # harmony layer only (melody/bass separate)
                evs.append(MusicEvent(e["pitch"], e["vel"],
                                      e["start_tick"],
                                      e["start_tick"] + e["duration_ticks"]))
        return evs


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

HARMONIZERS = {
    "functional": FunctionalHarmonizer,
    "abstract": AbstractHarmonizer,
    "satb": SATBHarmonizer,
    "chordarp": ChordArpHarmonizer,
}


def compose_order_for(name: str) -> str:
    """Element-composition order for a harmoniser name (COMPOSITION_SEQUENCE_PLAN P1).

    ``lead-first`` = compose the lead then harmonise under it (SATB, melody-derived);
    ``harmony-first`` = establish the plan then derive lead/arp/bass on top
    (functional/abstract/chordarp and method-source ``method:<id>``).
    """
    if name.startswith("method:"):
        return "harmony-first"
    cls = HARMONIZERS.get(name)
    if cls is None:
        return "harmony-first"
    return getattr(cls, "compose_order", "harmony-first")


def voice_harmonizer(name: str) -> "HarmonizationMethod":
    """Resolve a harmoniser name to a HarmonizationMethod *instance* for voicing.

    ``"method:<id>"`` maps to the profile's template harmoniser (the concrete
    voice-leader for the method-source plan); the four template names map
    directly to their own class.
    """
    if name.startswith("method:"):
        mid = name.split(":", 1)[1]
        prof = profile_for_method(mid)
        if prof is None:
            raise KeyError(f"no harmonisation profile for method {mid!r}")
        return HARMONIZERS[prof.harmonizer]()
    cls = HARMONIZERS.get(name)
    if cls is None:
        raise ValueError(f"unknown harmonizer {name!r}; use {sorted(HARMONIZERS)}")
    return cls()


def harmonizer_plan(name: str, key: str, section_names: Sequence[str],
                    bars_per: Sequence[int], style: str = "", seed: int = 0,
                    phase1=None) -> HarmonyPlan:
    """Resolve a harmoniser by name and build its per-bar HarmonyPlan.

    ``name`` is one of ``{"functional","abstract","satb","chordarp"}`` or
    ``"method:<id>"`` (method-source harmony via ``plan_from_method``).
    """
    if isinstance(name, str) and name.startswith("method:"):
        return plan_from_method(name[len("method:"):], key, section_names,
                                bars_per, style=style, seed=seed, phase1=phase1)
    cls = HARMONIZERS.get(name)
    if cls is None:
        raise ValueError(
            f"unknown harmonizer {name!r}; use {sorted(HARMONIZERS)} or 'method:<id>'")
    return cls().plan(key, section_names, bars_per, style=style, seed=seed,
                      phase1=phase1)


def select_harmonizer(method_id: str, rng=None) -> str:
    """Pick a harmoniser for a composition method (P2 — cron random selection).

    Randomly draws from the four template harmonisers, plus (when the method has
    a harmonic phase-1 reading) a ``"method:<id>"`` option — the "include
    phase-1" path. Returns a name for ``compose(harmonizer=...)`` /
    ``harmonizer_plan``.

    Fallback: if the method has no profile, or its profile is ``source="template"``
    (rhythm/contour — phase-1 carries no harmonic content), the method-source
    option is dropped and only the four templates remain.
    """
    rng = rng or __import__("random")
    prof = profile_for_method(method_id)
    options = ["functional", "abstract", "satb", "chordarp"]
    if prof is not None and prof.source == "method":
        options = options + [f"method:{method_id}"]
    return rng.choice(options)


# Per-method harmonisation descriptors (§2 of the plan). P1 wires the
# "method" source (plan_from_method); P0 ships the table + honest stub.
HARMONY_PROFILES = {
    "001": HarmonizationProfile("001", "method", "progression", "functional"),
    "002": HarmonizationProfile("002", "method", "progression", "functional"),
    "003": HarmonizationProfile("003", "template", "contour", "satb"),
    "010": HarmonizationProfile("010", "method", "progression", "functional"),
    "012": HarmonizationProfile("012", "template", "rhythm", "chordarp"),
    "018": HarmonizationProfile("018", "template", "rhythm", "chordarp"),
    "023": HarmonizationProfile("023", "method", "band", "functional"),
    "040": HarmonizationProfile("040", "template", "contour", "satb"),
    "079": HarmonizationProfile("079", "template", "contour", "satb"),
}


def profile_for_method(method_id: str) -> Optional[HarmonizationProfile]:
    return HARMONY_PROFILES.get(method_id)


def plan_from_method(method_id: str, key: str, section_names: Sequence[str],
                     bars_per: Sequence[int], style: str = "", seed: int = 0,
                     phase1=None) -> HarmonyPlan:
    """Derive a HarmonyPlan from a composition method (P1).

    For ``source="method"`` methods (001/002/010/023) this re-runs the method's
    characteristic process over CHORD space — Markov transition weights -> degree
    walk, tendency corridor -> harmonic band, skeleton strong/weak -> I vs
    passing — then forces a V->I cadence. The phase-1 RawNote cloud encodes
    MELODY (a pitch_index walk, not a progression), so the builders re-apply the
    method's process to degree space rather than reverse-engineer a progression
    from a melodic walk (that reverse-engineering is lossy + register-dependent).

    For ``source="template"`` methods (rhythm/contour: 012/018/040/079/003) the
    phase-1 has no harmonic content, so this falls back to the profile's
    template harmoniser — the "without phase-1" path.
    """
    prof = profile_for_method(method_id)
    if prof is None:
        raise KeyError(f"no harmonisation profile for method {method_id!r}")
    if prof.source != "method":
        return HARMONIZERS[prof.harmonizer]().plan(
            key, section_names, bars_per, style, seed)
    builder = _METHOD_PLAN_BUILDERS.get(method_id)
    if builder is None:
        raise NotImplementedError(
            f"plan_from_method for {method_id!r} ({prof.phase_semantics}) not built")
    degrees = builder(sum(bars_per), seed or 0)
    return _degrees_to_plan(degrees, key)

# -*- coding: utf-8 -*-
"""Instrument registry — musicom instruments as a real, importable package.

Loads every instrument's constants (MIDI_PROGRAM, ranges, articulations,
synthesis presets, production defaults) from the per-instrument .py files
into uniform `Instrument` objects. Exposes both module-style constants
(backwards compatible) and object-style access (VIOLIN.midi_program).

Usage:
    from instrument_registry import VIOLIN, PIANO, TRUMPET, ALL_INSTRUMENTS, by_name, by_program

    composer.add_voice("Violin", program=VIOLIN.midi_program, channel=0)
    inst = by_name("flute")            # → FLUTE
    inst = by_program(56)              # → TRUMPET (GM 56)
"""

import importlib
import importlib.util
import os
import sys

_INSTR_DIR = os.path.dirname(os.path.abspath(__file__))
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)

# module path (relative to Instruments dir) -> registry key
_INSTRUMENT_MODULES = {
    "Keys.clavi.clavi": "clavi",
    "Keys.honky_tonk.honky_tonk": "honky_tonk",
    "Strings.violin.violin": "violin",
    "Strings.harp.harp": "harp",
    "Strings.viola.viola": "viola",
    "Strings.cello.cello": "cello",
    "Strings.double_bass.double_bass": "double_bass",
    "Strings.pizzicato_strings.pizzicato_strings": "pizzicato_strings",
    "Strings.string_ensemble.string_ensemble": "string_ensemble",
    "Strings.tremolo_strings.tremolo_strings": "tremolo_strings",
    "Strings.string_ensemble_2.string_ensemble_2": "string_ensemble_2",
    "Keys.piano.piano": "piano",
    "Keys.electric_grand.electric_grand": "electric_grand",
    "Keys.organ.organ": "organ",
    "Keys.dulcimer.dulcimer": "dulcimer",
    "Keys.harpsichord.harpsichord": "harpsichord",
    "Keys.celesta.celesta": "celesta",
    "Brass.trumpet.trumpet": "trumpet",
    "Brass.trombone.trombone": "trombone",
    "Brass.french_horn.french_horn": "french_horn",
    "Brass.muted_trumpet.muted_trumpet": "muted_trumpet",
    "Brass.tuba.tuba": "tuba",
    "Brass.brass_section.brass_section": "brass_section",
    "Woodwind.piccolo.piccolo": "piccolo",
    "Woodwind.flute.flute": "flute",
    "Woodwind.clarinet.clarinet": "clarinet",
    "Woodwind.oboe.oboe": "oboe",
    "Woodwind.english_horn.english_horn": "english_horn",
    "Woodwind.bassoon.bassoon": "bassoon",
    "Woodwind.saxophone.saxophone": "saxophone",
    "Woodwind.tenor_sax.tenor_sax": "tenor_sax",
    "Guitar.acoustic.acoustic_guitar": "acoustic_guitar",
    "Guitar.steel_acoustic.steel_acoustic": "steel_acoustic",
    "Guitar.clean_electric.clean_electric": "clean_electric",
    "Guitar.muted_guitar.muted_guitar": "muted_guitar",
    "Guitar.jazz_guitar.jazz_guitar": "jazz_guitar",
    "Guitar.overdriven.overdriven": "overdriven",
    "Guitar.distortion_guitar.distortion_guitar": "distortion_guitar",
    "Guitar.guitar_harmonics.guitar_harmonics": "guitar_harmonics",
    "Percussion.drum_kit.drum_kit": "drum_kit",
    "Percussion.marimba.marimba": "marimba",
    "Percussion.steel_drums.steel_drums": "steel_drums",
    "Percussion.vibraphone.vibraphone": "vibraphone",
    "Percussion.glockenspiel.glockenspiel": "glockenspiel",
    "Percussion.music_box.music_box": "music_box",
    "Percussion.xylophone.xylophone": "xylophone",
    "Percussion.tubular_bells.tubular_bells": "tubular_bells",
    "Percussion.timpani.timpani": "timpani",
    "Percussion.woodblock.woodblock": "woodblock",
    "Percussion.melodic_tom.melodic_tom": "melodic_tom",
    "Keys.accordion.accordion": "accordion",
    "Keys.reed_organ.reed_organ": "reed_organ",
    "Keys.rhodes.rhodes": "rhodes",
    "Keys.electric_piano_2.electric_piano_2": "electric_piano_2",
    "Keys.drawbar_organ.drawbar_organ": "drawbar_organ",
    "Keys.rock_organ.rock_organ": "rock_organ",
    "Keys.percussive_organ.percussive_organ": "percussive_organ",
    "Keys.tango_accordion.tango_accordion": "tango_accordion",
    "World.sitar.sitar": "sitar",
    "World.koto.koto": "koto",
    "World.shamisen.shamisen": "shamisen",
    "World.kalimba.kalimba": "kalimba",
    "World.banjo.banjo": "banjo",
    "Woodwind.bagpipe.bagpipe": "bagpipe",
    "Woodwind.baritone_sax.baritone_sax": "baritone_sax",
    "Woodwind.harmonica.harmonica": "harmonica",
    "Woodwind.ocarina.ocarina": "ocarina",
    "World.shenai.shenai": "shenai",
    "World.fiddle.fiddle": "fiddle",
    "World.shakuhachi.shakuhachi": "shakuhachi",
    "World.taiko.taiko": "taiko",
    "World.agogo.agogo": "agogo",
    "World.tinkle_bell.tinkle_bell": "tinkle_bell",
    "World.pan_flute.pan_flute": "pan_flute",
    "Vocal.human_voice.human_voice": "human_voice",
    "Vocal.choir.choir": "choir",
    "Vocal.voice_like.voice_like_voice": "voice_like",
    "Woodwind.whistle.whistle": "whistle",
    "Woodwind.blown_bottle.blown_bottle": "blown_bottle",
    "Woodwind.soprano_sax.soprano_sax": "soprano_sax",
    "Bass.electric_bass.electric_bass": "electric_bass",
    "Bass.pick_bass.pick_bass": "pick_bass",
    "Bass.acoustic_bass.acoustic_bass": "acoustic_bass",
    "Bass.synth_bass_1.synth_bass_1": "synth_bass_1",
    "Bass.synth_bass_2.synth_bass_2": "synth_bass_2",
    "Bass.slap_bass.slap_bass": "slap_bass",
    "Bass.slap_bass_2.slap_bass_2": "slap_bass_2",
    "Bass.fretless_bass.fretless_bass": "fretless_bass",
    "Woodwind.recorder.recorder": "recorder",
    "Synth.synth_pad.synth_pad": "synth_pad",
    "Synth.polysynth_pad.polysynth_pad": "polysynth_pad",
    "Synth.synth_strings_1.synth_strings_1": "synth_strings_1",
    "Synth.synth_strings_2.synth_strings_2": "synth_strings_2",
    "Synth.synth_brass_1.synth_brass_1": "synth_brass_1",
    "Synth.synth_voice.synth_voice": "synth_voice",
    "Synth.calliope.calliope": "calliope",
    "Synth.warm_pad.warm_pad": "warm_pad",
    "Synth.synth_brass_2.synth_brass_2": "synth_brass_2",
    "Synth.choir_pad.choir_pad": "choir_pad",
    "Synth.orchestra_hit.orchestra_hit": "orchestra_hit",
    "Synth.lead_1_square.lead_1_square": "lead_1_square",
    "Synth.lead_2_sawtooth.lead_2_sawtooth": "lead_2_sawtooth",
    "Synth.bowed_pad.bowed_pad": "bowed_pad",
    "Synth.pad_6_metallic.pad_6_metallic": "pad_6_metallic",
    "Synth.charang.charang": "charang",
    "Synth.lead_4_chiff.lead_4_chiff": "lead_4_chiff",
    "Synth.pad_7_halo.pad_7_halo": "pad_7_halo",
    "Synth.pad_8_sweep.pad_8_sweep": "pad_8_sweep",
    "Synth.lead_6_voice.lead_6_voice": "lead_6_voice",
    "Synth.lead_7_fifths.lead_7_fifths": "lead_7_fifths",
    "Synth.glass_harmonica.glass_harmonica": "glass_harmonica",
    "Synth.lead_8_bass_lead.lead_8_bass_lead": "lead_8_bass_lead",
    "Percussion.synth_drum.synth_drum": "synth_drum",
    "Percussion.reverse_cymbal.reverse_cymbal": "reverse_cymbal",
    "Synth.heliotrope.heliotrope": "heliotrope",
    "Synth.bbd_glass.bbd_glass": "bbd_glass",
    "Percussion.chladni_plate.chladni_plate": "chladni_plate",
    "Synth.volt.volt": "volt",
    "Synth.aeolian.aeolian": "aeolian",
    "Synth.cymatic.cymatic": "cymatic",
    "Synth.aura_chime.aura_chime": "aura_chime",
    "Synth.flocksong.flocksong": "flocksong",
    "Synth.digital_ghost.digital_ghost": "digital_ghost",
    "Synth.anemophone.anemophone": "anemophone",
    "Synth.anukari_glass.anukari_glass": "anukari_glass",
    "Synth.vortex_fm.vortex_fm": "vortex_fm",
    "Synth.fulgur_vox.fulgur_vox": "fulgur_vox",
    "Percussion.crystal_marimba.crystal_marimba": "crystal_marimba",
    "Synth.aetherphone.aetherphone": "aetherphone",
    "Synth.nova_glint.nova_glint": "nova_glint",
    "Synth.baetylus.baetylus": "baetylus",
    "Synth.ferroflux.ferroflux": "ferroflux",
    "Percussion.svaram.svaram": "svaram",
}

_FIELDS = (
    "midi_program", "gm_name", "range_min", "range_max",
    "solo_range", "sweet_spot", "zones", "articulations",
    "synthesis", "modal_preset", "karplus_defaults", "fm_defaults",
    "polysynth_defaults",
    "bowed_defaults", "drum606_defaults", "tzfm_defaults", "synthesis_defaults",
    "noise_resonator_defaults",
    "struck_bar_defaults",
    "pipe_defaults",
    "motor_defaults", "string_ensemble_defaults",
    "xylophone_modes", "celesta_modes",
    "agogo_modes",
    "woodblock_modes",
    "melodic_tom_modes",
    "electric_grand_modes",
    "west_coast_defaults",
    "reverb_tail", "eq_body", "eq_presence", "eq_air", "pan",
    "stem_label",
)


# Humanization DNA per family: (timing_sigma_ms, velocity_sigma, layback_ms,
# duration_sigma). Timing in ms is tempo-correct when converted to ticks; a
# larger sigma = looser player. Layback > 0 = this role sits slightly behind
# the grid (bass/brass lag; drums anchor). See transformers/humanize.py.
HUMANIZE_DNA_FAMILY = {
    "Strings":    (10.0, 6.0, 2.0, 0.03),
    "Woodwind":   (8.0, 7.0, 1.0, 0.02),
    "Brass":      (7.0, 8.0, 4.0, 0.02),
    "Percussion": (2.5, 5.0, 0.0, 0.01),
    "Keys":       (6.0, 5.0, 0.0, 0.015),
    "Guitar":     (6.0, 6.0, 1.0, 0.02),
    "Bass":       (5.0, 4.0, 8.0, 0.01),
    "Vocal":      (9.0, 8.0, 0.0, 0.03),
    "Synth":      (3.0, 4.0, 0.0, 0.01),
    "World":      (8.0, 6.0, 1.0, 0.02),
}
HUMANIZE_DNA_DEFAULT = (7.0, 6.0, 0.0, 0.02)


class Instrument:
    """Uniform view over an instrument's constants."""

    def __init__(self, name, family, module):
        self.name = name
        self.family = family
        self.module_path = module.__name__ if hasattr(module, "__name__") else str(module)
        for f in _FIELDS:
            setattr(self, f, getattr(module, f.upper(), None))

    @property
    def program(self):
        return self.midi_program

    @property
    def humanize_dna(self):
        """(timing_sigma_ms, velocity_sigma, layback_ms, duration_sigma).

        Rhythm-section roles keep their functional timing: drums anchor the
        grid (2 ms / 0 layback), bass lays back (8 ms). Melodic voices return
        ``None`` for timing_sigma_ms and layback_ms so the STYLE governs the
        genre's tightness (groove = locked, organic = loose); they keep only
        velocity + duration character. ``profile_for_style`` ignores ``None``
        entries, letting the style value win.
        """
        fam = HUMANIZE_DNA_FAMILY.get(self.family, HUMANIZE_DNA_DEFAULT)
        name = (self.name or "").lower()
        if "drum" in name or "kit" in name or "percussion" in name:
            return (2.0, 4.0, 0.0, 0.008)       # drums anchor the grid
        if "bass" in name:                      # double bass / electric bass lay back
            return (fam[0], fam[1], 8.0, fam[3])
        if "voice" in name or "vocal" in name or "singing" in name:
            return (None, 9.0, None, 0.04)      # voice: style governs timing/layback
        return (None, fam[1], None, fam[3])     # melodic: style governs timing/layback

    def in_range(self, midi_note):
        if self.range_min is None or self.range_max is None:
            return True
        return self.range_min <= midi_note <= self.range_max

    def in_sweet_spot(self, midi_note):
        if self.sweet_spot:
            return self.sweet_spot[0] <= midi_note <= self.sweet_spot[1]
        return self.in_range(midi_note)

    def __repr__(self):
        return (f"<Instrument {self.name} (family={self.family}, "
                f"program={self.midi_program}, range={self.range_min}-{self.range_max})>")


def _load_module(mod_path):
    """Import a dotted module path relative to Instruments dir."""
    try:
        return importlib.import_module(mod_path)
    except ImportError:
        full = os.path.join(_INSTR_DIR, mod_path.replace(".", os.sep) + ".py")
        spec = importlib.util.spec_from_file_location(mod_path, full)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load instrument module {mod_path} from {full}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod


def _member_module(base_mod, spec):
    """Build a module-like namespace for one voice-like family member.

    The Instrument class reads uppercase constants off a module object; a
    family member shares the base module's defaults (zones, articulations,
    synthesis engine, production EQ) but overrides its own program / name /
    stem / range / sweet spot, and sets SYNTHESIS_DEFAULTS["instrument"] to
    its engine key so rendering routes to the right VoiceLikeInstrument.
    """
    import types

    m = types.SimpleNamespace()
    m.MIDI_PROGRAM = spec["midi_program"]
    m.GM_NAME = spec["label"]
    m.STEM_LABEL = spec["stem_label"]
    m.RANGE_MIN = spec["range_min"]
    m.RANGE_MAX = spec["range_max"]
    m.SOLO_RANGE = spec["sweet_spot"]
    m.SWEET_SPOT = spec["sweet_spot"]
    m.ZONES = getattr(base_mod, "ZONES", None)
    m.ARTICULATIONS = getattr(base_mod, "ARTICULATIONS", None)
    m.SYNTHESIS = getattr(base_mod, "SYNTHESIS", None)
    defaults = dict(getattr(base_mod, "SYNTHESIS_DEFAULTS", {}) or {})
    defaults["instrument"] = spec["engine"]
    m.SYNTHESIS_DEFAULTS = defaults
    m.MODAL_PRESET = getattr(base_mod, "MODAL_PRESET", None)
    m.KARPLUS_DEFAULTS = getattr(base_mod, "KARPLUS_DEFAULTS", None)
    m.FM_DEFAULTS = getattr(base_mod, "FM_DEFAULTS", None)
    m.BOWED_DEFAULTS = getattr(base_mod, "BOWED_DEFAULTS", None)
    m.DRUM606_DEFAULTS = getattr(base_mod, "DRUM606_DEFAULTS", None)
    m.MOTOR_DEFAULTS = getattr(base_mod, "MOTOR_DEFAULTS", None)
    m.REVERB_TAIL = getattr(base_mod, "REVERB_TAIL", None)
    m.EQ_BODY = getattr(base_mod, "EQ_BODY", None)
    m.EQ_PRESENCE = getattr(base_mod, "EQ_PRESENCE", None)
    m.EQ_AIR = getattr(base_mod, "EQ_AIR", None)
    m.PAN = getattr(base_mod, "PAN", None)
    return m


def _load_all():
    instruments = {}
    for mod_path, key in _INSTRUMENT_MODULES.items():
        family = mod_path.split(".")[0]
        mod = _load_module(mod_path)
        human = getattr(mod, "GM_NAME", None)
        if family == "Percussion" and key == "drum_kit":
            human = "Drum Kit"
        if not human:
            human = key.replace("_", " ").title()
        instruments[key] = Instrument(human, family, mod)

        # Voice-like family: register each member individually (kazoo,
        # jaw_harp, singing_saw, ...) in addition to the `voice_like` umbrella.
        fam = getattr(mod, "FAMILY", None)
        if isinstance(fam, dict):
            for member_key, spec in fam.items():
                if member_key == key:
                    continue
                instruments[member_key] = Instrument(
                    spec["label"], family, _member_module(mod, spec))
    return instruments


ALL_INSTRUMENTS = _load_all()

# Convenience: uppercase short names
VIOLIN = ALL_INSTRUMENTS["violin"]
HARP = ALL_INSTRUMENTS["harp"]
VIOLA = ALL_INSTRUMENTS["viola"]
CELLO = ALL_INSTRUMENTS["cello"]
DOUBLE_BASS = ALL_INSTRUMENTS["double_bass"]
CLAVI = ALL_INSTRUMENTS["clavi"]
PIANO = ALL_INSTRUMENTS["piano"]
ELECTRIC_GRAND = ALL_INSTRUMENTS["electric_grand"]
ORGAN = ALL_INSTRUMENTS["organ"]
DULCIMER = ALL_INSTRUMENTS["dulcimer"]
HARPSICHORD = ALL_INSTRUMENTS["harpsichord"]
CELESTA = ALL_INSTRUMENTS["celesta"]
ACCORDION = ALL_INSTRUMENTS["accordion"]
TANGO_ACCORDION = ALL_INSTRUMENTS["tango_accordion"]
REED_ORGAN = ALL_INSTRUMENTS["reed_organ"]
RHODES = ALL_INSTRUMENTS["rhodes"]
ELECTRIC_PIANO_2 = ALL_INSTRUMENTS["electric_piano_2"]
DRAWBAR_ORGAN = ALL_INSTRUMENTS["drawbar_organ"]
ROCK_ORGAN = ALL_INSTRUMENTS["rock_organ"]
PERCUSSIVE_ORGAN = ALL_INSTRUMENTS["percussive_organ"]
HONKY_TONK = ALL_INSTRUMENTS["honky_tonk"]
TRUMPET = ALL_INSTRUMENTS["trumpet"]
TROMBONE = ALL_INSTRUMENTS["trombone"]
FRENCH_HORN = ALL_INSTRUMENTS["french_horn"]
MUTED_TRUMPET = ALL_INSTRUMENTS["muted_trumpet"]
TUBA = ALL_INSTRUMENTS["tuba"]
BRASS_SECTION = ALL_INSTRUMENTS["brass_section"]
FLUTE = ALL_INSTRUMENTS["flute"]
CLARINET = ALL_INSTRUMENTS["clarinet"]
OBOE = ALL_INSTRUMENTS["oboe"]
ENGLISH_HORN = ALL_INSTRUMENTS["english_horn"]
BASSOON = ALL_INSTRUMENTS["bassoon"]
SAXOPHONE = ALL_INSTRUMENTS["saxophone"]
TENOR_SAX = ALL_INSTRUMENTS["tenor_sax"]
ACOUSTIC_GUITAR = ALL_INSTRUMENTS["acoustic_guitar"]
DRUM_KIT = ALL_INSTRUMENTS["drum_kit"]
MARIMBA = ALL_INSTRUMENTS["marimba"]
STEEL_DRUMS = ALL_INSTRUMENTS["steel_drums"]
SITAR = ALL_INSTRUMENTS["sitar"]
STEEL_ACOUSTIC = ALL_INSTRUMENTS["steel_acoustic"]
CLEAN_ELECTRIC = ALL_INSTRUMENTS["clean_electric"]
JAZZ_GUITAR = ALL_INSTRUMENTS["jazz_guitar"]
MUTED_GUITAR = ALL_INSTRUMENTS["muted_guitar"]
OVERDRIVEN_GUITAR = ALL_INSTRUMENTS["overdriven"]
DISTORTION_GUITAR = ALL_INSTRUMENTS["distortion_guitar"]
GUITAR_HARMONICS = ALL_INSTRUMENTS["guitar_harmonics"]
VIBRAPHONE = ALL_INSTRUMENTS["vibraphone"]
SITAR = ALL_INSTRUMENTS["sitar"]
KOTO = ALL_INSTRUMENTS["koto"]
SHAMISEN = ALL_INSTRUMENTS["shamisen"]
KALIMBA = ALL_INSTRUMENTS["kalimba"]
BANJO = ALL_INSTRUMENTS["banjo"]
BAGPIPE = ALL_INSTRUMENTS["bagpipe"]
BARITONE_SAX = ALL_INSTRUMENTS["baritone_sax"]
HARMONICA = ALL_INSTRUMENTS["harmonica"]
MUSIC_BOX = ALL_INSTRUMENTS["music_box"]
OCARINA = ALL_INSTRUMENTS["ocarina"]
SHENAI = ALL_INSTRUMENTS["shenai"]
FIDDLE = ALL_INSTRUMENTS["fiddle"]
SHAKUCHACHI = ALL_INSTRUMENTS["shakuhachi"]
TIMPANI = ALL_INSTRUMENTS["timpani"]
XYLOPHONE = ALL_INSTRUMENTS["xylophone"]
GLOCKENSPIEL = ALL_INSTRUMENTS["glockenspiel"]
TUBULAR_BELLS = ALL_INSTRUMENTS["tubular_bells"]
PICCOLO = ALL_INSTRUMENTS["piccolo"]
TAIKO = ALL_INSTRUMENTS["taiko"]
WOODBLOCK = ALL_INSTRUMENTS["woodblock"]
MELODIC_TOM = ALL_INSTRUMENTS["melodic_tom"]
AGOGO = ALL_INSTRUMENTS["agogo"]
TINKLE_BELL = ALL_INSTRUMENTS["tinkle_bell"]
HUMAN_VOICE = ALL_INSTRUMENTS["human_voice"]
CHOIR = ALL_INSTRUMENTS["choir"]
PAN_FLUTE = ALL_INSTRUMENTS["pan_flute"]
WHISTLE = ALL_INSTRUMENTS["whistle"]
BLOWN_BOTTLE = ALL_INSTRUMENTS["blown_bottle"]
SOPRANO_SAX = ALL_INSTRUMENTS["soprano_sax"]
ELECTRIC_BASS = ALL_INSTRUMENTS["electric_bass"]
PICK_BASS = ALL_INSTRUMENTS["pick_bass"]
ACOUSTIC_BASS = ALL_INSTRUMENTS["acoustic_bass"]
SYNTH_BASS_1 = ALL_INSTRUMENTS["synth_bass_1"]
SYNTH_BASS_2 = ALL_INSTRUMENTS["synth_bass_2"]
SLAP_BASS = ALL_INSTRUMENTS["slap_bass"]
SLAP_BASS_2 = ALL_INSTRUMENTS["slap_bass_2"]
FRETLESS_BASS = ALL_INSTRUMENTS["fretless_bass"]
RECORDER = ALL_INSTRUMENTS["recorder"]
PIZZICATO_STRINGS = ALL_INSTRUMENTS["pizzicato_strings"]
STRING_ENSEMBLE = ALL_INSTRUMENTS["string_ensemble"]
STRING_ENSEMBLE_2 = ALL_INSTRUMENTS["string_ensemble_2"]
TREMOLO_STRINGS = ALL_INSTRUMENTS["tremolo_strings"]
SYNTH_PAD = ALL_INSTRUMENTS["synth_pad"]
POLYSYNTH_PAD = ALL_INSTRUMENTS["polysynth_pad"]
SYNTH_STRINGS_1 = ALL_INSTRUMENTS["synth_strings_1"]
SYNTH_STRINGS_2 = ALL_INSTRUMENTS["synth_strings_2"]
SYNTH_BRASS_1 = ALL_INSTRUMENTS["synth_brass_1"]
SYNTH_BRASS_2 = ALL_INSTRUMENTS["synth_brass_2"]
SYNTH_VOICE = ALL_INSTRUMENTS["synth_voice"]
CALIOPE = ALL_INSTRUMENTS["calliope"]
WARM_PAD = ALL_INSTRUMENTS["warm_pad"]
CHOIR_PAD = ALL_INSTRUMENTS["choir_pad"]
ORCHESTRA_HIT = ALL_INSTRUMENTS["orchestra_hit"]
LEAD_1_SQUARE = ALL_INSTRUMENTS["lead_1_square"]
LEAD_2_SAWTOOTH = ALL_INSTRUMENTS["lead_2_sawtooth"]
BOWED_PAD = ALL_INSTRUMENTS["bowed_pad"]
PAD_6_METALLIC = ALL_INSTRUMENTS["pad_6_metallic"]
LEAD_4_CHIFF = ALL_INSTRUMENTS["lead_4_chiff"]
CHARANG = ALL_INSTRUMENTS["charang"]
PAD_7_HALO = ALL_INSTRUMENTS["pad_7_halo"]
PAD_8_SWEEP = ALL_INSTRUMENTS["pad_8_sweep"]
LEAD_6_VOICE = ALL_INSTRUMENTS["lead_6_voice"]
LEAD_7_FIFTHS = ALL_INSTRUMENTS["lead_7_fifths"]
LEAD_8_BASS_LEAD = ALL_INSTRUMENTS["lead_8_bass_lead"]
GLASS_HARMONICA = ALL_INSTRUMENTS["glass_harmonica"]
SYNTH_DRUM = ALL_INSTRUMENTS["synth_drum"]
REVERSE_CYMBAL = ALL_INSTRUMENTS["reverse_cymbal"]
HELIOTROPE = ALL_INSTRUMENTS["heliotrope"]
BBD_GLASS = ALL_INSTRUMENTS["bbd_glass"]
VOLT = ALL_INSTRUMENTS["volt"]
AEOLIAN = ALL_INSTRUMENTS["aeolian"]
CYMATIC = ALL_INSTRUMENTS["cymatic"]
AURA_CHIME = ALL_INSTRUMENTS["aura_chime"]
FLOCKSONG = ALL_INSTRUMENTS["flocksong"]
DIGITAL_GHOST = ALL_INSTRUMENTS["digital_ghost"]
ANUKARI_GLASS = ALL_INSTRUMENTS["anukari_glass"]
# Voice-like family — one instrument per non-vocal source. The `voice_like`
# key is the umbrella (vox humana); each member is also addressable directly.
VOICE_LIKE = ALL_INSTRUMENTS["voice_like"]
VOX_HUMANA = ALL_INSTRUMENTS["vox_humana"]
KAZOO = ALL_INSTRUMENTS["kazoo"]
JAW_HARP = ALL_INSTRUMENTS["jaw_harp"]
DIDGERIDOO = ALL_INSTRUMENTS["didgeridoo"]
SINGING_SAW = ALL_INSTRUMENTS["singing_saw"]
TALKBOX = ALL_INSTRUMENTS["talkbox"]
ANUKARI_GLASS = ALL_INSTRUMENTS["anukari_glass"]
VORTEX_FM = ALL_INSTRUMENTS["vortex_fm"]
FULGUR_VOX = ALL_INSTRUMENTS["fulgur_vox"]


CRYSTAL_MARIMBA = ALL_INSTRUMENTS["crystal_marimba"]

# Novel PM-synthesis shimmer pad
AETHERPHONE = ALL_INSTRUMENTS["aetherphone"]

# First TZFM instrument — golden-ratio through-zero FM shimmer lead/pad
NOVA_GLINT = ALL_INSTRUMENTS["nova_glint"]

# West Coast wavefolded bass/pad — Ferroflux
FERROFLUX = ALL_INSTRUMENTS["ferroflux"]

# Stopped-stone flue pipe aerophone — Baetylus
BAETYLUS = ALL_INSTRUMENTS["baetylus"]

# Physically-modeled Tibetan singing bowl — Svaram
SVARAM = ALL_INSTRUMENTS["svaram"]

# Wind-driven aeolian pipe — Anemophone
ANEMOPHONE = ALL_INSTRUMENTS["anemophone"]

#: Registry keys whose audio must come from VoiceLikeInstrument, not FluidSynth.
VOICE_LIKE_KEYS = (
    "voice_like", "vox_humana", "kazoo", "jaw_harp",
    "didgeridoo", "singing_saw", "talkbox",
)


def by_name(name):
    """Look up an instrument by case-insensitive name."""
    key = name.strip().lower().replace(" ", "_").replace("-", "_")
    if key in ALL_INSTRUMENTS:
        return ALL_INSTRUMENTS[key]
    for inst in ALL_INSTRUMENTS.values():
        if inst.gm_name and inst.gm_name.lower() == name.strip().lower():
            return inst
        if inst.name.lower() == name.strip().lower():
            return inst
    raise KeyError(f"No instrument named {name!r}. Available: {sorted(ALL_INSTRUMENTS)}")


def by_program(program):
    """Look up an instrument by GM program number."""
    for inst in ALL_INSTRUMENTS.values():
        if inst.midi_program == program:
            return inst
    raise KeyError(f"No instrument with program {program}. Available programs: "
                   f"{sorted(i.midi_program for i in ALL_INSTRUMENTS.values())}")


def registry_table():
    """Markdown registry table, auto-generated from loaded instruments."""
    lines = [
        "| Family | Instrument | Program | Range | Role |",
        "|---|---|---|---|---|",
    ]
    for inst in sorted(ALL_INSTRUMENTS.values(), key=lambda i: (i.family, i.name)):
        low = inst.name.lower()
        if low in ("double bass", "tuba", "trombone", "cello"):
            role = "bass, counter, accent, harmony"
        elif low == "violin":
            role = "lead, counter, accent"
        elif low == "pizzicato strings":
            role = "rhythm, ostinato, bass, accompaniment, countermelody, accent"
        elif low == "string ensemble 1":
            role = "harmony, pad, melody, countermelody, accent"
        elif low == "string ensemble 2":
            role = "pad, harmony, texture, melody, countermelody, accent"
        elif low == "tremolo strings":
            role = "accent, tension, texture, harmony, pad, countermelody"
        elif low == "orchestral harp":
            role = "harmony, arpeggio, glissando, melody, countermelody, accent"
        elif low == "piano":
            role = "harmony, melody, bass, rhythm"
        elif low == "church organ":
            role = "harmony, pad, bass, rhythm, accent"
        elif low == "drawbar organ":
            role = "harmony, pad, comp, lead, bass, rhythm, drone, accent"
        elif low == "rock organ":
            role = "lead, rhythm, harmony, comp, pad, bass, accent, drone"
        elif low == "percussive organ":
            role = "comp, rhythm, harmony, pad, lead, bass, accent, drone"
        elif low == "dulcimer":
            role = "lead, melody, ornament, rhythm, harmony"
        elif low == "honky-tonk piano":
            role = "rhythm, harmony, melody, bass, ornament, color"
        elif low == "harpsichord":
            role = "harmony, continuo, melody, ornament, countermelody, accent"
        elif low == "celesta":
            role = "lead, melody, ornament, arpeggio, countermelody, accent"
        elif low == "accordion":
            role = "harmony, melody, bass, rhythm, ornament"
        elif low == "tango accordion":
            role = "lead, melody, ornament, harmony, accent, pad"
        elif low == "reed organ":
            role = "harmony, pad, melody, drone, ornament"
        elif low == "alto saxophone":
            role = "lead, countermelody, accent, harmony"
        elif low == "tenor saxophone":
            role = "lead, countermelody, accent, harmony"
        elif low == "english horn":
            role = "lead, countermelody, melody, harmony, accent"
        elif low == "muted trumpet":
            role = "lead, countermelody, accent, fanfare, ornament"
        elif low == "brass section":
            role = "lead, accent, fanfare, counter, harmony, pad"
        elif low == "french horn":
            role = "lead, countermelody, melody, harmony, accent"
        elif low == "drum kit":
            role = "rhythm, groove, accent"
        elif low == "marimba":
            role = "lead, melody, accent, countermelody, harmony"
        elif low == "steel drums":
            role = "lead, melody, accent, countermelody, harmony, rhythm"
        elif low == "crystal marimba":
            role = "lead, melody, ornament, accent, countermelody"
        elif low == "svaram":
            role = "pad, accent, harmony, drone, texture"
        elif low == "vibraphone":
            role = "lead, melody, harmony, countermelody, accent"
        elif low == "sitar":
            role = "lead, melody, ornament, drone"
        elif low == "koto":
            role = "lead, melody, ornament, drone, harmony"
        elif low == "shamisen":
            role = "lead, melody, ornament, drone, countermelody"
        elif low == "kalimba":
            role = "lead, melody, ornament, drone, harmony"
        elif low == "banjo":
            role = "lead, melody, ornament, rhythm, accent"
        elif low == "bagpipe":
            role = "lead, melody, ornament, drone, accent"
        elif low == "baritone saxophone":
            role = "bass, harmony, accent, lead, countermelody"
        elif low == "shenai":
            role = "lead, melody, ornament, drone, accent"
        elif low == "fiddle":
            role = "lead, melody, ornament, countermelody, accent"
        elif low == "shakuhachi":
            role = "lead, melody, ornament, drone, accent"
        elif low == "timpani":
            role = "accent, rhythm, bass, drone"
        elif low == "xylophone":
            role = "lead, melody, ornament, accent, countermelody"
        elif low == "glockenspiel":
            role = "lead, melody, ornament, accent, countermelody"
        elif low == "piccolo":
            role = "lead, melody, ornament, accent, countermelody"
        elif low == "blown bottle":
            role = "lead, melody, ornament, accent, texture"
        elif low == "taiko drum":
            role = "accent, rhythm, drone, ornament"
        elif low == "agogo":
            role = "rhythm, accent, ornament, drone"
        elif low == "woodblock":
            role = "rhythm, accent, ornament, color"
        elif low == "melodic tom":
            role = "rhythm, accent, ornament, color"
        elif low == "human voice":
            role = "lead, melody, countermelody"
        elif low == "choir aahs":
            role = "pad, harmony, melody, countermelody, anthem, texture"
        elif low == "soprano saxophone":
            role = "lead, countermelody, ornament, accent"
        elif low == "electric grand piano":
            role = "harmony, melody, bass, rhythm, accent, color"
        elif low == "electric piano 1":
            role = "harmony, melody, bass, accent, color"
        elif low == "electric piano 2":
            role = "harmony, melody, bass, accent, color"
        elif low == "electric bass (finger)":
            role = "bass, rhythm, countermelody, accent"
        elif low == "electric bass (pick)":
            role = "bass, rhythm, groove, countermelody, accent"
        elif low == "acoustic bass":
            role = "bass, rhythm, countermelody, accent, melody"
        elif low == "synth bass 1":
            role = "bass, rhythm, groove, accent"
        elif low == "synth bass 2":
            role = "bass, rhythm, groove, accent, lead"
        elif low == "slap bass 1":
            role = "bass, rhythm, groove, accent, ornament, lead"
        elif low == "slap bass 2":
            role = "bass, rhythm, groove, accent, ornament, lead"
        elif low == "fretless bass":
            role = "bass, melody, countermelody, groove, slide, color"
        elif low == "recorder":
            role = "lead, melody, ornament, countermelody, accent"
        elif low == "acoustic guitar (steel)":
            role = "harmony, rhythm, strum, lead, melody, ornament, countermelody"
        elif low == "electric guitar (clean)":
            role = "harmony, rhythm, strum, lead, melody, ornament, countermelody, accent"
        elif low == "electric guitar (jazz)":
            role = "harmony, rhythm, comp, lead, melody, ornament, countermelody, accent"
        elif low == "electric guitar (muted)":
            role = "rhythm, comp, groove, accent, texture, melody"
        elif low == "overdriven guitar":
            role = "lead, melody, accent, rhythm, strum, countermelody"
        elif low == "distortion guitar":
            role = "lead, melody, accent, rhythm, power-chord strum, countermelody"
        elif low == "guitar harmonics":
            role = "lead, melody, ornament, texture, accent, countermelody"
        elif low == "pad 1 (new age)":
            role = "pad, harmony, texture, drone, accent"
        elif low == "pad 2 (warm)":
            role = "pad, harmony, texture, drone, accent"
        elif low == "pad 3 (polysynth)":
            role = "pad, harmony, texture, drone, accent"
        elif low == "pad 4 (choir)":
            role = "pad, harmony, texture, drone, accent, chordal"
        elif low == "synth strings 1":
            role = "pad, harmony, texture, drone, lead, countermelody, accent"
        elif low == "synth strings 2":
            role = "pad, harmony, texture, drone, swell, countermelody"
        elif low == "synth brass 1":
            role = "lead, harmony, accent, stab, pad, countermelody"
        elif low == "synth voice":
            role = "lead, melody, harmony, pad, countermelody, accent"
        elif low == "lead 1 (square)":
            role = "lead, melody, accent, ornament, countermelody, texture"
        elif low == "lead 2 (sawtooth)":
            role = "lead, melody, accent, ornament, countermelody, texture"
        elif low == "lead 3 (calliope)":
            role = "lead, melody, ornament, accent, countermelody"
        elif low == "orchestra hit":
            role = "accent, stab, rhythm, punctuation, texture, lead"
        elif low == "pad 5 (bowed)":
            role = "pad, harmony, texture, drone, accent, shimmer"
        elif low == "pad 6 (metallic)":
            role = "pad, harmony, texture, drone, accent, fx"
        elif low == "pad 7 (halo)":
            role = "pad, harmony, texture, drone, accent, shimmer"
        elif low == "aura chime":
            role = "pad, texture, drone, atmosphere, shimmer, fx"
        elif low == "flocksong":
            role = "pad, texture, drone, atmosphere, shimmer, fx"
        elif low == "digital ghost":
            role = "lead, counter, accent, fx, melody"
        else:
            role = "lead, harmony, accent"
        rng = f"{inst.range_min}–{inst.range_max}" if inst.range_min else "-"
        lines.append(f"| {inst.family} | {inst.name} | {inst.midi_program} | {rng} | {role} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(registry_table())
    print()
    print("Verification:")
    print("  VIOLIN.midi_program =", VIOLIN.midi_program)
    print("  ORGAN.midi_program =", ORGAN.midi_program, "(Church Organ, GM19)")
    print("  DULCIMER.midi_program =", DULCIMER.midi_program, "(should be 15)")
    print("  by_name('dulcimer') =", by_name("dulcimer"))
    print("  by_program(15) =", by_program(15))
    print("  DULCIMER.in_sweet_spot(69) =", DULCIMER.in_sweet_spot(69))
    print("  TRUMPET.midi_program =", TRUMPET.midi_program, "(should be 56)")
    print("  by_name('double bass') =", by_name("double bass"))
    print("  by_program(56) =", by_program(56))
    print("  FLUTE.in_sweet_spot(72) =", FLUTE.in_sweet_spot(72))
    print("  SITAR.midi_program =", SITAR.midi_program, "(should be 104)")
    print("  by_name('sitar') =", by_name("sitar"))
    print("  by_program(104) =", by_program(104))
    print("  SITAR.in_sweet_spot(69) =", SITAR.in_sweet_spot(69))
    print("  STEEL_ACOUSTIC.midi_program =", STEEL_ACOUSTIC.midi_program, "(should be 25)")
    print("  by_name('steel acoustic') =", by_name("steel acoustic"))
    print("  by_program(25) =", by_program(25))
    print("  STEEL_ACOUSTIC.in_sweet_spot(65) =", STEEL_ACOUSTIC.in_sweet_spot(65))
    print("  KOTO.midi_program =", KOTO.midi_program, "(should be 107)")
    print("  by_name('koto') =", by_name("koto"))
    print("  by_program(107) =", by_program(107))
    print("  KOTO.in_sweet_spot(69) =", KOTO.in_sweet_spot(69))
    print("  TREMOLO_STRINGS.midi_program =", TREMOLO_STRINGS.midi_program, "(should be 44)")
    print("  by_name('tremolo strings') =", by_name("tremolo strings"))
    print("  by_program(44) =", by_program(44))
    print("  TREMOLO_STRINGS.in_sweet_spot(72) =", TREMOLO_STRINGS.in_sweet_spot(72))
    print("  SHAMISEN.midi_program =", SHAMISEN.midi_program, "(should be 106)")
    print("  by_name('shamisen') =", by_name("shamisen"))
    print("  by_program(106) =", by_program(106))
    print("  SHAMISEN.in_sweet_spot(69) =", SHAMISEN.in_sweet_spot(69))
    print("  KALIMBA.midi_program =", KALIMBA.midi_program, "(should be 108)")
    print("  by_name('kalimba') =", by_name("kalimba"))
    print("  by_program(108) =", by_program(108))
    print("  KALIMBA.in_sweet_spot(69) =", KALIMBA.in_sweet_spot(69))
    print("  BANJO.midi_program =", BANJO.midi_program, "(should be 105)")
    print("  by_name('banjo') =", by_name("banjo"))
    print("  by_program(105) =", by_program(105))
    print("  BANJO.in_sweet_spot(69) =", BANJO.in_sweet_spot(69))
    print("  BAGPIPE.midi_program =", BAGPIPE.midi_program, "(should be 109)")
    print("  by_name('bagpipe') =", by_name("bagpipe"))
    print("  by_program(109) =", by_program(109))
    print("  BAGPIPE.in_sweet_spot(62) =", BAGPIPE.in_sweet_spot(62))
    print("  HARMONICA.midi_program =", HARMONICA.midi_program, "(should be 22)")
    print("  by_name('harmonica') =", by_name("harmonica"))
    print("  by_program(22) =", by_program(22))
    print("  HARMONICA.in_sweet_spot(69) =", HARMONICA.in_sweet_spot(69))
    print("  STEEL_DRUMS.midi_program =", STEEL_DRUMS.midi_program, "(should be 114)")
    print("  by_name('steel drums') =", by_name("steel drums"))
    print("  by_program(114) =", by_program(114))
    print("  STEEL_DRUMS.in_sweet_spot(69) =", STEEL_DRUMS.in_sweet_spot(69))
    print("  FIDDLE.midi_program =", FIDDLE.midi_program, "(should be 110)")
    print("  by_name('fiddle') =", by_name("fiddle"))
    print("  by_program(110) =", by_program(110))
    print("  FIDDLE.in_sweet_spot(69) =", FIDDLE.in_sweet_spot(69))
    print("  SHAKUCHACHI.midi_program =", SHAKUCHACHI.midi_program, "(should be 77)")
    print("  by_name('shakuhachi') =", by_name("shakuhachi"))
    print("  by_program(77) =", by_program(77))
    print("  SHAKUCHACHI.in_sweet_spot(74) =", SHAKUCHACHI.in_sweet_spot(74))
    print("  TIMPANI.midi_program =", TIMPANI.midi_program, "(should be 47)")
    print("  by_name('timpani') =", by_name("timpani"))
    print("  by_program(47) =", by_program(47))
    print("  TIMPANI.in_sweet_spot(45) =", TIMPANI.in_sweet_spot(45))
    print("  VIBRAPHONE.midi_program =", VIBRAPHONE.midi_program, "(should be 11)")
    print("  by_name('vibraphone') =", by_name("vibraphone"))
    print("  by_program(11) =", by_program(11))
    print("  VIBRAPHONE.in_sweet_spot(69) =", VIBRAPHONE.in_sweet_spot(69))
    print("  HARP.midi_program =", HARP.midi_program, "(should be 46)")
    print("  by_name('harp') =", by_name("harp"))
    print("  by_name('orchestral harp') =", by_name("orchestral harp"))
    print("  CHOIR.midi_program =", CHOIR.midi_program, "(should be 52)")
    print("  by_name('choir') =", by_name("choir"))
    print("  by_name('choir aahs') =", by_name("choir aahs"))
    print("  by_program(52) =", by_program(52))
    print("  CHOIR.in_sweet_spot(64) =", CHOIR.in_sweet_spot(64))
    print("  CHOIR.in_sweet_spot(24) =", CHOIR.in_sweet_spot(24))
    print("  by_program(46) =", by_program(46))
    print("  HARP.in_sweet_spot(69) =", HARP.in_sweet_spot(69))
    print("  XYLOPHONE.midi_program =", XYLOPHONE.midi_program, "(should be 13)")
    print("  by_name('xylophone') =", by_name("xylophone"))
    print("  by_program(13) =", by_program(13))
    print("  XYLOPHONE.in_sweet_spot(72) =", XYLOPHONE.in_sweet_spot(72))
    print("  TAIKO.midi_program =", TAIKO.midi_program, "(should be 116)")
    print("  by_name('taiko') =", by_name("taiko"))
    print("  by_name('taiko drum') =", by_name("taiko drum"))
    print("  by_program(116) =", by_program(116))
    print("  TAIKO.in_sweet_spot(50) =", TAIKO.in_sweet_spot(50))
    print("  GLOCKENSPIEL.midi_program =", GLOCKENSPIEL.midi_program, "(should be 9)")
    print("  by_name('glockenspiel') =", by_name("glockenspiel"))
    print("  by_program(9) =", by_program(9))
    print("  GLOCKENSPIEL.in_sweet_spot(84) =", GLOCKENSPIEL.in_sweet_spot(84))
    print("  HARPSICHORD.midi_program =", HARPSICHORD.midi_program, "(should be 6)")
    print("  by_name('harpsichord') =", by_name("harpsichord"))
    print("  by_program(6) =", by_program(6))
    print("  HARPSICHORD.in_sweet_spot(69) =", HARPSICHORD.in_sweet_spot(69))
    print("  PICCOLO.midi_program =", PICCOLO.midi_program, "(should be 72)")
    print("  by_name('piccolo') =", by_name("piccolo"))
    print("  by_program(72) =", by_program(72))
    print("  PICCOLO.in_sweet_spot(88) =", PICCOLO.in_sweet_spot(88))
    print("  CELESTA.midi_program =", CELESTA.midi_program, "(should be 8)")
    print("  by_name('celesta') =", by_name("celesta"))
    print("  by_program(8) =", by_program(8))
    print("  CELESTA.in_sweet_spot(84) =", CELESTA.in_sweet_spot(84))
    print("  ACCORDION.midi_program =", ACCORDION.midi_program, "(should be 21)")
    print("  AGOGO.midi_program =", AGOGO.midi_program, "(should be 113)")
    print("  by_name('agogo') =", by_name("agogo"))
    print("  by_program(113) =", by_program(113))
    print("  AGOGO.in_sweet_spot(72) =", AGOGO.in_sweet_spot(72))
    print("  MUSIC_BOX.midi_program =", MUSIC_BOX.midi_program, "(should be 10)")
    print("  by_name('music box') =", by_name("music box"))
    print("  by_program(10) =", by_program(10))
    print("  MUSIC_BOX.in_sweet_spot(74) =", MUSIC_BOX.in_sweet_spot(74))
    print("  by_name('accordion') =", by_name("accordion"))
    print("  by_program(21) =", by_program(21))
    print("  ACCORDION.in_sweet_spot(69) =", ACCORDION.in_sweet_spot(69))
    print("  CLAVI.midi_program =", CLAVI.midi_program, "(should be 7)")
    print("  by_name('clavi') =", by_name("clavi"))
    print("  by_program(7) =", by_program(7))
    print("  CLAVI.in_sweet_spot(60) =", CLAVI.in_sweet_spot(60))
    print("  CLAVI.range_min =", CLAVI.range_min, "CLAVI.range_max =", CLAVI.range_max)
    print("  ENGLISH_HORN.midi_program =", ENGLISH_HORN.midi_program, "(should be 69)")
    print("  by_name('english horn') =", by_name("english horn"))
    print("  by_program(69) =", by_program(69))
    print("  ENGLISH_HORN.in_sweet_spot(65) =", ENGLISH_HORN.in_sweet_spot(65))
    print("  OCARINA.midi_program =", OCARINA.midi_program, "(should be 79)")
    print("  by_name('ocarina') =", by_name("ocarina"))
    print("  by_program(79) =", by_program(79))
    print("  OCARINA.in_sweet_spot(74) =", OCARINA.in_sweet_spot(74))
    print("  PAN_FLUTE.midi_program =", PAN_FLUTE.midi_program, "(should be 75)")
    print("  by_name('pan flute') =", by_name("pan flute"))
    print("  by_program(75) =", by_program(75))
    print("  PAN_FLUTE.in_sweet_spot(72) =", PAN_FLUTE.in_sweet_spot(72))
    print("  WHISTLE.midi_program =", WHISTLE.midi_program, "(should be 78)")
    print("  by_name('whistle') =", by_name("whistle"))
    print("  by_program(78) =", by_program(78))
    print("  WHISTLE.in_sweet_spot(72) =", WHISTLE.in_sweet_spot(72))
    print("  WHISTLE.in_sweet_spot(48) =", WHISTLE.in_sweet_spot(48))
    print("  RECORDER.midi_program =", RECORDER.midi_program, "(should be 74)")
    print("  by_name('recorder') =", by_name("recorder"))
    print("  by_program(74) =", by_program(74))
    print("  RECORDER.in_sweet_spot(79) =", RECORDER.in_sweet_spot(79))
    print("  RECORDER.in_sweet_spot(40) =", RECORDER.in_sweet_spot(40))
    print()
    print("  LEAD_1_SQUARE.midi_program =", LEAD_1_SQUARE.midi_program, "(should be 80)")
    print("  by_name('lead_1_square') =", by_name("lead_1_square"))
    print("  by_name('Lead 1 (square)') =", by_name("Lead 1 (square)"))
    print("  by_program(80) =", by_program(80))
    print("  LEAD_1_SQUARE.in_sweet_spot(72) =", LEAD_1_SQUARE.in_sweet_spot(72))
    print("  LEAD_1_SQUARE.in_sweet_spot(24) =", LEAD_1_SQUARE.in_sweet_spot(24))
    print()
    print("  TENOR_SAX.midi_program =", TENOR_SAX.midi_program, "(should be 66)")
    print("  by_name('tenor sax') =", by_name("tenor sax"))
    print("  by_program(66) =", by_program(66))
    print("  TENOR_SAX.in_sweet_spot(64) =", TENOR_SAX.in_sweet_spot(64))
    print("  TENOR_SAX.in_sweet_spot(30) =", TENOR_SAX.in_sweet_spot(30))
    print("  BARITONE_SAX.midi_program =", BARITONE_SAX.midi_program, "(should be 67)")
    print("  by_name('baritone sax') =", by_name("baritone sax"))
    print("  by_program(67) =", by_program(67))
    print("  BARITONE_SAX.in_sweet_spot(60) =", BARITONE_SAX.in_sweet_spot(60))
    print("  BARITONE_SAX.in_sweet_spot(30) =", BARITONE_SAX.in_sweet_spot(30))

    print("  MUTED_TRUMPET.midi_program =", MUTED_TRUMPET.midi_program, "(should be 59)")
    print("  by_name('muted trumpet') =", by_name("muted trumpet"))
    print("  by_program(59) =", by_program(59))
    print("  MUTED_TRUMPET.in_sweet_spot(69) =", MUTED_TRUMPET.in_sweet_spot(69))
    print("  SOPRANO_SAX.midi_program =", SOPRANO_SAX.midi_program, "(should be 64)")
    print("  by_name('soprano sax') =", by_name("soprano sax"))
    print("  by_program(64) =", by_program(64))
    print("  SOPRANO_SAX.in_sweet_spot(72) =", SOPRANO_SAX.in_sweet_spot(72))
    print("  SOPRANO_SAX.in_sweet_spot(50) =", SOPRANO_SAX.in_sweet_spot(50))
    print()
    print("=== Rhodes (Electric Piano 1, GM4) ===")
    print("  RHODES.midi_program =", RHODES.midi_program, "(should be 4)")
    print("  by_name('rhodes') =", by_name("rhodes"))
    print("  by_name('electric piano 1') =", by_name("electric piano 1"))
    print("  by_program(4) =", by_program(4))
    print("  RHODES.in_sweet_spot(69) =", RHODES.in_sweet_spot(69))
    print("  RHODES.in_sweet_spot(30) =", RHODES.in_sweet_spot(30))
    print("  RHODES.range_min =", RHODES.range_min, "RHODES.range_max =", RHODES.range_max)
    print("  RHODES.stem_label =", repr(RHODES.stem_label))
    print()
    print("=== Electric Piano 2 (DX7 FM Piano, GM5) ===")
    print("  ELECTRIC_PIANO_2.midi_program =", ELECTRIC_PIANO_2.midi_program, "(should be 5)")
    print("  by_name('electric piano 2') =", by_name("electric piano 2"))
    print("  by_program(5) =", by_program(5))
    print("  ELECTRIC_PIANO_2.in_sweet_spot(69) =", ELECTRIC_PIANO_2.in_sweet_spot(69))
    print("  ELECTRIC_PIANO_2.in_sweet_spot(30) =", ELECTRIC_PIANO_2.in_sweet_spot(30))
    print("  ELECTRIC_PIANO_2.range_min =", ELECTRIC_PIANO_2.range_min, "ELECTRIC_PIANO_2.range_max =", ELECTRIC_PIANO_2.range_max)
    print("  ELECTRIC_PIANO_2.stem_label =", repr(ELECTRIC_PIANO_2.stem_label))
    print()
    print("=== Reed Organ (Harmonium, GM20) ===")
    print("  REED_ORGAN.midi_program =", REED_ORGAN.midi_program, "(should be 20)")
    print("  by_name('reed organ') =", by_name("reed organ"))
    print("  by_program(20) =", by_program(20))
    print("  REED_ORGAN.in_sweet_spot(72) =", REED_ORGAN.in_sweet_spot(72))
    print("  REED_ORGAN.in_sweet_spot(30) =", REED_ORGAN.in_sweet_spot(30))
    print("  REED_ORGAN.range_min =", REED_ORGAN.range_min, "REED_ORGAN.range_max =", REED_ORGAN.range_max)
    print("  REED_ORGAN.stem_label =", repr(REED_ORGAN.stem_label))
    print()
    print("=== String Ensemble 1 (GM48) ===")
    print("  STRING_ENSEMBLE.midi_program =", STRING_ENSEMBLE.midi_program, "(should be 48)")
    print("  by_name('string ensemble') =", by_name("string ensemble"))
    print("  by_name('string ensemble 1') =", by_name("string ensemble 1"))
    print("  by_program(48) =", by_program(48))
    print("  STRING_ENSEMBLE.in_sweet_spot(72) =", STRING_ENSEMBLE.in_sweet_spot(72))
    print("  STRING_ENSEMBLE.in_sweet_spot(20) =", STRING_ENSEMBLE.in_sweet_spot(20))
    print("  STRING_ENSEMBLE.range_min =", STRING_ENSEMBLE.range_min, "STRING_ENSEMBLE.range_max =", STRING_ENSEMBLE.range_max)
    print("  STRING_ENSEMBLE.stem_label =", repr(STRING_ENSEMBLE.stem_label))
    print()

    print("=== Pizzicato Strings (GM45) ===")
    print("  PIZZICATO_STRINGS.midi_program =", PIZZICATO_STRINGS.midi_program, "(should be 45)")
    print("  by_name('pizzicato strings') =", by_name("pizzicato strings"))
    print("  by_program(45) =", by_program(45))
    print("  PIZZICATO_STRINGS.in_sweet_spot(64) =", PIZZICATO_STRINGS.in_sweet_spot(64))
    print("  PIZZICATO_STRINGS.in_sweet_spot(30) =", PIZZICATO_STRINGS.in_sweet_spot(30))
    print("  PIZZICATO_STRINGS.range_min =", PIZZICATO_STRINGS.range_min, "PIZZICATO_STRINGS.range_max =", PIZZICATO_STRINGS.range_max)
    print("  PIZZICATO_STRINGS.stem_label =", repr(PIZZICATO_STRINGS.stem_label))
    print()
    print("=== Synth Pad (Pad 1 new age, GM88) ===")
    print("  SYNTH_PAD.midi_program =", SYNTH_PAD.midi_program, "(should be 88)")
    print("  by_name('synth pad') =", by_name("synth pad"))
    print("  by_name('pad 1 (new age)') =", by_name("pad 1 (new age)"))
    print("  by_program(88) =", by_program(88))
    print("  SYNTH_PAD.in_sweet_spot(72) =", SYNTH_PAD.in_sweet_spot(72))
    print("  SYNTH_PAD.in_sweet_spot(24) =", SYNTH_PAD.in_sweet_spot(24))
    print("  SYNTH_PAD.range_min =", SYNTH_PAD.range_min, "SYNTH_PAD.range_max =", SYNTH_PAD.range_max)
    print("  SYNTH_PAD.stem_label =", repr(SYNTH_PAD.stem_label))
    print()
    print("=== Synth Brass 1 (GM62) ===")
    print("  SYNTH_BRASS_1.midi_program =", SYNTH_BRASS_1.midi_program, "(should be 62)")
    print("  by_name('synth brass 1') =", by_name("synth brass 1"))
    print("  by_name('SYNTH BRASS 1') =", by_name("SYNTH BRASS 1"))
    print("  by_program(62) =", by_program(62))
    print("  SYNTH_BRASS_1.in_sweet_spot(67) =", SYNTH_BRASS_1.in_sweet_spot(67))
    print("  SYNTH_BRASS_1.in_sweet_spot(24) =", SYNTH_BRASS_1.in_sweet_spot(24))
    print("  SYNTH_BRASS_1.range_min =", SYNTH_BRASS_1.range_min,
          "SYNTH_BRASS_1.range_max =", SYNTH_BRASS_1.range_max)
    print("  SYNTH_BRASS_1.stem_label =", repr(SYNTH_BRASS_1.stem_label))
    print()
    print("=== Synth Brass 2 (GM63) ===")
    print("  SYNTH_BRASS_2.midi_program =", SYNTH_BRASS_2.midi_program, "(should be 63)")
    print("  by_name('synth brass 2') =", by_name("synth brass 2"))
    print("  by_name('Synth Brass 2') =", by_name("Synth Brass 2"))
    print("  by_program(63) =", by_program(63))
    print("  by_program(62) =", by_program(62), "(distinct: synth brass 1)")
    print("  SYNTH_BRASS_2.in_sweet_spot(67) =", SYNTH_BRASS_2.in_sweet_spot(67))
    print("  SYNTH_BRASS_2.in_sweet_spot(24) =", SYNTH_BRASS_2.in_sweet_spot(24))
    print("  SYNTH_BRASS_2.range_min =", SYNTH_BRASS_2.range_min,
          "SYNTH_BRASS_2.range_max =", SYNTH_BRASS_2.range_max)
    print("  SYNTH_BRASS_2.stem_label =", repr(SYNTH_BRASS_2.stem_label))
    print("  SYNTH_BRASS_2.synthesis =", repr(SYNTH_BRASS_2.synthesis))
    print("  SYNTH_BRASS_2.polysynth_defaults =", SYNTH_BRASS_2.polysynth_defaults)
    print()
    print("=== Overdriven Guitar (GM29) ===")
    print("  OVERDRIVEN_GUITAR.midi_program =", OVERDRIVEN_GUITAR.midi_program, "(should be 29)")
    print("  by_name('overdriven guitar') =", by_name("overdriven guitar"))
    print("  by_program(29) =", by_program(29))
    print("  OVERDRIVEN_GUITAR.in_sweet_spot(64) =", OVERDRIVEN_GUITAR.in_sweet_spot(64))
    print("  OVERDRIVEN_GUITAR.in_sweet_spot(24) =", OVERDRIVEN_GUITAR.in_sweet_spot(24))
    print("  OVERDRIVEN_GUITAR.range_min =", OVERDRIVEN_GUITAR.range_min, "OVERDRIVEN_GUITAR.range_max =", OVERDRIVEN_GUITAR.range_max)
    print("  OVERDRIVEN_GUITAR.stem_label =", repr(OVERDRIVEN_GUITAR.stem_label))
    print()

    print("=== Brass Section (GM61) ===")
    print("  BRASS_SECTION.midi_program =", BRASS_SECTION.midi_program, "(should be 61)")
    print("  by_name('brass section') =", by_name("brass section"))
    print("  by_program(61) =", by_program(61))
    print("  BRASS_SECTION.in_sweet_spot(67) =", BRASS_SECTION.in_sweet_spot(67))
    print("  BRASS_SECTION.in_sweet_spot(30) =", BRASS_SECTION.in_sweet_spot(30))
    print("  BRASS_SECTION.range_min =", BRASS_SECTION.range_min, "BRASS_SECTION.range_max =", BRASS_SECTION.range_max)
    print("  BRASS_SECTION.stem_label =", repr(BRASS_SECTION.stem_label))
    print()

    print("=== Drawbar Organ (Hammond tonewheel, GM16) ===")
    print("  DRAWBAR_ORGAN.midi_program =", DRAWBAR_ORGAN.midi_program, "(should be 16)")
    print("  by_name('drawbar organ') =", by_name("drawbar organ"))
    print("  by_program(16) =", by_program(16))
    print("  DRAWBAR_ORGAN.in_sweet_spot(67) =", DRAWBAR_ORGAN.in_sweet_spot(67))
    print("  DRAWBAR_ORGAN.in_sweet_spot(24) =", DRAWBAR_ORGAN.in_sweet_spot(24))
    print("  DRAWBAR_ORGAN.range_min =", DRAWBAR_ORGAN.range_min,
          "DRAWBAR_ORGAN.range_max =", DRAWBAR_ORGAN.range_max)
    print()
    print("=== Jazz Guitar (Electric Guitar jazz, GM26) ===")
    print("  JAZZ_GUITAR.midi_program =", JAZZ_GUITAR.midi_program, "(should be 26)")
    print("  by_name('jazz guitar') =", by_name("jazz guitar"))
    print("  by_name('electric guitar (jazz)') =", by_name("electric guitar (jazz)"))
    print("  by_program(26) =", by_program(26))
    print("  JAZZ_GUITAR.in_sweet_spot(60) =", JAZZ_GUITAR.in_sweet_spot(60))
    print("  JAZZ_GUITAR.in_sweet_spot(24) =", JAZZ_GUITAR.in_sweet_spot(24))
    print("  JAZZ_GUITAR.range_min =", JAZZ_GUITAR.range_min,
          "JAZZ_GUITAR.range_max =", JAZZ_GUITAR.range_max)
    print("  JAZZ_GUITAR.stem_label =", repr(JAZZ_GUITAR.stem_label))
    print("  DRAWBAR_ORGAN.stem_label =", repr(DRAWBAR_ORGAN.stem_label))
    print()
    print("=== Synth Bass 1 (GM38) ===")
    print("  SYNTH_BASS_1.midi_program =", SYNTH_BASS_1.midi_program, "(should be 38)")
    print("  by_name('synth bass 1') =", by_name("synth bass 1"))
    print("  by_name('SYNTH BASS 1') =", by_name("SYNTH BASS 1"))
    print("  by_program(38) =", by_program(38))
    print("  SYNTH_BASS_1.in_sweet_spot(48) =", SYNTH_BASS_1.in_sweet_spot(48))
    print("  SYNTH_BASS_1.in_sweet_spot(20) =", SYNTH_BASS_1.in_sweet_spot(20))
    print("  SYNTH_BASS_1.range_min =", SYNTH_BASS_1.range_min,
          "SYNTH_BASS_1.range_max =", SYNTH_BASS_1.range_max)
    print("  SYNTH_BASS_1.stem_label =", repr(SYNTH_BASS_1.stem_label))

    print()
    print("=== Distortion Guitar (GM30) ===")
    print("  DISTORTION_GUITAR.midi_program =", DISTORTION_GUITAR.midi_program, "(should be 30)")
    print("  by_name('distortion guitar') =", by_name("distortion guitar"))
    print("  by_name('DISTORTION GUITAR') =", by_name("DISTORTION GUITAR"))
    print("  by_program(30) =", by_program(30))
    print("  DISTORTION_GUITAR.in_sweet_spot(64) =", DISTORTION_GUITAR.in_sweet_spot(64))
    print("  DISTORTION_GUITAR.in_sweet_spot(24) =", DISTORTION_GUITAR.in_sweet_spot(24))
    print("  DISTORTION_GUITAR.range_min =", DISTORTION_GUITAR.range_min,
          "DISTORTION_GUITAR.range_max =", DISTORTION_GUITAR.range_max)
    print("  DISTORTION_GUITAR.stem_label =", repr(DISTORTION_GUITAR.stem_label))

    print()
    print("=== Fretless Bass (GM35) ===")
    print("  FRETLESS_BASS.midi_program =", FRETLESS_BASS.midi_program, "(should be 35)")
    print("  by_name('fretless bass') =", by_name("fretless bass"))
    print("  by_name('FRETLESS BASS') =", by_name("FRETLESS BASS"))
    print("  by_program(35) =", by_program(35))
    print("  FRETLESS_BASS.in_sweet_spot(43) =", FRETLESS_BASS.in_sweet_spot(43))
    print("  FRETLESS_BASS.in_sweet_spot(24) =", FRETLESS_BASS.in_sweet_spot(24))
    print("  FRETLESS_BASS.range_min =", FRETLESS_BASS.range_min,
          "FRETLESS_BASS.range_max =", FRETLESS_BASS.range_max)
    print("  FRETLESS_BASS.stem_label =", repr(FRETLESS_BASS.stem_label))

    print()
    print("=== Tango Accordion (Bandoneon, GM23) ===")
    print("  TANGO_ACCORDION.midi_program =", TANGO_ACCORDION.midi_program, "(should be 23)")
    print("  by_name('tango accordion') =", by_name("tango accordion"))
    print("  by_name('TANGO ACCORDION') =", by_name("TANGO ACCORDION"))
    print("  by_program(23) =", by_program(23))
    print("  by_program(21) =", by_program(21), "(distinct: piano accordion)")
    print("  TANGO_ACCORDION.in_sweet_spot(72) =", TANGO_ACCORDION.in_sweet_spot(72))
    print("  TANGO_ACCORDION.in_sweet_spot(30) =", TANGO_ACCORDION.in_sweet_spot(30))
    print("  TANGO_ACCORDION.range_min =", TANGO_ACCORDION.range_min,
          "TANGO_ACCORDION.range_max =", TANGO_ACCORDION.range_max)

    print()
    print("=== Synth Voice (GM54) ===")
    print("  SYNTH_VOICE.midi_program =", SYNTH_VOICE.midi_program, "(should be 54)")
    print("  by_name('synth voice') =", by_name("synth voice"))
    print("  by_name('SYNTH VOICE') =", by_name("SYNTH VOICE"))
    print("  by_program(54) =", by_program(54))
    print("  SYNTH_VOICE.in_sweet_spot(67) =", SYNTH_VOICE.in_sweet_spot(67))
    print("  SYNTH_VOICE.in_sweet_spot(24) =", SYNTH_VOICE.in_sweet_spot(24))
    print("  SYNTH_VOICE.range_min =", SYNTH_VOICE.range_min,
          "SYNTH_VOICE.range_max =", SYNTH_VOICE.range_max)
    print("  SYNTH_VOICE.stem_label =", repr(SYNTH_VOICE.stem_label))

    print()
    print("=== Acoustic Bass (Upright pizz, GM32) ===")
    print("  ACOUSTIC_BASS.midi_program =", ACOUSTIC_BASS.midi_program, "(should be 32)")
    print("  by_name('acoustic bass') =", by_name("acoustic bass"))
    print("  by_name('ACOUSTIC BASS') =", by_name("ACOUSTIC BASS"))
    print("  by_program(32) =", by_program(32))
    print("  ACOUSTIC_BASS.in_sweet_spot(48) =", ACOUSTIC_BASS.in_sweet_spot(48))
    print("  ACOUSTIC_BASS.in_sweet_spot(20) =", ACOUSTIC_BASS.in_sweet_spot(20))
    print("  ACOUSTIC_BASS.range_min =", ACOUSTIC_BASS.range_min,
          "ACOUSTIC_BASS.range_max =", ACOUSTIC_BASS.range_max)
    print("  ACOUSTIC_BASS.stem_label =", repr(ACOUSTIC_BASS.stem_label))
    print("  TANGO_ACCORDION.stem_label =", repr(TANGO_ACCORDION.stem_label))

    print()
    print("=== Synth Bass 2 (Acid/TB-303, GM39) ===")
    print("  SYNTH_BASS_2.midi_program =", SYNTH_BASS_2.midi_program, "(should be 39)")
    print("  by_name('synth bass 2') =", by_name("synth bass 2"))
    print("  by_name('SYNTH BASS 2') =", by_name("SYNTH BASS 2"))
    print("  by_program(39) =", by_program(39))
    print("  by_program(38) =", by_program(38), "(distinct: synth bass 1)")
    print("  SYNTH_BASS_2.in_sweet_spot(48) =", SYNTH_BASS_2.in_sweet_spot(48))
    print("  SYNTH_BASS_2.in_sweet_spot(20) =", SYNTH_BASS_2.in_sweet_spot(20))
    print("  SYNTH_BASS_2.range_min =", SYNTH_BASS_2.range_min,
          "SYNTH_BASS_2.range_max =", SYNTH_BASS_2.range_max)
    print("  SYNTH_BASS_2.stem_label =", repr(SYNTH_BASS_2.stem_label))

    print()
    print("=== Slap Bass 1 (GM36) ===")
    print("  SLAP_BASS.midi_program =", SLAP_BASS.midi_program, "(should be 36)")
    print("  by_name('slap bass') =", by_name("slap bass"))
    print("  by_name('slap bass 1') =", by_name("slap bass 1"))
    print("  by_program(36) =", by_program(36))
    print("  by_program(33) =", by_program(33), "(distinct: electric bass finger)")
    print("  SLAP_BASS.in_sweet_spot(48) =", SLAP_BASS.in_sweet_spot(48))
    print("  SLAP_BASS.in_sweet_spot(20) =", SLAP_BASS.in_sweet_spot(20))
    print("  SLAP_BASS.range_min =", SLAP_BASS.range_min,
          "SLAP_BASS.range_max =", SLAP_BASS.range_max)
    print("  SLAP_BASS.stem_label =", repr(SLAP_BASS.stem_label))
    print("  SLAP_BASS.synthesis =", repr(SLAP_BASS.synthesis))

    print()
    print("=== Calliope (Lead 3, GM82) ===")
    print("  CALIOPE.midi_program =", CALIOPE.midi_program, "(should be 82)")
    print("  by_name('calliope') =", by_name("calliope"))
    print("  by_name('LEAD 3 (CALLIOPE)') =", by_name("lead 3 (calliope)"))
    print("  by_program(82) =", by_program(82))
    print("  CALIOPE.in_sweet_spot(72) =", CALIOPE.in_sweet_spot(72))
    print("  CALIOPE.in_sweet_spot(48) =", CALIOPE.in_sweet_spot(48))
    print("  CALIOPE.range_min =", CALIOPE.range_min,
          "CALIOPE.range_max =", CALIOPE.range_max)
    print("  CALIOPE.stem_label =", repr(CALIOPE.stem_label))

    print()
    print("=== Warm Pad (Pad 2 warm, GM89) ===")
    print("  WARM_PAD.midi_program =", WARM_PAD.midi_program, "(should be 89)")
    print("  by_name('warm pad') =", by_name("warm pad"))
    print("  by_name('Pad 2 (warm)') =", by_name("Pad 2 (warm)"))
    print("  by_program(89) =", by_program(89))
    print("  WARM_PAD.in_sweet_spot(72) =", WARM_PAD.in_sweet_spot(72))
    print("  WARM_PAD.in_sweet_spot(24) =", WARM_PAD.in_sweet_spot(24))
    print("  WARM_PAD.range_min =", WARM_PAD.range_min,
          "WARM_PAD.range_max =", WARM_PAD.range_max)
    print("  WARM_PAD.stem_label =", repr(WARM_PAD.stem_label))
    print("  WARM_PAD.synthesis =", repr(WARM_PAD.synthesis))
    print("  WARM_PAD.synthesis_defaults =", WARM_PAD.synthesis_defaults)

    print()
    print("=== Muted Guitar (Palm Mute, GM28) ===")
    print("  MUTED_GUITAR.midi_program =", MUTED_GUITAR.midi_program, "(should be 28)")
    print("  by_name('muted guitar') =", by_name("muted guitar"))
    print("  by_name('Electric Guitar (muted)') =", by_name("Electric Guitar (muted)"))
    print("  by_program(28) =", by_program(28))
    print("  by_program(27) =", by_program(27), "(distinct: clean electric)")
    print("  MUTED_GUITAR.in_sweet_spot(45) =", MUTED_GUITAR.in_sweet_spot(45))
    print("  MUTED_GUITAR.in_sweet_spot(80) =", MUTED_GUITAR.in_sweet_spot(80))
    print("  MUTED_GUITAR.range_min =", MUTED_GUITAR.range_min,
          "MUTED_GUITAR.range_max =", MUTED_GUITAR.range_max)
    print("  MUTED_GUITAR.stem_label =", repr(MUTED_GUITAR.stem_label))

    print()
    print("=== Honky-tonk Piano (Tack Piano, GM3) ===")
    print("  HONKY_TONK.midi_program =", HONKY_TONK.midi_program, "(should be 3)")
    print("  by_name('honky tonk') =", by_name("honky tonk"))
    print("  by_name('Honky-tonk Piano') =", by_name("Honky-tonk Piano"))
    print("  by_program(3) =", by_program(3))
    print("  HONKY_TONK.in_sweet_spot(67) =", HONKY_TONK.in_sweet_spot(67))
    print("  HONKY_TONK.in_sweet_spot(24) =", HONKY_TONK.in_sweet_spot(24))
    print("  HONKY_TONK.range_min =", HONKY_TONK.range_min,
          "HONKY_TONK.range_max =", HONKY_TONK.range_max)
    print("  HONKY_TONK.stem_label =", repr(HONKY_TONK.stem_label))

    print()
    print("=== Orchestra Hit (GM55) ===")
    print("  ORCHESTRA_HIT.midi_program =", ORCHESTRA_HIT.midi_program, "(should be 55)")
    print("  by_name('orchestra hit') =", by_name("orchestra hit"))
    print("  by_program(55) =", by_program(55))
    print("  ORCHESTRA_HIT.in_sweet_spot(67) =", ORCHESTRA_HIT.in_sweet_spot(67))
    print("  ORCHESTRA_HIT.in_sweet_spot(24) =", ORCHESTRA_HIT.in_sweet_spot(24))
    print("  ORCHESTRA_HIT.range_min =", ORCHESTRA_HIT.range_min,
          "ORCHESTRA_HIT.range_max =", ORCHESTRA_HIT.range_max)
    print("  ORCHESTRA_HIT.stem_label =", repr(ORCHESTRA_HIT.stem_label))
    print("  ORCHESTRA_HIT.synthesis =", repr(ORCHESTRA_HIT.synthesis))
    print("  ORCHESTRA_HIT.synthesis_defaults =", ORCHESTRA_HIT.synthesis_defaults)

    print()
    print("=== String Ensemble 2 (Slow Strings, GM49) ===")
    print("  STRING_ENSEMBLE_2.midi_program =", STRING_ENSEMBLE_2.midi_program, "(should be 49)")
    print("  by_name('string ensemble 2') =", by_name("string ensemble 2"))
    print("  by_name('String Ensemble 2') =", by_name("String Ensemble 2"))
    print("  by_program(49) =", by_program(49))
    print("  by_program(48) =", by_program(48), "(distinct: string ensemble 1)")
    print("  STRING_ENSEMBLE_2.in_sweet_spot(72) =", STRING_ENSEMBLE_2.in_sweet_spot(72))
    print("  STRING_ENSEMBLE_2.in_sweet_spot(24) =", STRING_ENSEMBLE_2.in_sweet_spot(24))
    print("  STRING_ENSEMBLE_2.range_min =", STRING_ENSEMBLE_2.range_min,
          "STRING_ENSEMBLE_2.range_max =", STRING_ENSEMBLE_2.range_max)
    print("  STRING_ENSEMBLE_2.stem_label =", repr(STRING_ENSEMBLE_2.stem_label))
    print("  STRING_ENSEMBLE_2.synthesis =", repr(STRING_ENSEMBLE_2.synthesis))
    print("  STRING_ENSEMBLE_2.synthesis_defaults =", STRING_ENSEMBLE_2.synthesis_defaults)
    print("  STRING_ENSEMBLE_2.string_ensemble_defaults =", STRING_ENSEMBLE_2.string_ensemble_defaults)

    print()
    print("=== Guitar Harmonics (GM31) ===")
    print("  GUITAR_HARMONICS.midi_program =", GUITAR_HARMONICS.midi_program, "(should be 31)")
    print("  by_name('guitar harmonics') =", by_name("guitar harmonics"))
    print("  by_name('Guitar harmonics') =", by_name("Guitar harmonics"))
    print("  by_program(31) =", by_program(31))
    print("  by_program(30) =", by_program(30), "(distinct: distortion guitar)")
    print("  GUITAR_HARMONICS.in_sweet_spot(60) =", GUITAR_HARMONICS.in_sweet_spot(60))
    print("  GUITAR_HARMONICS.in_sweet_spot(24) =", GUITAR_HARMONICS.in_sweet_spot(24))
    print("  GUITAR_HARMONICS.range_min =", GUITAR_HARMONICS.range_min,
          "GUITAR_HARMONICS.range_max =", GUITAR_HARMONICS.range_max)
    print("  GUITAR_HARMONICS.stem_label =", repr(GUITAR_HARMONICS.stem_label))
    print("  GUITAR_HARMONICS.synthesis =", repr(GUITAR_HARMONICS.synthesis))

    print()
    print("=== Electric Bass (pick) (GM34) ===")
    print("  PICK_BASS.midi_program =", PICK_BASS.midi_program, "(should be 34)")
    print("  by_name('electric bass (pick)') =", by_name("electric bass (pick)"))
    print("  by_name('pick bass') =", by_name("pick bass"))
    print("  by_program(34) =", by_program(34))
    print("  by_program(33) =", by_program(33), "(distinct: electric bass finger)")
    print("  PICK_BASS.in_sweet_spot(45) =", PICK_BASS.in_sweet_spot(45))
    print("  PICK_BASS.in_sweet_spot(90) =", PICK_BASS.in_sweet_spot(90))
    print("  PICK_BASS.range_min =", PICK_BASS.range_min,
          "PICK_BASS.range_max =", PICK_BASS.range_max)
    print("  PICK_BASS.stem_label =", repr(PICK_BASS.stem_label))
    print("  PICK_BASS.synthesis =", repr(PICK_BASS.synthesis))
    print("  PICK_BASS.karplus_defaults =", PICK_BASS.karplus_defaults)

    print()
    print("=== Woodblock (Percussion, GM115) ===")
    print("  WOODBLOCK.midi_program =", WOODBLOCK.midi_program, "(should be 115)")
    print("  by_name('woodblock') =", by_name("woodblock"))
    print("  by_name('Woodblock') =", by_name("Woodblock"))
    print("  by_program(115) =", by_program(115))
    print("  by_program(114) =", by_program(114), "(distinct: steel drums)")
    print("  WOODBLOCK.in_sweet_spot(72) =", WOODBLOCK.in_sweet_spot(72))
    print("  WOODBLOCK.in_sweet_spot(48) =", WOODBLOCK.in_sweet_spot(48))
    print("  WOODBLOCK.range_min =", WOODBLOCK.range_min,
          "WOODBLOCK.range_max =", WOODBLOCK.range_max)
    print("  WOODBLOCK.stem_label =", repr(WOODBLOCK.stem_label))
    print("  WOODBLOCK.synthesis =", repr(WOODBLOCK.synthesis))
    print("  WOODBLOCK.reverb_tail =", WOODBLOCK.reverb_tail,
          "WOODBLOCK.pan =", WOODBLOCK.pan)

    print()
    print("=== Melodic Tom (Percussion, GM117) ===")
    print("  MELODIC_TOM.midi_program =", MELODIC_TOM.midi_program, "(should be 117)")
    print("  by_name('melodic tom') =", by_name("melodic tom"))
    print("  by_name('Melodic Tom') =", by_name("Melodic Tom"))
    print("  by_program(117) =", by_program(117))
    print("  by_program(116) =", by_program(116), "(distinct: taiko drum)")
    print("  MELODIC_TOM.in_sweet_spot(60) =", MELODIC_TOM.in_sweet_spot(60))
    print("  MELODIC_TOM.in_sweet_spot(30) =", MELODIC_TOM.in_sweet_spot(30))
    print("  MELODIC_TOM.range_min =", MELODIC_TOM.range_min,
          "MELODIC_TOM.range_max =", MELODIC_TOM.range_max)
    print("  MELODIC_TOM.stem_label =", repr(MELODIC_TOM.stem_label))
    print("  MELODIC_TOM.synthesis =", repr(MELODIC_TOM.synthesis))
    print("  MELODIC_TOM.reverb_tail =", MELODIC_TOM.reverb_tail,
          "MELODIC_TOM.pan =", MELODIC_TOM.pan)
    print("  WOODBLOCK.woodblock_modes =", WOODBLOCK.woodblock_modes)

    print()
    print("=== Rock Organ (Keys, GM18) ===")
    print("  ROCK_ORGAN.midi_program =", ROCK_ORGAN.midi_program, "(should be 18)")
    print("  by_name('rock organ') =", by_name("rock organ"))
    print("  by_name('Rock Organ') =", by_name("Rock Organ"))
    print("  by_program(18) =", by_program(18))
    print("  by_program(16) =", by_program(16), "(distinct: drawbar organ)")
    print("  ROCK_ORGAN.in_sweet_spot(67) =", ROCK_ORGAN.in_sweet_spot(67))
    print("  ROCK_ORGAN.in_sweet_spot(30) =", ROCK_ORGAN.in_sweet_spot(30))
    print("  ROCK_ORGAN.range_min =", ROCK_ORGAN.range_min,
          "ROCK_ORGAN.range_max =", ROCK_ORGAN.range_max)
    print("  ROCK_ORGAN.solo_range =", ROCK_ORGAN.solo_range)
    print("  ROCK_ORGAN.stem_label =", repr(ROCK_ORGAN.stem_label))
    print("  ROCK_ORGAN.synthesis =", repr(ROCK_ORGAN.synthesis))
    print("  ROCK_ORGAN.reverb_tail =", ROCK_ORGAN.reverb_tail,
          "ROCK_ORGAN.pan =", ROCK_ORGAN.pan)
    print("  ROCK_ORGAN.motor_defaults =", ROCK_ORGAN.motor_defaults)
    print("  ROCK_ORGAN.articulations =", list(ROCK_ORGAN.articulations or {}))

    print()
    print("=== Percussive Organ (Keys, GM17) ===")
    print("  PERCUSSIVE_ORGAN.midi_program =", PERCUSSIVE_ORGAN.midi_program,
          "(should be 17)")
    print("  by_name('percussive organ') =", by_name("percussive organ"))
    print("  by_name('Percussive Organ') =", by_name("Percussive Organ"))
    print("  by_program(17) =", by_program(17))
    print("  by_program(16) =", by_program(16), "(distinct: drawbar organ)")
    print("  by_program(18) =", by_program(18), "(distinct: rock organ)")
    print("  PERCUSSIVE_ORGAN.in_sweet_spot(67) =",
          PERCUSSIVE_ORGAN.in_sweet_spot(67))
    print("  PERCUSSIVE_ORGAN.in_sweet_spot(30) =",
          PERCUSSIVE_ORGAN.in_sweet_spot(30))
    print("  PERCUSSIVE_ORGAN.range_min =", PERCUSSIVE_ORGAN.range_min,
          "PERCUSSIVE_ORGAN.range_max =", PERCUSSIVE_ORGAN.range_max)
    print("  PERCUSSIVE_ORGAN.solo_range =", PERCUSSIVE_ORGAN.solo_range)
    print("  PERCUSSIVE_ORGAN.stem_label =", repr(PERCUSSIVE_ORGAN.stem_label))
    print("  PERCUSSIVE_ORGAN.synthesis =", repr(PERCUSSIVE_ORGAN.synthesis))
    print("  PERCUSSIVE_ORGAN.reverb_tail =", PERCUSSIVE_ORGAN.reverb_tail,
          "PERCUSSIVE_ORGAN.pan =", PERCUSSIVE_ORGAN.pan)
    print("  PERCUSSIVE_ORGAN.articulations =",
          list(PERCUSSIVE_ORGAN.articulations or {}))

    print()
    print("=== Blown Bottle (Woodwind, GM76) ===")
    print("  BLOWN_BOTTLE.midi_program =", BLOWN_BOTTLE.midi_program,
          "(should be 76)")
    print("  by_name('blown bottle') =", by_name("blown bottle"))
    print("  by_name('Blown Bottle') =", by_name("Blown Bottle"))
    print("  by_program(76) =", by_program(76))
    print("  by_program(75) =", by_program(75), "(distinct: pan flute)")
    print("  BLOWN_BOTTLE.in_sweet_spot(72) =", BLOWN_BOTTLE.in_sweet_spot(72))
    print("  BLOWN_BOTTLE.in_sweet_spot(36) =", BLOWN_BOTTLE.in_sweet_spot(36))
    print("  BLOWN_BOTTLE.range_min =", BLOWN_BOTTLE.range_min,
          "BLOWN_BOTTLE.range_max =", BLOWN_BOTTLE.range_max)
    print("  BLOWN_BOTTLE.solo_range =", BLOWN_BOTTLE.solo_range)
    print("  BLOWN_BOTTLE.stem_label =", repr(BLOWN_BOTTLE.stem_label))
    print("  BLOWN_BOTTLE.synthesis =", repr(BLOWN_BOTTLE.synthesis))
    print("  BLOWN_BOTTLE.reverb_tail =", BLOWN_BOTTLE.reverb_tail,
          "BLOWN_BOTTLE.pan =", BLOWN_BOTTLE.pan)

    print()
    print("=== Electric Grand Piano (Yamaha CP-70/CP-80, GM2) ===")
    print("  ELECTRIC_GRAND.midi_program =", ELECTRIC_GRAND.midi_program,
          "(should be 2)")
    print("  by_name('electric grand piano') =", by_name("electric grand piano"))
    print("  by_name('Electric Grand Piano') =", by_name("Electric Grand Piano"))
    print("  by_program(2) =", by_program(2))
    print("  by_program(1) =", by_program(1), "(distinct: acoustic grand)")
    print("  ELECTRIC_GRAND.in_sweet_spot(72) =", ELECTRIC_GRAND.in_sweet_spot(72))
    print("  ELECTRIC_GRAND.in_sweet_spot(30) =", ELECTRIC_GRAND.in_sweet_spot(30))
    print("  ELECTRIC_GRAND.range_min =", ELECTRIC_GRAND.range_min,
          "ELECTRIC_GRAND.range_max =", ELECTRIC_GRAND.range_max)
    print("  ELECTRIC_GRAND.solo_range =", ELECTRIC_GRAND.solo_range)
    print("  ELECTRIC_GRAND.stem_label =", repr(ELECTRIC_GRAND.stem_label))
    print("  ELECTRIC_GRAND.synthesis =", repr(ELECTRIC_GRAND.synthesis))
    print("  ELECTRIC_GRAND.karplus_defaults =", ELECTRIC_GRAND.karplus_defaults)
    print("  ELECTRIC_GRAND.reverb_tail =", ELECTRIC_GRAND.reverb_tail,
          "ELECTRIC_GRAND.pan =", ELECTRIC_GRAND.pan)

    print()
    print("=== Synth Strings 1 (Divide-down String Machine, GM50) ===")
    print("  SYNTH_STRINGS_1.midi_program =", SYNTH_STRINGS_1.midi_program,
          "(should be 50)")
    print("  by_name('synth strings 1') =", by_name("synth strings 1"))
    print("  by_name('Synth Strings 1') =", by_name("Synth Strings 1"))
    print("  by_program(50) =", by_program(50))
    print("  by_program(49) =", by_program(49),
          "(distinct: sampled string ensemble 2)")
    print("  SYNTH_STRINGS_1.in_sweet_spot(72) =",
          SYNTH_STRINGS_1.in_sweet_spot(72))
    print("  SYNTH_STRINGS_1.in_sweet_spot(24) =",
          SYNTH_STRINGS_1.in_sweet_spot(24))
    print("  SYNTH_STRINGS_1.range_min =", SYNTH_STRINGS_1.range_min,
          "SYNTH_STRINGS_1.range_max =", SYNTH_STRINGS_1.range_max)
    print("  SYNTH_STRINGS_1.solo_range =", SYNTH_STRINGS_1.solo_range)
    print("  SYNTH_STRINGS_1.stem_label =", repr(SYNTH_STRINGS_1.stem_label))
    print("  SYNTH_STRINGS_1.synthesis =", repr(SYNTH_STRINGS_1.synthesis))
    print("  SYNTH_STRINGS_1.polysynth_defaults =",
          SYNTH_STRINGS_1.polysynth_defaults)
    print("  SYNTH_STRINGS_1.reverb_tail =", SYNTH_STRINGS_1.reverb_tail,
          "SYNTH_STRINGS_1.pan =", SYNTH_STRINGS_1.pan)
    print("  SYNTH_STRINGS_1.articulations =",
          list(SYNTH_STRINGS_1.articulations or {}))

    print()
    print("=== Synth Strings 2 (slow-swell string machine, GM51) ===")
    print("  SYNTH_STRINGS_2.midi_program =", SYNTH_STRINGS_2.midi_program,
          "(should be 51)")
    print("  by_name('synth strings 2') =", by_name("synth strings 2"))
    print("  by_name('Synth Strings 2') =", by_name("Synth Strings 2"))
    print("  by_program(51) =", by_program(51))
    print("  by_program(50) =", by_program(50),
          "(distinct: synth strings 1 — bright sibling)")
    print("  SYNTH_STRINGS_2.in_sweet_spot(72) =",
          SYNTH_STRINGS_2.in_sweet_spot(72))
    print("  SYNTH_STRINGS_2.in_sweet_spot(24) =",
          SYNTH_STRINGS_2.in_sweet_spot(24))
    print("  SYNTH_STRINGS_2.range_min =", SYNTH_STRINGS_2.range_min,
          "SYNTH_STRINGS_2.range_max =", SYNTH_STRINGS_2.range_max)
    print("  SYNTH_STRINGS_2.solo_range =", SYNTH_STRINGS_2.solo_range)
    print("  SYNTH_STRINGS_2.stem_label =", repr(SYNTH_STRINGS_2.stem_label))
    print("  SYNTH_STRINGS_2.synthesis =", repr(SYNTH_STRINGS_2.synthesis))
    print("  SYNTH_STRINGS_2.polysynth_defaults =",
          SYNTH_STRINGS_2.polysynth_defaults)
    print("  SYNTH_STRINGS_2.reverb_tail =", SYNTH_STRINGS_2.reverb_tail,
          "SYNTH_STRINGS_2.pan =", SYNTH_STRINGS_2.pan)
    print("  SYNTH_STRINGS_2.articulations =",
          list(SYNTH_STRINGS_2.articulations or {}))

    print()
    print("=== Pad 3 (polysynth, GM90) ===")
    print("  POLYSYNTH_PAD.midi_program =", POLYSYNTH_PAD.midi_program,
          "(should be 90)")
    print("  by_name('polysynth pad') =", by_name("polysynth pad"))
    print("  by_name('Pad 3 (polysynth)') =", by_name("Pad 3 (polysynth)"))
    print("  by_program(90) =", by_program(90))
    print("  by_program(89) =", by_program(89),
          "(distinct: warm pad — Pad 2)")
    print("  POLYSYNTH_PAD.in_sweet_spot(72) =",
          POLYSYNTH_PAD.in_sweet_spot(72))
    print("  POLYSYNTH_PAD.in_sweet_spot(24) =",
          POLYSYNTH_PAD.in_sweet_spot(24))
    print("  POLYSYNTH_PAD.range_min =", POLYSYNTH_PAD.range_min,
          "POLYSYNTH_PAD.range_max =", POLYSYNTH_PAD.range_max)
    print("  POLYSYNTH_PAD.solo_range =", POLYSYNTH_PAD.solo_range)
    print("  POLYSYNTH_PAD.stem_label =", repr(POLYSYNTH_PAD.stem_label))
    print("  POLYSYNTH_PAD.synthesis =", repr(POLYSYNTH_PAD.synthesis))
    print("  POLYSYNTH_PAD.polysynth_defaults =",
          POLYSYNTH_PAD.polysynth_defaults)
    print("  POLYSYNTH_PAD.reverb_tail =", POLYSYNTH_PAD.reverb_tail,
          "POLYSYNTH_PAD.pan =", POLYSYNTH_PAD.pan)
    print("  POLYSYNTH_PAD.articulations =",
          list(POLYSYNTH_PAD.articulations or {}))

    print()
    print("=== Tinkle Bell (GM112) ===")
    print("  TINKLE_BELL.midi_program =", TINKLE_BELL.midi_program, "(should be 112)")
    print("  by_name('tinkle bell') =", by_name("tinkle bell"))
    print("  by_program(112) =", by_program(112))
    print("  TINKLE_BELL.in_sweet_spot(74) =", TINKLE_BELL.in_sweet_spot(74))
    print("  TINKLE_BELL.in_sweet_spot(30) =", TINKLE_BELL.in_sweet_spot(30))
    print("  TINKLE_BELL.stem_label =", repr(TINKLE_BELL.stem_label))

    print()
    print("=== Pad 5 (bowed, GM92) ===")
    print("  BOWED_PAD.midi_program =", BOWED_PAD.midi_program, "(should be 92)")
    print("  by_name('bowed pad') =", by_name("bowed pad"))
    print("  by_name('Pad 5 (bowed)') =", by_name("Pad 5 (bowed)"))
    print("  by_program(92) =", by_program(92))
    print("  BOWED_PAD.in_sweet_spot(74) =", BOWED_PAD.in_sweet_spot(74))
    print("  BOWED_PAD.in_sweet_spot(30) =", BOWED_PAD.in_sweet_spot(30))
    print("  BOWED_PAD.stem_label =", repr(BOWED_PAD.stem_label))
    print("  BOWED_PAD.synthesis =", repr(BOWED_PAD.synthesis))
    print("  BOWED_PAD.zones =", BOWED_PAD.zones)
    print("  BOWED_PAD.articulations =", list(BOWED_PAD.articulations or {}))

    print()
    print("=== Pad 6 (metallic, GM93) ===")
    print("  PAD_6_METALLIC.midi_program =", PAD_6_METALLIC.midi_program, "(should be 93)")
    print("  by_name('pad 6 (metallic)') =", by_name("pad 6 (metallic)"))
    print("  by_name('Pad 6 (metallic)') =", by_name("Pad 6 (metallic)"))
    print("  by_program(93) =", by_program(93))
    print("  PAD_6_METALLIC.in_sweet_spot(74) =", PAD_6_METALLIC.in_sweet_spot(74))
    print("  PAD_6_METALLIC.in_sweet_spot(30) =", PAD_6_METALLIC.in_sweet_spot(30))
    print("  PAD_6_METALLIC.stem_label =", repr(PAD_6_METALLIC.stem_label))
    print("  PAD_6_METALLIC.synthesis =", repr(PAD_6_METALLIC.synthesis))
    print("  PAD_6_METALLIC.zones =", PAD_6_METALLIC.zones)
    print("  PAD_6_METALLIC.articulations =", list(PAD_6_METALLIC.articulations or {}))

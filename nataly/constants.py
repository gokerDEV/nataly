# Copyright (C) 2025-2026 Göker <goker@goker.dev>
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# This file is part of Nataly and is licensed under the GNU Affero General
# Public License v3.0 or later. See the LICENSE file for details.

"""Static astrological constants, symbols, orb matrices, and rules."""

from typing import Dict, List, Literal, Optional
import swisseph as swe

# =====================
# ZODIAC SIGNS
# =====================
SIGNS: Dict[str, Dict[str, str]] = {
    "Aries": {
        "name": "Aries",
        "symbol": "♈",
        "element": "Fire",
        "modality": "Cardinal",
        "polarity": "Positive",
        "classic_ruler": "Mars",
        "modern_ruler": "Mars",
    },
    "Taurus": {
        "name": "Taurus",
        "symbol": "♉",
        "element": "Earth",
        "modality": "Fixed",
        "polarity": "Negative",
        "classic_ruler": "Venus",
        "modern_ruler": "Venus",
    },
    "Gemini": {
        "name": "Gemini",
        "symbol": "♊",
        "element": "Air",
        "modality": "Mutable",
        "polarity": "Positive",
        "classic_ruler": "Mercury",
        "modern_ruler": "Mercury",
    },
    "Cancer": {
        "name": "Cancer",
        "symbol": "♋",
        "element": "Water",
        "modality": "Cardinal",
        "polarity": "Negative",
        "classic_ruler": "Moon",
        "modern_ruler": "Moon",
    },
    "Leo": {
        "name": "Leo",
        "symbol": "♌",
        "element": "Fire",
        "modality": "Fixed",
        "polarity": "Positive",
        "classic_ruler": "Sun",
        "modern_ruler": "Sun",
    },
    "Virgo": {
        "name": "Virgo",
        "symbol": "♍",
        "element": "Earth",
        "modality": "Mutable",
        "polarity": "Negative",
        "classic_ruler": "Mercury",
        "modern_ruler": "Mercury",
    },
    "Libra": {
        "name": "Libra",
        "symbol": "♎",
        "element": "Air",
        "modality": "Cardinal",
        "polarity": "Positive",
        "classic_ruler": "Venus",
        "modern_ruler": "Venus",
    },
    "Scorpio": {
        "name": "Scorpio",
        "symbol": "♏",
        "element": "Water",
        "modality": "Fixed",
        "polarity": "Negative",
        "classic_ruler": "Mars",
        "modern_ruler": "Pluto",
    },
    "Sagittarius": {
        "name": "Sagittarius",
        "symbol": "♐",
        "element": "Fire",
        "modality": "Mutable",
        "polarity": "Positive",
        "classic_ruler": "Jupiter",
        "modern_ruler": "Jupiter",
    },
    "Capricorn": {
        "name": "Capricorn",
        "symbol": "♑",
        "element": "Earth",
        "modality": "Cardinal",
        "polarity": "Negative",
        "classic_ruler": "Saturn",
        "modern_ruler": "Saturn",
    },
    "Aquarius": {
        "name": "Aquarius",
        "symbol": "♒",
        "element": "Air",
        "modality": "Fixed",
        "polarity": "Positive",
        "classic_ruler": "Saturn",
        "modern_ruler": "Uranus",
    },
    "Pisces": {
        "name": "Pisces",
        "symbol": "♓",
        "element": "Water",
        "modality": "Mutable",
        "polarity": "Negative",
        "classic_ruler": "Jupiter",
        "modern_ruler": "Neptune",
    },
}

# =====================
# TYPE DEFINITIONS
# =====================
BODY_TYPES = Literal["Planet", "Asteroid", "Axis", "LunarNode", "Lilith", "Luminary"]

# Supported Swiss Ephemeris house system codes
HOUSE_SYSTEMS: Dict[str, bytes] = {
    "P": b"P",
    "Placidus": b"P",
    "K": b"K",
    "Koch": b"K",
    "W": b"W",
    "Whole Sign": b"W",
    "WholeSign": b"W",
    "E": b"E",
    "Equal": b"E",
    "C": b"C",
    "Campanus": b"C",
    "R": b"R",
    "Regiomontanus": b"R",
    "O": b"O",
    "Porphyrius": b"O",
}

# =====================
# ASTROLOGICAL BODY GROUPS
# =====================
ASTROLOGICAL_BODY_GROUPS: Dict[str, List[str]] = {
    "luminaries": ["Sun", "Moon"],
    "personal_planets": ["Mercury", "Venus", "Mars"],
    "social_planets": ["Jupiter", "Saturn"],
    "generational_planets": ["Uranus", "Neptune", "Pluto"],
    "main_asteroids": ["Ceres", "Pallas", "Juno", "Vesta"],
    "centaur_asteroids": ["Chiron"],
    "lunar_nodes": ["True Node", "Mean Node", "South Node"],
    "chart_angles": ["AC", "MC", "IC", "DC"],
    "hypothetical_points": ["Lilith"],
    "all_planets": [
        "Sun",
        "Moon",
        "Mercury",
        "Venus",
        "Mars",
        "Jupiter",
        "Saturn",
        "Uranus",
        "Neptune",
        "Pluto",
    ],
    "all_asteroids": ["Ceres", "Pallas", "Juno", "Vesta", "Chiron"],
    "distribution_bodies": [
        "Sun",
        "Moon",
        "Mercury",
        "Venus",
        "Mars",
        "Jupiter",
        "Saturn",
        "Uranus",
        "Neptune",
        "Pluto",
        "Chiron",
        "True Node",
        "AC",
        "MC",
    ],
}

# =====================
# CELESTIAL BODY SYMBOLS
# =====================
LUMINARIES_SYMBOLS: Dict[str, str] = {"Sun": "☉", "Moon": "☽"}
PERSONAL_PLANETS_SYMBOLS: Dict[str, str] = {"Mercury": "☿", "Venus": "♀", "Mars": "♂"}
SOCIAL_PLANETS_SYMBOLS: Dict[str, str] = {"Jupiter": "♃", "Saturn": "♄"}
TRANSPERSONAL_PLANETS_SYMBOLS: Dict[str, str] = {
    "Uranus": "♅",
    "Neptune": "♆",
    "Pluto": "♇",
}
ASTEROIDS_SYMBOLS: Dict[str, str] = {
    "Ceres": "⚳",
    "Pallas": "⚴",
    "Juno": "⚵",
    "Vesta": "⚶",
    "Chiron": "⚷",
}
LUNAR_NODES_SYMBOLS: Dict[str, str] = {
    "True Node": "☊",
    "South Node": "☋",
    "Mean Node": "☊",
}
LILITH_SYMBOLS: Dict[str, str] = {"Lilith": "⚸"}
ANGLES_SYMBOLS: Dict[str, str] = {"AC": "AC", "MC": "MC", "IC": "IC", "DC": "DC"}

PLANET_SYMBOLS: Dict[str, str] = {
    **LUMINARIES_SYMBOLS,
    **PERSONAL_PLANETS_SYMBOLS,
    **SOCIAL_PLANETS_SYMBOLS,
    **TRANSPERSONAL_PLANETS_SYMBOLS,
}

# Categorized body lists for public exports
LUMINARIES: List[str] = list(LUMINARIES_SYMBOLS.keys())
MAJOR_PLANETS: List[str] = list(
    {
        **PERSONAL_PLANETS_SYMBOLS,
        **SOCIAL_PLANETS_SYMBOLS,
        **TRANSPERSONAL_PLANETS_SYMBOLS,
    }.keys()
)
PLANETS: List[str] = LUMINARIES + MAJOR_PLANETS
PLANET_NAMES: List[str] = list(PLANETS)
ASTEROIDS: List[str] = list(ASTEROIDS_SYMBOLS.keys())
LUNAR_NODES: List[str] = list(LUNAR_NODES_SYMBOLS.keys())
LILITH_BODIES: List[str] = list(LILITH_SYMBOLS.keys())
ANGLES: List[str] = list(ANGLES_SYMBOLS.keys())
AXES_NAMES: List[str] = list(ANGLES)

# =====================
# ORB-SPECIFIC GROUPS (for 5x5 Matrix)
# =====================
ORB_BODY_GROUPS: Dict[str, List[str]] = {
    "orb_luminaries": ["Sun", "Moon"],
    "orb_personal": ["Mercury", "Venus", "Mars"],
    "orb_social": ["Jupiter", "Saturn"],
    "orb_transpersonal_chiron": ["Uranus", "Neptune", "Pluto", "Chiron"],
    "orb_points": ["AC", "MC", "IC", "DC", "True Node", "Mean Node"],
    "orb_other_bodies": ["Ceres", "Pallas", "Juno", "Vesta", "Lilith"],
}

# =====================
# ORB ASPECT GROUPS
# =====================
ORB_ASPECT_GROUPS: Dict[str, List[str]] = {
    "major": ["Conjunction", "Opposition", "Square", "Trine"],
    "sextile": ["Sextile"],
    "adjustment": ["Semisextile", "Quincunx"],
    "tension": ["Sesquiquadrate", "Semisquare"],
    "creative": ["Quintile", "Biquintile"],
}

MAJOR_ASPECTS: List[str] = ["Conjunction", "Opposition", "Trine", "Square", "Sextile"]

# =====================
# ASPECT DATA
# =====================
ASPECT_DATA: Dict[str, Dict[str, object]] = {
    "Conjunction": {"angle": 0, "symbol": "☌"},
    "Opposition": {"angle": 180, "symbol": "☍"},
    "Trine": {"angle": 120, "symbol": "△"},
    "Square": {"angle": 90, "symbol": "□"},
    "Sextile": {"angle": 60, "symbol": "⚹"},
    "Quincunx": {"angle": 150, "symbol": "⚺"},
    "Sesquiquadrate": {"angle": 135, "symbol": "⚼"},
    "Semisquare": {"angle": 45, "symbol": "∠"},
    "Semisextile": {"angle": 30, "symbol": "⚻"},
    "Quintile": {"angle": 72, "symbol": "Q"},
    "Biquintile": {"angle": 144, "symbol": "bQ"},
}

# =====================
# ZODIAC SIGN DEGREES
# =====================
ZODIAC_SIGN_DEGREES: Dict[str, int] = {
    "Aries": 0,
    "Taurus": 30,
    "Gemini": 60,
    "Cancer": 90,
    "Leo": 120,
    "Virgo": 150,
    "Libra": 180,
    "Scorpio": 210,
    "Sagittarius": 240,
    "Capricorn": 270,
    "Aquarius": 300,
    "Pisces": 330,
}

# =====================
# ORB CONFIGURATIONS (5x5 Matrix)
# =====================
ORB_CONFIGS: Dict[str, Dict[str, Dict[str, float]]] = {
    "Default": {
        "orb_luminaries": {
            "major": 10.0,
            "sextile": 6.0,
            "adjustment": 3.0,
            "tension": 3.0,
            "creative": 2.0,
        },
        "orb_personal": {
            "major": 10.0,
            "sextile": 6.0,
            "adjustment": 3.0,
            "tension": 3.0,
            "creative": 2.0,
        },
        "orb_social": {
            "major": 10.0,
            "sextile": 6.0,
            "adjustment": 3.0,
            "tension": 3.0,
            "creative": 2.0,
        },
        "orb_transpersonal_chiron": {
            "major": 10.0,
            "sextile": 6.0,
            "adjustment": 3.0,
            "tension": 3.0,
            "creative": 2.0,
        },
        "orb_other_bodies": {
            "major": 3.0,
            "sextile": 2.0,
            "adjustment": 1.5,
            "tension": 1.5,
            "creative": 1.0,
        },
        "orb_points": {
            "major": 0.0,
            "sextile": 0.0,
            "adjustment": 0.0,
            "tension": 0.0,
            "creative": 0.0,
        },
    },
    "Classical": {
        "orb_luminaries": {
            "major": 9.0,
            "sextile": 5.0,
            "adjustment": 3.0,
            "tension": 1.5,
            "creative": 1.0,
        },
        "orb_personal": {
            "major": 7.0,
            "sextile": 5.0,
            "adjustment": 3.0,
            "tension": 1.5,
            "creative": 1.0,
        },
        "orb_social": {
            "major": 9.0,
            "sextile": 5.0,
            "adjustment": 3.0,
            "tension": 1.5,
            "creative": 1.0,
        },
        "orb_transpersonal_chiron": {
            "major": 5.0,
            "sextile": 5.0,
            "adjustment": 3.0,
            "tension": 1.5,
            "creative": 1.0,
        },
        "orb_other_bodies": {
            "major": 2.0,
            "sextile": 1.5,
            "adjustment": 1.0,
            "tension": 1.0,
            "creative": 0.5,
        },
        "orb_points": {
            "major": 0.0,
            "sextile": 0.0,
            "adjustment": 0.0,
            "tension": 0.0,
            "creative": 0.0,
        },
    },
}

# =====================
# DERIVED LISTS AND MAPPINGS
# =====================
BODY_SYMBOLS: Dict[str, str] = {
    **LUMINARIES_SYMBOLS,
    **PERSONAL_PLANETS_SYMBOLS,
    **SOCIAL_PLANETS_SYMBOLS,
    **TRANSPERSONAL_PLANETS_SYMBOLS,
    **ASTEROIDS_SYMBOLS,
    **LUNAR_NODES_SYMBOLS,
    **LILITH_SYMBOLS,
    **ANGLES_SYMBOLS,
}

ALL_BODY_NAMES: List[str] = list(BODY_SYMBOLS.keys())
ALL_BODIES: List[str] = list(ALL_BODY_NAMES)

BODY_TYPE_MAPPINGS: Dict[str, BODY_TYPES] = {
    **{name: "Luminary" for name in LUMINARIES_SYMBOLS},
    **{
        name: "Planet"
        for name in {
            **PERSONAL_PLANETS_SYMBOLS,
            **SOCIAL_PLANETS_SYMBOLS,
            **TRANSPERSONAL_PLANETS_SYMBOLS,
        }
    },
    **{name: "Asteroid" for name in ASTEROIDS_SYMBOLS},
    **{name: "LunarNode" for name in LUNAR_NODES_SYMBOLS},
    **{name: "Lilith" for name in LILITH_SYMBOLS},
    **{name: "Axis" for name in ANGLES_SYMBOLS},
}
VALID_BODY_TYPES: List[BODY_TYPES] = sorted(
    set(BODY_TYPE_MAPPINGS.values())  # type: ignore[arg-type]
)

SIGN_NAMES_BY_DEGREE: List[str] = [
    "Aries",
    "Taurus",
    "Gemini",
    "Cancer",
    "Leo",
    "Virgo",
    "Libra",
    "Scorpio",
    "Sagittarius",
    "Capricorn",
    "Aquarius",
    "Pisces",
]

# =====================
# DIGNITY RULES
# =====================
DIGNITY_RULES: Dict[str, Dict[str, object]] = {
    "domicile": {
        "Sun": "Leo",
        "Moon": "Cancer",
        "Mercury": ["Gemini", "Virgo"],
        "Venus": ["Taurus", "Libra"],
        "Mars": "Aries",
        "Jupiter": "Sagittarius",
        "Saturn": "Capricorn",
        "Uranus": "Aquarius",
        "Neptune": "Pisces",
        "Pluto": "Scorpio",
    },
    "exaltation": {
        "Sun": "Aries",
        "Moon": "Taurus",
        "Mercury": "Virgo",
        "Venus": "Pisces",
        "Mars": "Capricorn",
        "Jupiter": "Cancer",
        "Saturn": "Libra",
        "Uranus": "Scorpio",
        "Neptune": "Leo",
        "Pluto": "Aries",
    },
    "detriment": {
        "Sun": "Aquarius",
        "Moon": "Capricorn",
        "Mercury": ["Sagittarius", "Pisces"],
        "Venus": ["Scorpio", "Aries"],
        "Mars": "Libra",
        "Jupiter": "Gemini",
        "Saturn": "Cancer",
        "Uranus": "Leo",
        "Neptune": "Virgo",
        "Pluto": "Taurus",
    },
    "fall": {
        "Sun": "Libra",
        "Moon": "Scorpio",
        "Mercury": "Pisces",
        "Venus": "Virgo",
        "Mars": "Cancer",
        "Jupiter": "Capricorn",
        "Saturn": "Aries",
        "Uranus": "Taurus",
        "Neptune": "Aquarius",
        "Pluto": "Virgo",
    },
}

MODALITIES: List[str] = ["Cardinal", "Fixed", "Mutable"]
ELEMENTS: List[str] = ["Fire", "Earth", "Air", "Water"]
POLARITIES: List[str] = ["Positive", "Negative"]

# =====================
# SWISS EPHEMERIS MAPPING
# =====================
PLANET_MAPPING_SWE: Dict[str, Optional[int]] = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mercury": swe.MERCURY,
    "Venus": swe.VENUS,
    "Mars": swe.MARS,
    "Jupiter": swe.JUPITER,
    "Saturn": swe.SATURN,
    "Uranus": swe.URANUS,
    "Neptune": swe.NEPTUNE,
    "Pluto": swe.PLUTO,
    "Ceres": 17,
    "Pallas": 18,
    "Juno": 19,
    "Vesta": 20,
    "Chiron": 15,
    "Pholus": swe.PHOLUS,
    "True Node": swe.TRUE_NODE,
    "Mean Node": swe.MEAN_NODE,
    "Lilith": swe.MEAN_APOG,
    "AC": swe.ASC,
    "MC": swe.MC,
    # IC, DC, and South Node are derived programmatically from MC, AC, and True Node.
    "IC": None,
    "DC": None,
    "South Node": None,
}

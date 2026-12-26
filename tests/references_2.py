# Jane Doe - ephemeris reference dataset 2
# born on Fr., 28 March 1997
# in Uskudar, TUR, 29e01, 41n01
# Time 4:00 p.m.
# Univ.Time 16:00

from datetime import datetime

BIRTH_DATE = datetime(1997, 3, 28, 16, 0)
BIRTH_LOCATION = (29.01, 41.01)
# 29e01, 41n01 in decimal degrees (decimal degree coordinates)
BIRTH_LOCATION_DETAILED = (29.0 + 1.0 / 60.0, 41.0 + 1.0 / 60.0)

# Planet data: Planet, Sign, Longitude, House, Speed, Latitude, Declination
PLANETS = {
    "Sun": {
        "sign": "Aries",
        "longitude": "8°0'44\"",
        "house": 7,
        "speed": "59'19\"",
        "latitude": "0°0'1\"N",
        "declination": "3°10'42\"N",
    },
    "Moon": {
        "sign": "Scorpio",
        "longitude": "29°6'19\"",
        "house": 2,
        "speed": "12°53'51\"",
        "latitude": "4°35'59\"N",
        "declination": "15°27'50\"S",
    },
    "Mercury": {
        "sign": "Aries",
        "longitude": "23°56'2\"",
        "house": 7,
        "speed": "1°41'36\"",
        "latitude": "1°13'44\"N",
        "declination": "10°25'40\"N",
    },
    "Venus": {
        "sign": "Aries",
        "longitude": "6°45'48\"",
        "house": 7,
        "speed": "1°14'33\"",
        "latitude": "1°21'25\"S",
        "declination": "1°26'18\"N",
    },
    "Mars": {
        "sign": "Virgo",
        "longitude": "22°27'13\"",
        "house": 12,
        "speed": "-21'17\"",
        "latitude": "3°23'28\"N",
        "declination": "6°6'32\"N",
    },
    "Jupiter": {
        "sign": "Aquarius",
        "longitude": "14°24'23\"",
        "house": 5,
        "speed": "11'2\"",
        "latitude": "0°29'53\"S",
        "declination": "16°59'3\"S",
    },
    "Saturn": {
        "sign": "Aries",
        "longitude": "9°57'54\"",
        "house": 7,
        "speed": "7'31\"",
        "latitude": "2°11'12\"S",
        "declination": "1°56'7\"N",
    },
    "Uranus": {
        "sign": "Aquarius",
        "longitude": "7°50'0\"",
        "house": 4,
        "speed": "2'9\"",
        "latitude": "0°35'20\"S",
        "declination": "18°52'40\"S",
    },
    "Neptune": {
        "sign": "Capricorn",
        "longitude": "29°38'12\"",
        "house": 4,
        "speed": "1'6\"",
        "latitude": "0°25'10\"N",
        "declination": "19°48'54\"S",
    },
    "Pluto": {
        "sign": "Sagittarius",
        "longitude": "5°29'19\"",
        "house": 3,
        "speed": '-40"',
        "latitude": "12°49'48\"N",
        "declination": "8°34'35\"S",
    },
    "Mean Node": {
        "sign": "Virgo",
        "longitude": "28°27'57\"",
        "house": 12,
        "speed": "-3'11\"",
        "latitude": "0°0'0\"N",
        "declination": "0°36'37\"N",
    },
    "True Node": {
        "sign": "Virgo",
        "longitude": "28°41'58\"",
        "house": 12,
        "speed": "-1'12\"",
        "latitude": "0°0'0\"N",
        "declination": "0°31'2\"N",
    },
    "Chiron": {
        "sign": "Scorpio",
        "longitude": "0°29'49\"",
        "house": 2,
        "speed": "-4'3\"",
        "latitude": "0°11'25\"S",
        "declination": "11°49'24\"S",
    },
}

# Houses data: House, Sign, Longitude, Declination
HOUSES = {
    1: {"sign": "Libra", "longitude": "4°3'16\"", "declination": "1°36'41\"S"},
    2: {"sign": "Scorpio", "longitude": "0°22'16\"", "declination": "11°36'5\"S"},
    3: {"sign": "Sagittarius", "longitude": "0°59'13\"", "declination": "20°21'17\"S"},
    4: {"sign": "Capricorn", "longitude": "4°42'9\"", "declination": "23°21'13\"S"},
    5: {"sign": "Aquarius", "longitude": "8°14'36\"", "declination": "18°12'11\"S"},
    6: {"sign": "Pisces", "longitude": "8°24'58\"", "declination": "8°24'49\"S"},
    7: {"sign": "Aries", "longitude": "4°3'16\"", "declination": "1°36'41\"N"},
    8: {"sign": "Taurus", "longitude": "0°22'16\"", "declination": "11°36'5\"N"},
    9: {"sign": "Gemini", "longitude": "0°59'13\"", "declination": "20°21'17\"N"},
    10: {"sign": "Cancer", "longitude": "4°42'9\"", "declination": "23°21'13\"N"},
    11: {"sign": "Leo", "longitude": "8°14'36\"", "declination": "18°12'11\"N"},
    12: {"sign": "Virgo", "longitude": "8°24'58\"", "declination": "8°24'49\"N"},
}

# Element and modality distributions (14 standard chart bodies)
DISTRIBUTIONS = {
    "Fire": {
        "Cardinal": ["Sun", "Mercury", "Venus", "Saturn"],
        "Fixed": [],
        "Mutable": ["Pluto"],
    },
    "Earth": {
        "Cardinal": ["Neptune"],
        "Fixed": [],
        "Mutable": ["Mars", "True Node"],
    },
    "Air": {
        "Cardinal": ["AC"],
        "Fixed": ["Jupiter", "Uranus"],
        "Mutable": [],
    },
    "Water": {
        "Cardinal": ["MC"],
        "Fixed": ["Moon", "Chiron"],
        "Mutable": [],
    },
}

# Aspects data: (Body1, Body2): {"type": ..., "orb": ...}
ASPECTS = {
    # Sun aspects
    ("Moon", "Sun"): {"type": "Trine", "orb": "8°54a"},
    ("Venus", "Sun"): {"type": "Conjunction", "orb": "1°15a"},
    ("Saturn", "Sun"): {"type": "Conjunction", "orb": "1°57a"},
    ("Uranus", "Sun"): {"type": "Sextile", "orb": "0°11s"},
    ("Pluto", "Sun"): {"type": "Trine", "orb": "2°31s"},
    ("AC", "Sun"): {"type": "Opposition", "orb": "-3°57a"},
    ("MC", "Sun"): {"type": "Square", "orb": "-3°19a"},
    # Moon aspects
    ("Mercury", "Moon"): {"type": "Biquintile", "orb": "0°50a"},
    ("Venus", "Moon"): {"type": "Trine", "orb": "7°39a"},
    ("Neptune", "Moon"): {"type": "Sextile", "orb": "0°32a"},
    ("Pluto", "Moon"): {"type": "Conjunction", "orb": "6°23a"},
    ("True Node", "Moon"): {"type": "Sextile", "orb": "0°24s"},
    ("Chiron", "Moon"): {"type": "Semisextile", "orb": "-1°23a"},
    ("AC", "Moon"): {"type": "Sextile", "orb": "-4°57s"},
    ("MC", "Moon"): {"type": "Biquintile", "orb": "0°24a"},
    # Mercury aspects
    ("Mars", "Mercury"): {"type": "Quincunx", "orb": "-1°29s"},
    ("Neptune", "Mercury"): {"type": "Square", "orb": "-5°42a"},
    ("Chiron", "Mercury"): {"type": "Opposition", "orb": "-6°34a"},
    ("MC", "Mercury"): {"type": "Quintile", "orb": "-1°14a"},
    # Venus aspects
    ("Saturn", "Venus"): {"type": "Conjunction", "orb": "3°12a"},
    ("Uranus", "Venus"): {"type": "Sextile", "orb": "-1°04a"},
    ("Pluto", "Venus"): {"type": "Trine", "orb": "1°16s"},
    ("AC", "Venus"): {"type": "Opposition", "orb": "-2°43a"},
    ("MC", "Venus"): {"type": "Square", "orb": "-2°04a"},
    # Mars aspects
    ("Uranus", "Mars"): {"type": "Sesquiquadrate", "orb": "0°23s"},
    ("Neptune", "Mars"): {"type": "Trine", "orb": "7°11s"},
    ("Pluto", "Mars"): {"type": "Quintile", "orb": "1°02s"},
    # Jupiter aspects
    ("Saturn", "Jupiter"): {"type": "Sextile", "orb": "-4°26s"},
    ("Uranus", "Jupiter"): {"type": "Conjunction", "orb": "6°34s"},
    ("True Node", "Jupiter"): {"type": "Sesquiquadrate", "orb": "0°42s"},
    # Saturn aspects
    ("Uranus", "Saturn"): {"type": "Sextile", "orb": "2°08s"},
    ("Neptune", "Saturn"): {"type": "Quintile", "orb": "-1°40a"},
    ("Pluto", "Saturn"): {"type": "Trine", "orb": "4°29s"},
    ("AC", "Saturn"): {"type": "Opposition", "orb": "-5°55a"},
    ("MC", "Saturn"): {"type": "Square", "orb": "-5°16a"},
    # Uranus aspects
    ("Neptune", "Uranus"): {"type": "Conjunction", "orb": "8°12s"},
    ("Pluto", "Uranus"): {"type": "Sextile", "orb": "2°21s"},
    ("Chiron", "Uranus"): {"type": "Square", "orb": "7°20s"},
    ("AC", "Uranus"): {"type": "Trine", "orb": "3°47a"},
    # Neptune aspects
    ("Pluto", "Neptune"): {"type": "Sextile", "orb": "-5°51a"},
    ("True Node", "Neptune"): {"type": "Trine", "orb": "0°56s"},
    ("Chiron", "Neptune"): {"type": "Square", "orb": "-0°52a"},
    ("AC", "Neptune"): {"type": "Trine", "orb": "-4°25s"},
    # Pluto aspects
    ("AC", "Pluto"): {"type": "Sextile", "orb": "1°26a"},
    ("MC", "Pluto"): {"type": "Quincunx", "orb": "0°47a"},
    # Chiron aspects
    ("MC", "Chiron"): {"type": "Trine", "orb": "-4°12s"},
}

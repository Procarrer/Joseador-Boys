"""
Datos del mundo del juego: clubes reales, nacionalidades y selecciones.
"""

# ── CLUBES POR LIGA ──────────────────────────────────────────────────────────
CLUBS = {
    "Liga Profesional (ARG)": [
        {"name": "River Plate",       "tier": 1, "prestige": 95, "city": "Buenos Aires"},
        {"name": "Boca Juniors",       "tier": 1, "prestige": 95, "city": "Buenos Aires"},
        {"name": "Racing Club",        "tier": 1, "prestige": 80, "city": "Avellaneda"},
        {"name": "Independiente",      "tier": 1, "prestige": 78, "city": "Avellaneda"},
        {"name": "San Lorenzo",        "tier": 1, "prestige": 76, "city": "Buenos Aires"},
        {"name": "Estudiantes LP",     "tier": 1, "prestige": 74, "city": "La Plata"},
        {"name": "Vélez Sársfield",    "tier": 1, "prestige": 73, "city": "Buenos Aires"},
        {"name": "Talleres",           "tier": 2, "prestige": 65, "city": "Córdoba"},
        {"name": "Huracán",            "tier": 2, "prestige": 60, "city": "Buenos Aires"},
        {"name": "Lanús",              "tier": 2, "prestige": 62, "city": "Lanús"},
    ],
    "LaLiga (ESP)": [
        {"name": "Real Madrid",        "tier": 1, "prestige": 100, "city": "Madrid"},
        {"name": "FC Barcelona",       "tier": 1, "prestige": 99,  "city": "Barcelona"},
        {"name": "Atlético de Madrid", "tier": 1, "prestige": 90,  "city": "Madrid"},
        {"name": "Sevilla FC",         "tier": 1, "prestige": 82,  "city": "Sevilla"},
        {"name": "Real Betis",         "tier": 1, "prestige": 75,  "city": "Sevilla"},
        {"name": "Athletic Club",      "tier": 1, "prestige": 74,  "city": "Bilbao"},
        {"name": "Villarreal CF",      "tier": 1, "prestige": 76,  "city": "Villarreal"},
        {"name": "Real Sociedad",      "tier": 1, "prestige": 77,  "city": "San Sebastián"},
    ],
    "Serie A (ITA)": [
        {"name": "Juventus FC",        "tier": 1, "prestige": 93, "city": "Turín"},
        {"name": "Inter de Milán",     "tier": 1, "prestige": 92, "city": "Milán"},
        {"name": "AC Milan",           "tier": 1, "prestige": 91, "city": "Milán"},
        {"name": "SSC Napoli",         "tier": 1, "prestige": 85, "city": "Nápoles"},
        {"name": "AS Roma",            "tier": 1, "prestige": 83, "city": "Roma"},
        {"name": "Lazio",              "tier": 1, "prestige": 80, "city": "Roma"},
    ],
    "Bundesliga (ALE)": [
        {"name": "Bayern München",     "tier": 1, "prestige": 97, "city": "Múnich"},
        {"name": "Borussia Dortmund",  "tier": 1, "prestige": 88, "city": "Dortmund"},
        {"name": "Bayer Leverkusen",   "tier": 1, "prestige": 82, "city": "Leverkusen"},
        {"name": "RB Leipzig",         "tier": 1, "prestige": 80, "city": "Leipzig"},
    ],
    "Premier League (ING)": [
        {"name": "Manchester City",    "tier": 1, "prestige": 98, "city": "Manchester"},
        {"name": "Arsenal FC",         "tier": 1, "prestige": 92, "city": "Londres"},
        {"name": "Liverpool FC",       "tier": 1, "prestige": 95, "city": "Liverpool"},
        {"name": "Chelsea FC",         "tier": 1, "prestige": 90, "city": "Londres"},
        {"name": "Manchester United",  "tier": 1, "prestige": 89, "city": "Manchester"},
        {"name": "Tottenham Hotspur",  "tier": 1, "prestige": 82, "city": "Londres"},
    ],
    "Ligue 1 (FRA)": [
        {"name": "Paris Saint-Germain","tier": 1, "prestige": 96, "city": "París"},
        {"name": "Olympique Lyon",     "tier": 1, "prestige": 80, "city": "Lyon"},
        {"name": "Olympique Marsella", "tier": 1, "prestige": 82, "city": "Marsella"},
        {"name": "AS Monaco",          "tier": 1, "prestige": 78, "city": "Mónaco"},
    ],
    "Brasileirão (BRA)": [
        {"name": "Flamengo",           "tier": 1, "prestige": 88, "city": "Río de Janeiro"},
        {"name": "Palmeiras",          "tier": 1, "prestige": 87, "city": "São Paulo"},
        {"name": "Corinthians",        "tier": 1, "prestige": 83, "city": "São Paulo"},
        {"name": "São Paulo FC",       "tier": 1, "prestige": 80, "city": "São Paulo"},
        {"name": "Atlético Mineiro",   "tier": 1, "prestige": 82, "city": "Belo Horizonte"},
    ],
    "MLS (USA)": [
        {"name": "LA Galaxy",          "tier": 1, "prestige": 72, "city": "Los Ángeles"},
        {"name": "Inter Miami CF",     "tier": 1, "prestige": 75, "city": "Miami"},
        {"name": "New York City FC",   "tier": 1, "prestige": 70, "city": "Nueva York"},
        {"name": "Seattle Sounders",   "tier": 1, "prestige": 68, "city": "Seattle"},
    ],
}

CLUBS["Liga Profesional (ARG)"].extend([
    {"name": "Rosario Central", "tier": 2, "prestige": 68, "city": "Rosario"},
    {"name": "Newell's Old Boys", "tier": 2, "prestige": 66, "city": "Rosario"},
    {"name": "Argentinos Juniors", "tier": 2, "prestige": 64, "city": "Buenos Aires"},
    {"name": "Godoy Cruz", "tier": 2, "prestige": 63, "city": "Mendoza"},
])
CLUBS["LaLiga (ESP)"].extend([
    {"name": "Valencia CF", "tier": 1, "prestige": 73, "city": "Valencia"},
    {"name": "Celta de Vigo", "tier": 2, "prestige": 66, "city": "Vigo"},
    {"name": "Getafe CF", "tier": 2, "prestige": 62, "city": "Getafe"},
])
CLUBS["Serie A (ITA)"].extend([
    {"name": "Atalanta BC", "tier": 1, "prestige": 78, "city": "Bergamo"},
    {"name": "Fiorentina", "tier": 1, "prestige": 74, "city": "Florencia"},
    {"name": "Torino FC", "tier": 2, "prestige": 66, "city": "Turin"},
])
CLUBS["Bundesliga (ALE)"].extend([
    {"name": "Eintracht Frankfurt", "tier": 1, "prestige": 76, "city": "Frankfurt"},
    {"name": "VfB Stuttgart", "tier": 1, "prestige": 74, "city": "Stuttgart"},
    {"name": "Borussia Monchengladbach", "tier": 2, "prestige": 69, "city": "Monchengladbach"},
])
CLUBS["Premier League (ING)"].extend([
    {"name": "Newcastle United", "tier": 1, "prestige": 80, "city": "Newcastle"},
    {"name": "Aston Villa", "tier": 1, "prestige": 78, "city": "Birmingham"},
    {"name": "Brighton & Hove Albion", "tier": 2, "prestige": 70, "city": "Brighton"},
    {"name": "West Ham United", "tier": 2, "prestige": 71, "city": "Londres"},
])
CLUBS["Ligue 1 (FRA)"].extend([
    {"name": "LOSC Lille", "tier": 1, "prestige": 73, "city": "Lille"},
    {"name": "Stade Rennais", "tier": 2, "prestige": 69, "city": "Rennes"},
    {"name": "OGC Nice", "tier": 2, "prestige": 68, "city": "Niza"},
])
CLUBS["BrasileirÃ£o (BRA)"].extend([
    {"name": "Fluminense", "tier": 1, "prestige": 78, "city": "Rio de Janeiro"},
    {"name": "Botafogo", "tier": 1, "prestige": 77, "city": "Rio de Janeiro"},
    {"name": "Gremio", "tier": 1, "prestige": 76, "city": "Porto Alegre"},
    {"name": "Internacional", "tier": 1, "prestige": 75, "city": "Porto Alegre"},
])
CLUBS["MLS (USA)"].extend([
    {"name": "Atlanta United", "tier": 1, "prestige": 67, "city": "Atlanta"},
    {"name": "Los Angeles FC", "tier": 1, "prestige": 73, "city": "Los Angeles"},
    {"name": "Columbus Crew", "tier": 1, "prestige": 66, "city": "Columbus"},
])

LEAGUE_CONTINENTS = {
    "Liga Profesional (ARG)": "CONMEBOL",
    "BrasileirÃ£o (BRA)": "CONMEBOL",
    "LaLiga (ESP)": "UEFA",
    "Serie A (ITA)": "UEFA",
    "Bundesliga (ALE)": "UEFA",
    "Premier League (ING)": "UEFA",
    "Ligue 1 (FRA)": "UEFA",
    "MLS (USA)": "CONCACAF",
}

CLUB_COMPETITIONS = {
    "UEFA": ["Champions League", "Europa League"],
    "CONMEBOL": ["Copa Libertadores", "Copa Sudamericana"],
    "CONCACAF": ["Concacaf Champions Cup"],
}

NATIONAL_COMPETITIONS = {
    "UEFA": ["Eurocopa", "Mundial"],
    "CONMEBOL": ["Copa America", "Mundial"],
    "CONCACAF": ["Copa Oro", "Mundial"],
    "AFC": ["Copa Asia", "Mundial"],
    "CAF": ["Copa Africana", "Mundial"],
}

# Lista plana de todos los clubes para búsqueda rápida
ALL_CLUBS = []
for league, clubs in CLUBS.items():
    for c in clubs:
        ALL_CLUBS.append({**c, "league": league, "continent": LEAGUE_CONTINENTS.get(league, "UEFA")})


# ── NACIONALIDADES + SELECCIONES ─────────────────────────────────────────────
NATIONALITIES = {
    "Argentina": {
        "flag": "🇦🇷",
        "national_team": "Selección Argentina",
        "confederation": "CONMEBOL",
        "prestige": 95,
    },
    "Brasil": {
        "flag": "🇧🇷",
        "national_team": "Selección Brasil",
        "confederation": "CONMEBOL",
        "prestige": 94,
    },
    "Uruguay": {
        "flag": "🇺🇾",
        "national_team": "Selección Uruguay",
        "confederation": "CONMEBOL",
        "prestige": 82,
    },
    "Colombia": {
        "flag": "🇨🇴",
        "national_team": "Selección Colombia",
        "confederation": "CONMEBOL",
        "prestige": 78,
    },
    "Chile": {
        "flag": "🇨🇱",
        "national_team": "Selección Chile",
        "confederation": "CONMEBOL",
        "prestige": 72,
    },
    "España": {
        "flag": "🇪🇸",
        "national_team": "Selección España",
        "confederation": "UEFA",
        "prestige": 92,
    },
    "Francia": {
        "flag": "🇫🇷",
        "national_team": "Selección Francia",
        "confederation": "UEFA",
        "prestige": 93,
    },
    "Alemania": {
        "flag": "🇩🇪",
        "national_team": "Selección Alemania",
        "confederation": "UEFA",
        "prestige": 88,
    },
    "Italia": {
        "flag": "🇮🇹",
        "national_team": "Selección Italia",
        "confederation": "UEFA",
        "prestige": 87,
    },
    "Inglaterra": {
        "flag": "🏴󠁧󠁢󠁥󠁮󠁧󠁿",
        "national_team": "Selección Inglaterra",
        "confederation": "UEFA",
        "prestige": 85,
    },
    "Portugal": {
        "flag": "🇵🇹",
        "national_team": "Selección Portugal",
        "confederation": "UEFA",
        "prestige": 86,
    },
    "México": {
        "flag": "🇲🇽",
        "national_team": "Selección México",
        "confederation": "CONCACAF",
        "prestige": 74,
    },
    "Japón": {
        "flag": "🇯🇵",
        "national_team": "Selección Japón",
        "confederation": "AFC",
        "prestige": 76,
    },
    "Nigeria": {
        "flag": "🇳🇬",
        "national_team": "Selección Nigeria",
        "confederation": "CAF",
        "prestige": 73,
    },
    "Senegal": {
        "flag": "🇸🇳",
        "national_team": "Selección Senegal",
        "confederation": "CAF",
        "prestige": 75,
    },
    "Marruecos": {
        "flag": "🇲🇦",
        "national_team": "Selección Marruecos",
        "confederation": "CAF",
        "prestige": 77,
    },
    "Países Bajos": {
        "flag": "🇳🇱",
        "national_team": "Selección Países Bajos",
        "confederation": "UEFA",
        "prestige": 84,
    },
    "Croacia": {
        "flag": "🇭🇷",
        "national_team": "Selección Croacia",
        "confederation": "UEFA",
        "prestige": 80,
    },
}

NATIONALITY_LIST = sorted(NATIONALITIES.keys())


# ── POSICIONES ────────────────────────────────────────────────────────────────
POSITIONS = {
    "Delantero Centro": {
        "abbr": "DC",
        "key_stats": ["skill", "finishing"],
        "goal_weight": 0.9,
        "assist_weight": 0.2,
        "rating_bonus": 0.0,
    },
    "Extremo": {
        "abbr": "EX",
        "key_stats": ["skill", "speed"],
        "goal_weight": 0.6,
        "assist_weight": 0.6,
        "rating_bonus": 0.1,
    },
    "Mediocampista Ofensivo": {
        "abbr": "MO",
        "key_stats": ["skill", "vision"],
        "goal_weight": 0.4,
        "assist_weight": 0.7,
        "rating_bonus": 0.2,
    },
    "Mediocampista Central": {
        "abbr": "MC",
        "key_stats": ["skill", "stamina"],
        "goal_weight": 0.2,
        "assist_weight": 0.5,
        "rating_bonus": 0.3,
    },
    "Mediocampista Defensivo": {
        "abbr": "MD",
        "key_stats": ["skill", "defending"],
        "goal_weight": 0.05,
        "assist_weight": 0.3,
        "rating_bonus": 0.4,
    },
    "Lateral": {
        "abbr": "LAT",
        "key_stats": ["skill", "speed"],
        "goal_weight": 0.1,
        "assist_weight": 0.4,
        "rating_bonus": 0.3,
    },
    "Defensor Central": {
        "abbr": "DFC",
        "key_stats": ["skill", "defending"],
        "goal_weight": 0.05,
        "assist_weight": 0.1,
        "rating_bonus": 0.5,
    },
    "Arquero": {
        "abbr": "ARQ",
        "key_stats": ["skill", "reflexes"],
        "goal_weight": 0.0,
        "assist_weight": 0.0,
        "rating_bonus": 0.6,
    },
}

POSITION_LIST = list(POSITIONS.keys())

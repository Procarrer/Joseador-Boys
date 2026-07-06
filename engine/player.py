"""
Modelo del jugador con todas las estadísticas del juego.
"""
from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class Player:
    # ── Identidad ─────────────────────────────────────────────────
    name:         str = "Jugador"
    age:          int = 17
    nationality:  str = "Argentina"
    flag:         str = "🇦🇷"
    position:     str = "Delantero Centro"
    player_id:    int = 0
    starting_league: str = ""

    # ── Club ──────────────────────────────────────────────────────
    club_name:    str = "Sin club"
    club_league:  str = "—"
    club_tier:    int = 2
    club_prestige: int = 50
    club_continent: str = "CONMEBOL"

    # ── Estado con el DT ──────────────────────────────────────────
    dt_relationship: int = 50    # 0-100: relación con el DT
    is_starter:   bool = False   # ¿titular?
    is_called:    bool = False   # ¿convocado este día?
    bench_days:   int = 0        # días consecutivos en el banco

    # ── Selección nacional ────────────────────────────────────────
    national_team:     str  = ""
    national_caps:     int  = 0
    national_goals:    int  = 0
    national_called:   bool = False
    national_competition: str = ""

    # ── Atributos futbolísticos (0-100) ──────────────────────────
    skill:       int = 30
    finishing:   int = 25
    speed:       int = 35
    stamina:     int = 40
    vision:      int = 30
    defending:   int = 20
    reflexes:    int = 25   # para arqueros

    # ── Estado físico ─────────────────────────────────────────────
    fitness:     int = 70   # forma física general
    energy:      int = 80   # energía diaria (0-100)
    health:      int = 100  # salud (0-100)
    stress:      int = 20   # estrés (0-100)

    # ── Lesión ────────────────────────────────────────────────────
    injured:         bool = False
    injury_name:     str  = ""
    injury_days_left: int = 0
    injury_history:  list = field(default_factory=list)

    # ── Bloqueo por estrés ────────────────────────────────────────
    stress_block_days: int = 0   # días sin poder hacer nada

    # ── Estadísticas de carrera ───────────────────────────────────
    goals:       int = 0
    assists:     int = 0
    matches:     int = 0
    saves:       int = 0         # para arqueros
    clean_sheets: int = 0
    yellow_cards: int = 0
    red_cards:   int = 0
    rating_sum:  float = 0.0
    last_rating: float = 5.0
    salary:      int = 600
    season_matches: int = 0
    season_goals: int = 0
    season_assists: int = 0
    season_saves: int = 0
    season_clean_sheets: int = 0
    season_rating_sum: float = 0.0

    # ── Vida real ─────────────────────────────────────────────────
    money:       int = 1500
    happiness:   int = 60
    fame:        int = 0
    fan_love:    int = 50

    # ── Relaciones ────────────────────────────────────────────────
    partner:          Optional[str] = None
    relationship:     int = 0
    partner_happiness: int = 0

    # ── Casino ────────────────────────────────────────────────────
    gambling_debt:  int = 0
    casino_visits:  int = 0
    casino_banned:  bool = False

    # ── Progresión temporal ───────────────────────────────────────
    day:         int = 1     # día absoluto del juego
    season:      int = 1
    match_day:   int = 1     # jornada de liga actual (1-38)
    # partido obligatorio: cada 3 días hay jornada
    next_match_day: int = 3  # día en que cae el próximo partido
    next_cup_day: int = 12
    available_competitions: list = field(default_factory=list)
    competition_matches: dict = field(default_factory=dict)

    # ── Historial ─────────────────────────────────────────────────
    history:     list = field(default_factory=list)
    notifications: list = field(default_factory=list)
    awards:      list = field(default_factory=list)
    trophies:    list = field(default_factory=list)
    season_records: list = field(default_factory=list)

    # ── Game over ─────────────────────────────────────────────────
    game_over:     bool = False
    game_over_msg: str  = ""
    retired:       bool = False

    # ── Serialización ─────────────────────────────────────────────
    def to_dict(self) -> dict:
        d = asdict(self)
        d["history"]       = self.history[-20:]
        d["notifications"] = self.notifications[-5:]
        d["avg_rating"]    = self.avg_rating()
        d["season_avg_rating"] = self.season_avg_rating()
        d["real_age"]      = self.real_age()
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "Player":
        p = cls()
        skip = {"avg_rating", "season_avg_rating", "real_age"}
        for k, v in d.items():
            if k not in skip and hasattr(p, k):
                setattr(p, k, v)
        return p

    # ── Helpers ───────────────────────────────────────────────────
    def avg_rating(self) -> float:
        if self.matches == 0:
            return 0.0
        return round(self.rating_sum / self.matches, 1)

    def season_avg_rating(self) -> float:
        if self.season_matches == 0:
            return 0.0
        return round(self.season_rating_sum / self.season_matches, 1)

    def real_age(self) -> int:
        return self.age + (self.day // 365)

    def is_blocked(self) -> bool:
        """No puede hacer nada si: sin energía, lesionado o bloqueo por estrés."""
        if self.energy <= 0:
            return True
        if self.injured:
            return True
        if self.stress_block_days > 0:
            return True
        return False

    def block_reason(self) -> str:
        if self.stress_block_days > 0:
            return f"Colapso por estrés — bloqueado {self.stress_block_days} día(s) más."
        if self.energy <= 0:
            return "Sin energía — necesitás descansar antes de hacer cualquier cosa."
        if self.injured:
            return f"Lesionado: {self.injury_name} — {self.injury_days_left} día(s) de recuperación."
        return ""

    def apply_injury(self, name: str, days: int, health_loss: int, source: str):
        self.injured = True
        self.injury_name = name
        self.injury_days_left = days
        self.health -= health_loss
        self.injury_history.append({
            "day": self.day,
            "season": self.season,
            "name": name,
            "days": days,
            "source": source,
        })
        self.notifications.append(f"Lesion: {name}. Recuperacion estimada: {days} dias.")

    def record_match_stats(self, md: dict):
        self.matches += 1
        self.rating_sum += md["rating"]
        self.last_rating = md["rating"]
        self.goals += md["scored"]
        self.assists += md["assisted"]
        self.saves += md["saves"]
        if md["clean_sheet"]:
            self.clean_sheets += 1
        if md["yellow"]:
            self.yellow_cards += 1
        if md["red"]:
            self.red_cards += 1

        self.season_matches += 1
        self.season_rating_sum += md["rating"]
        self.season_goals += md["scored"]
        self.season_assists += md["assisted"]
        self.season_saves += md["saves"]
        if md["clean_sheet"]:
            self.season_clean_sheets += 1

    def reset_season_stats(self):
        self.season_matches = 0
        self.season_goals = 0
        self.season_assists = 0
        self.season_saves = 0
        self.season_clean_sheets = 0
        self.season_rating_sum = 0.0

    def performance_mod(self) -> float:
        """Multiplicador 0.4–1.3 de rendimiento en partido."""
        e = self.energy / 100
        f = self.fitness / 100
        s = 1.0 - (self.stress / 150)
        h = self.health / 100
        return round(max(0.4, min(1.3, e * 0.3 + f * 0.35 + s * 0.2 + h * 0.15)), 2)

    def clamp(self):
        int_stats = [
            ("skill",0,100),("finishing",0,100),("speed",0,100),("stamina",0,100),
            ("vision",0,100),("defending",0,100),("reflexes",0,100),
            ("fitness",0,100),("energy",0,100),("health",0,100),("stress",0,100),
            ("happiness",0,100),("fame",0,100),("fan_love",0,100),
            ("dt_relationship",0,100),("relationship",0,100),("partner_happiness",0,100),
            ("money",-500_000,10_000_000),("salary",0,500_000),
        ]
        for attr, lo, hi in int_stats:
            setattr(self, attr, max(lo, min(hi, getattr(self, attr))))
        self.last_rating = round(max(1.0, min(10.0, self.last_rating)), 1)

    def advance_day(self):
        """Avanza un día y cobra sueldo proporcional."""
        self.day += 1
        daily_salary = self.salary // 30
        self.money += daily_salary

        # Reducir contadores de bloqueo
        if self.stress_block_days > 0:
            self.stress_block_days -= 1
        if self.injury_days_left > 0:
            self.injury_days_left -= 1
            if self.injury_days_left <= 0:
                self.injured = False
                self.injury_name = ""
                self.fitness = max(40, self.fitness - 10)
                self.notifications.append("✅ Te recuperaste de la lesión. Podés volver a entrenar.")

        # Recuperación natural de energía leve
        if not self.injured:
            self.energy = min(100, self.energy + 5)

        return daily_salary

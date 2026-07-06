"""
Motor principal de simulación. Orquesta toda la lógica del juego.
"""
import random
from engine.player import Player
from engine.actions import ACTIONS
from engine.database import save_season
from engine.match_engine import INJURIES, simulate_match
from engine.events import get_random_event
from engine.world_data import (
    ALL_CLUBS, CLUBS, CLUB_COMPETITIONS, LEAGUE_CONTINENTS,
    NATIONALITIES, NATIONAL_COMPETITIONS, POSITIONS,
)


PARTNER_NAMES = [
    "Valentina","Sofía","Camila","Lucía","Isabella",
    "Martina","Daniela","Florencia","Agustina","Natalia",
    "Renata","Catalina","Jimena","Belén","Micaela",
]


class SimulationEngine:

    def __init__(self, name: str, position: str, nationality: str, starting_league: str = "Liga Profesional (ARG)"):
        p = Player()
        p.name        = name
        p.position    = position
        p.nationality = nationality
        p.starting_league = starting_league if starting_league in CLUBS else "Liga Profesional (ARG)"
        nat_data      = NATIONALITIES.get(nationality, {})
        p.flag        = nat_data.get("flag", "🏳️")
        p.national_team = nat_data.get("national_team", "")

        # Asignar club de bajo tier al inicio en la liga elegida
        league_clubs = [c for c in ALL_CLUBS if c["league"] == p.starting_league]
        starter_clubs = [c for c in league_clubs if c["tier"] >= 2 and c["prestige"] < 72]
        club = random.choice(starter_clubs or league_clubs or ALL_CLUBS)
        p.club_name    = club["name"]
        p.club_league  = club["league"]
        p.club_tier    = club["tier"]
        p.club_prestige = club["prestige"]
        p.club_continent = club.get("continent", LEAGUE_CONTINENTS.get(p.club_league, "UEFA"))
        p.available_competitions = self._club_competitions_for(p)
        p.national_competition = self._national_competition_for(p)

        self.player = p

    # ── Serialización ──────────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        d = self.player.to_dict()
        d["available"]      = self._available_actions()
        d["match_due"]      = self._is_match_day()
        d["pending_event"]  = self._get_pending_event()
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "SimulationEngine":
        eng = cls.__new__(cls)
        eng.player = Player.from_dict(data)
        eng._pending_event_cache = data.get("_pending_event_cache")
        return eng

    def _club_competitions_for(self, p: Player) -> list[str]:
        continent = getattr(p, "club_continent", "") or LEAGUE_CONTINENTS.get(p.club_league, "UEFA")
        comps = CLUB_COMPETITIONS.get(continent, [])
        if p.club_prestige >= 82:
            return comps[:1]
        if p.club_prestige >= 70 and len(comps) > 1:
            return comps[1:2]
        return []

    def _national_competition_for(self, p: Player) -> str:
        conf = NATIONALITIES.get(p.nationality, {}).get("confederation", "UEFA")
        comps = NATIONAL_COMPETITIONS.get(conf, ["Mundial"])
        if p.season % 4 == 0:
            return "Mundial"
        return comps[0]

    def _competition_action_allowed(self, action_id: str) -> bool:
        p = self.player
        if p.game_over:
            return False
        action_comp = {
            "jugar_champions": "Champions League",
            "jugar_libertadores": "Copa Libertadores",
            "jugar_mundial": "Mundial",
            "jugar_eurocopa": "Eurocopa",
            "jugar_copa_america": "Copa America",
        }
        comp = action_comp.get(action_id)
        if not comp:
            return True
        if action_id in ("jugar_champions", "jugar_libertadores"):
            return comp in p.available_competitions and p.day >= p.next_cup_day
        return p.national_called and p.national_competition == comp

    # ── Acciones disponibles ───────────────────────────────────────────────────

    def _check_requires(self, requires: dict) -> bool:
        p = self.player
        for key, condition in requires.items():
            if key == "partner":
                if condition is True  and p.partner is None:     return False
                if condition is False and p.partner is not None: return False
                continue
            if key == "not_blocked":
                if condition and p.is_blocked(): return False
                continue
            if key == "not_injured":
                if condition and p.injured: return False
                continue
            if key == "casino_banned":
                if condition is False and p.casino_banned: return False
                continue
            if key == "national_called":
                if condition and not p.national_called: return False
                continue
            value = getattr(p, key, 0)
            if isinstance(condition, tuple):
                lo, hi = condition
                if lo is not None and value < lo: return False
                if hi is not None and value > hi: return False
            else:
                if value < condition: return False
        return True

    def _available_actions(self) -> list[dict]:
        if self.player.game_over:
            return []
        out = []
        for act in ACTIONS.values():
            if not self._competition_action_allowed(act["id"]):
                continue
            if self._check_requires(act.get("requires", {})):
                out.append({
                    "id":       act["id"],
                    "label":    act["label"],
                    "icon":     act["icon"],
                    "category": act["category"],
                    "desc":     act["desc"],
                    "dynamic":  act.get("_dynamic", False),
                })
        return out

    def _is_match_day(self) -> bool:
        return self.player.day >= self.player.next_match_day

    def _get_pending_event(self) -> dict | None:
        if random.random() < 0.18:
            return get_random_event(self.player)
        return None

    # ── Aplicar acción ─────────────────────────────────────────────────────────

    def apply_action(self, action_id: str) -> dict:
        p = self.player

        if p.game_over:
            return {"error": "El juego terminó."}

        # ── Verificar bloqueos ────────────────────────────────────────────────
        if p.is_blocked() and action_id not in ("descansar", "ir_medico", "llamar_familia",
                                                 "hablar_pareja", "redes_sociales", "nutricion"):
            return {"error": p.block_reason()}

        act = ACTIONS.get(action_id)
        if not act:
            return {"error": f"Acción desconocida: {action_id}"}
        if not self._check_requires(act.get("requires", {})):
            return {"error": "No cumplís los requisitos para esta acción."}

        # ── Cobrar sueldo y avanzar día ───────────────────────────────────────
        daily_wage = p.advance_day()

        # ── Router ────────────────────────────────────────────────────────────
        if act.get("_dynamic"):
            result = self._dynamic_action(action_id, act)
        else:
            result = self._static_action(act)

        # ── Relaciones especiales ─────────────────────────────────────────────
        if act.get("_sets_partner") and p.partner is None:
            p.partner = random.choice(PARTNER_NAMES)
            p.relationship = 60
            p.partner_happiness = 70
            result["partner_new"] = p.partner

        if act.get("_ends_partner"):
            result["partner_ended"] = p.partner
            p.partner = None
            p.relationship = 0
            p.partner_happiness = 0

        # ── Desgaste natural de pareja ────────────────────────────────────────
        if p.partner:
            p.partner_happiness = max(0, p.partner_happiness - 2)
            if p.partner_happiness <= 0 and random.random() < 0.3:
                result["auto_breakup"] = p.partner
                p.partner = None
                p.relationship = 0
                p.happiness -= 20
                p.stress += 15
                result.setdefault("event", "")
                result["event"] += f" {result.get('partner_ended', '')} te dejó. No aguantó más el ritmo del fútbol."

        # ── Verificar temporada nueva ─────────────────────────────────────────
        if p.day > p.next_match_day and action_id == "jugar_partido":
            p.next_match_day = p.day + random.randint(2, 4)
            p.match_day += 1
            if p.match_day > 38:
                p.match_day = 1
                p.season += 1
                result["season_up"] = True
                self._end_of_season_bonuses()

        p.clamp()
        self._check_game_over()

        result["daily_wage"]    = daily_wage
        result["game_over"]     = p.game_over
        result["game_over_msg"] = p.game_over_msg
        result.setdefault("icon",  act.get("icon", "⚽"))
        result.setdefault("label", act.get("label", action_id))

        # Log
        p.history.append({
            "day":    p.day,
            "action": result.get("label", act["label"]),
            "icon":   result.get("icon",  act["icon"]),
            "event":  result.get("event", ""),
        })

        return result

    # ── Acción estática ────────────────────────────────────────────────────────

    def _static_action(self, act: dict) -> dict:
        p = self.player
        changes = {}
        for stat, delta in act.get("effects", {}).items():
            if stat == "salary":
                p.salary += delta; changes[stat] = delta
            elif hasattr(p, stat):
                old = getattr(p, stat)
                setattr(p, stat, old + delta)
                changes[stat] = delta

        # Evento por posición o genérico
        events_by_pos = act.get("events_by_pos", {})
        if events_by_pos:
            pool = events_by_pos.get(p.position, list(events_by_pos.values())[0])
        else:
            pool = act.get("events", ["Acción completada."])
        event = random.choice(pool) if pool else "Acción completada."
        injury_notice = self._maybe_training_injury(act)
        if injury_notice:
            event += " " + injury_notice

        return {"event": event, "changes": changes, "icon": act["icon"], "label": act["label"]}

    # ── Acciones dinámicas ─────────────────────────────────────────────────────

    def _maybe_training_injury(self, act: dict) -> str:
        p = self.player
        if act.get("category") != "entrenamiento" or act["id"] in ("descansar", "ir_medico", "nutricion"):
            return ""
        risk = 0.02
        if p.health < 55:
            risk += 0.06
        if p.energy < 25:
            risk += 0.05
        if p.stress > 70:
            risk += 0.04
        if random.random() >= risk:
            return ""
        name, lo, hi = random.choice(INJURIES)
        days = max(3, random.randint(lo, hi) // 2)
        p.apply_injury(name, days, random.randint(8, 20), "entrenamiento")
        return f"Al forzar el cuerpo sufriste {name}. Estaras fuera {days} dias."

    def _dynamic_action(self, action_id: str, act: dict) -> dict:
        dispatch = {
            "jugar_partido":      self._do_match,
            "partido_seleccion":  lambda: self._do_match(is_national=True),
            "hablar_dt":          self._do_hablar_dt,
            "pedir_traspaso":     self._do_traspaso,
            "casino_ruleta":      lambda: self._do_casino("ruleta"),
            "casino_poker":       lambda: self._do_casino("poker"),
            "casino_blackjack":   lambda: self._do_casino("blackjack"),
            "apostar_partido":    self._do_apostar_propio,
            "pelea_hinchada":     self._do_pelea_hinchada,
            "jugar_champions":     lambda: self._do_competition_match("Champions League"),
            "jugar_libertadores":  lambda: self._do_competition_match("Copa Libertadores"),
            "jugar_mundial":       lambda: self._do_competition_match("Mundial", is_national=True),
            "jugar_eurocopa":      lambda: self._do_competition_match("Eurocopa", is_national=True),
            "jugar_copa_america":  lambda: self._do_competition_match("Copa America", is_national=True),
            "retirarse":           self._do_retire,
        }
        fn = dispatch.get(action_id)
        return fn() if fn else {"event": "Sin lógica implementada.", "changes": {}}

    # ── PARTIDO ────────────────────────────────────────────────────────────────

    def _do_match(self, is_national=False) -> dict:
        p = self.player

        # ¿Está citado el DT?
        threshold = 35 + (p.club_prestige // 5)
        called_by_dt = p.skill >= threshold and p.fitness >= 30 and not p.injured

        if not called_by_dt:
            p.bench_days += 1
            p.dt_relationship = max(0, p.dt_relationship - 3)
            p.happiness -= 8
            p.stress    += 5
            return {
                "event":       f"No fuiste citado por el DT para este partido. Necesitás un nivel de habilidad de al menos {threshold} (actual: {p.skill}) y buena forma física.",
                "icon":        "🪑",
                "label":       "No citado",
                "not_called":  True,
                "changes":     {"happiness": -8, "stress": 5},
                "threshold":   threshold,
            }

        # ¿Titular o suplente?
        starter_threshold = threshold + 15
        is_starter = p.skill >= starter_threshold and p.dt_relationship >= 40

        result = simulate_match(p, is_national=is_national)
        md     = result

        # Aplicar efectos
        p.record_match_stats(md)

        p.energy        -= md["energy_cost"]
        p.fitness       += md["fitness_gain"]
        p.fame          += md["fame_gain"]
        p.happiness     += md["happiness_d"]
        p.fan_love      += md["fan_delta"]
        p.dt_relationship += md["dt_delta"]
        p.money         += md["goal_bonus"]
        p.stress        += random.randint(8, 18)

        if is_national:
            p.national_caps += 1
            p.national_goals += md["scored"]
            p.national_called = False

        # Lesión
        if md["injured"] and md["injury_data"]:
            inj = md["injury_data"]
            p.apply_injury(inj["name"], inj["days"], random.randint(20, 35), "partido")

        p.is_starter  = is_starter
        p.bench_days  = 0

        return {
            "event":        md["event_text"],
            "icon":         "🏟️" if not is_national else "🌍",
            "label":        "Partido" if not is_national else "Partido de selección",
            "changes":      {
                "energy":   -md["energy_cost"], "fitness": md["fitness_gain"],
                "fame":     md["fame_gain"],     "happiness": md["happiness_d"],
                "fan_love": md["fan_delta"],
            },
            "match_detail": {
                "rating":       md["rating"],
                "scored":       md["scored"],
                "assisted":     md["assisted"],
                "saves":        md["saves"],
                "clean_sheet":  md["clean_sheet"],
                "team_score":   md["team_score"],
                "rival_score":  md["rival_score"],
                "rival_name":   md["rival_name"],
                "win":          md["win"],
                "draw":         md["draw"],
                "yellow":       md["yellow"],
                "red":          md["red"],
                "injured":      md["injured"],
                "goal_bonus":   md["goal_bonus"],
                "starter":      is_starter,
                "is_national":  is_national,
            },
        }

    def _do_competition_match(self, competition: str, is_national=False) -> dict:
        p = self.player
        if is_national and p.national_competition != competition:
            return {"event": f"Todavia no estas convocado para {competition}.", "changes": {}, "icon": "🌍", "label": competition}
        if not is_national and competition not in p.available_competitions:
            return {"event": f"Tu club no esta clasificado a {competition}.", "changes": {}, "icon": "🏆", "label": competition}

        result = self._do_match(is_national=is_national)
        if result.get("not_called"):
            return result

        p.competition_matches[competition] = p.competition_matches.get(competition, 0) + 1
        rounds = p.competition_matches[competition]
        bonus = 2500 + (rounds * 600)
        p.money += bonus
        p.fame += 8 if not is_national else 12
        result["label"] = competition
        result["icon"] = "🏆" if not is_national else "🌍"
        result["event"] = f"{competition}: " + result["event"] + f" Premio por competicion: ${bonus:,}."
        result["changes"]["money"] = result["changes"].get("money", 0) + bonus
        result["changes"]["fame"] = result["changes"].get("fame", 0) + (8 if not is_national else 12)

        won_title = rounds >= 7 and result.get("match_detail", {}).get("win") and p.last_rating >= 6.5
        if won_title:
            trophy = f"{competition} T{p.season}"
            if trophy not in p.trophies:
                p.trophies.append(trophy)
                p.notifications.append(f"Titulo ganado: {trophy}.")
                result["trophy"] = trophy
        if not is_national:
            p.next_cup_day = p.day + random.randint(8, 14)
        return result

    def _do_retire(self) -> dict:
        p = self.player
        p.retired = True
        p.game_over = True
        p.game_over_msg = (
            f"Te retiraste a los {p.real_age()} anos con {p.matches} partidos, "
            f"{p.goals} goles, {p.assists} asistencias, {len(p.awards)} premios "
            f"y {len(p.trophies)} titulos."
        )
        return {
            "event": "Anunciaste tu retiro. La carrera queda guardada en la base de datos.",
            "icon": "👟",
            "label": "Retiro",
            "changes": {},
            "game_over": True,
            "game_over_msg": p.game_over_msg,
        }

    # ── DT ─────────────────────────────────────────────────────────────────────

    def _do_hablar_dt(self) -> dict:
        p = self.player
        rel = p.dt_relationship

        if rel >= 70:
            p.dt_relationship += 8
            p.salary          += 300
            p.happiness       += 8
            event = "El DT te recibió con una sonrisa. Te prometió más minutos y un ajuste de sueldo. La confianza es mutua."
        elif rel >= 40:
            p.dt_relationship += 12
            p.stress          += 10
            event = "La conversación fue productiva. El DT explicó qué espera de vos y cómo vas a tener más oportunidades."
        else:
            p.dt_relationship -= 5
            p.stress          += 18
            p.happiness       -= 8
            event = "La reunión fue tensa. El DT fue directo: 'Tus actitudes no son las de un profesional. Cambiá o no vas a jugar.'"

        return {"event": event, "icon": "🗣️", "label": "Hablar con el DT",
                "changes": {"dt_relationship": p.dt_relationship, "stress": p.stress}}

    # ── TRASPASO ───────────────────────────────────────────────────────────────

    def _do_traspaso(self) -> dict:
        p = self.player
        # Buscar un club de mayor tier/prestige
        better = [c for c in ALL_CLUBS if c["prestige"] > p.club_prestige + 10]
        if not better:
            return {"event": "No hay clubes interesados en este momento. Seguí creciendo.", "icon": "✈️", "label": "Traspaso", "changes": {}}

        new_club = random.choice(better)
        old_club = p.club_name
        p.club_name     = new_club["name"]
        p.club_league   = new_club["league"]
        p.club_tier     = new_club["tier"]
        p.club_prestige = new_club["prestige"]
        p.club_continent = new_club.get("continent", LEAGUE_CONTINENTS.get(p.club_league, "UEFA"))
        p.available_competitions = self._club_competitions_for(p)
        p.next_cup_day = p.day + random.randint(8, 14)
        p.salary        = int(p.salary * 1.4)
        p.money        += 10000
        p.fame         += 20
        p.stress       += 20
        p.dt_relationship = 50  # reset relación con nuevo DT

        event = f"¡TRASPASO CERRADO! De {old_club} a {new_club['name']} ({new_club['league']}). Nuevo capítulo en tu carrera."
        return {"event": event, "icon": "✈️", "label": "Traspaso",
                "changes": {"salary": p.salary, "fame": 20, "money": 10000},
                "transfer": {"from": old_club, "to": new_club["name"], "league": new_club["league"]}}

    # ── CASINO ─────────────────────────────────────────────────────────────────

    def _do_casino(self, game_type: str) -> dict:
        p = self.player
        p.casino_visits += 1
        p.stress        += 8

        bet_limits = {"ruleta": (500, 6000), "poker": (1000, 9000), "blackjack": (300, 4000)}
        lo, hi     = bet_limits[game_type]
        bet        = min(max(p.money // 3, lo), hi, p.money)
        bet        = max(lo, bet)

        win_odds = {"ruleta": 0.44, "poker": 0.42, "blackjack": 0.46}
        win = random.random() < win_odds[game_type]

        icons = {"ruleta": "🎰", "poker": "🃏", "blackjack": "🂡"}
        names = {"ruleta": "Ruleta", "poker": "Póker", "blackjack": "Blackjack"}

        if win:
            mult  = random.uniform(1.6, 3.8)
            gain  = int(bet * mult)
            p.money     += gain
            p.happiness += 14
            event = f"¡Noche mágica en {names[game_type]}! Apostaste ${bet:,} y ganaste ${gain:,}. La adrenalina es adictiva."
            changes = {"money": gain, "happiness": 14}
        else:
            p.money -= bet
            if p.money < 0:
                p.gambling_debt += abs(p.money)
            p.happiness -= 10
            p.stress    += 12
            event = f"La suerte no estuvo de tu lado en {names[game_type]}. Perdiste ${bet:,}."
            changes = {"money": -bet, "happiness": -10, "stress": 12}

        # Consecuencias de adicción
        if p.casino_visits >= 5:
            p.fitness      -= 4
            p.dt_relationship -= 5
            if p.partner:
                p.partner_happiness -= 15
            event += " Tu entorno empieza a preocuparse por la frecuencia con la que vas al casino."

        if p.casino_visits >= 8:
            p.casino_banned = True
            event += " ⛔ El club te prohibió la entrada al casino por contrato."

        return {"event": event, "icon": icons[game_type], "label": names[game_type],
                "changes": changes, "casino_detail": {"bet": bet, "win": win, "game": game_type}}

    def _do_apostar_propio(self) -> dict:
        p = self.player
        p.casino_visits += 1
        bet     = 2000
        caught  = random.random() < 0.32

        if caught:
            fine = bet * 6
            p.money      -= fine
            p.fame       -= 35
            p.fan_love   -= 45
            p.stress     += 50
            p.happiness  -= 35
            p.gambling_debt += max(0, -p.money)
            p.dt_relationship -= 40
            event = f"🚨 ESCÁNDALO DEPORTIVO: Fuiste descubierto apostando en tu propio partido. Multa de ${fine:,}, suspensión y tu reputación destruida."
            changes = {"money": -fine, "fame": -35, "fan_love": -45, "stress": 50}
        else:
            won = random.random() < 0.55
            if won:
                gain = bet * 3
                p.money     += gain
                p.happiness += 5
                event = f"Nadie se enteró. Ganaste ${gain:,}. Pero cada vez que hacés esto, la probabilidad de que te agarren sube."
                changes = {"money": gain, "happiness": 5}
            else:
                p.money -= bet
                p.stress += 18
                event = f"Perdiste la apuesta. Al menos no te descubrieron esta vez. ¿Cuántas más vas a tentar al destino?"
                changes = {"money": -bet, "stress": 18}

        return {"event": event, "icon": "💸", "label": "Apuesta propia",
                "changes": changes}

    def _do_pelea_hinchada(self) -> dict:
        p = self.player
        choice = random.choice(["responder", "silencio", "redes"])
        if choice == "responder":
            p.fan_love += 18
            p.stress   += 15
            p.fame     += 6
            event = "Tu declaración pública fue poderosa. Los hinchas te escucharon y el apoyo creció."
        elif choice == "silencio":
            p.fan_love += 8
            p.skill    += 2
            event = "Decidiste responder con juego. La próxima actuación habló por vos."
        else:
            p.fan_love -= 5
            p.fame     += 12
            p.stress   += 20
            event = "Tu respuesta en redes generó polémica. Más fama, pero también más enemigos."
        return {"event": event, "icon": "📣", "label": "Hinchas", "changes": {}}

    # ── FIN DE TEMPORADA ───────────────────────────────────────────────────────

    def _end_of_season_bonuses(self):
        p = self.player
        finished_season = p.season - 1
        season_awards = self._season_awards()
        season_trophies = [t for t in p.trophies if t.endswith(f"T{finished_season}")]
        bonus = p.season_goals * 800 + p.season_assists * 400 + (p.season_clean_sheets * 600 if p.position == "Arquero" else 0)
        bonus += len(season_awards) * 2500
        p.awards.extend(season_awards)
        p.season_records.append({
            "season": finished_season,
            "club": p.club_name,
            "league": p.club_league,
            "matches": p.season_matches,
            "goals": p.season_goals,
            "assists": p.season_assists,
            "saves": p.season_saves,
            "clean_sheets": p.season_clean_sheets,
            "avg_rating": p.season_avg_rating(),
            "awards": season_awards,
            "trophies": season_trophies,
        })
        save_season(p, finished_season, season_awards, season_trophies)
        p.money    += bonus
        p.age      += 1
        p.stress    = max(0, p.stress - 15)
        p.skill     = min(100, p.skill + 2)
        p.available_competitions = self._club_competitions_for(p)
        p.national_competition = self._national_competition_for(p)
        p.competition_matches = {}
        p.reset_season_stats()
        awards_txt = f" Premios: {', '.join(season_awards)}." if season_awards else ""
        p.notifications.append(f"Fin de temporada {finished_season}. Bono: ${bonus:,}. Edad: {p.real_age()} anos.{awards_txt}")

    def _season_awards(self) -> list[str]:
        p = self.player
        awards = []
        if p.season_matches >= 12 and p.season_avg_rating() >= 7.5:
            awards.append(f"Jugador del Ano T{p.season - 1}")
        if p.season_goals >= 18:
            awards.append(f"Goleador de Liga T{p.season - 1}")
        if p.season_assists >= 12:
            awards.append(f"Mejor Asistidor T{p.season - 1}")
        if p.position == "Arquero" and p.season_clean_sheets >= 10:
            awards.append(f"Guante de Oro T{p.season - 1}")
        if p.real_age() <= 21 and p.season_matches >= 10 and p.season_avg_rating() >= 6.8:
            awards.append(f"Jugador Revelacion T{p.season - 1}")
        return awards

    # ── GAME OVER ──────────────────────────────────────────────────────────────

    def _check_game_over(self):
        p = self.player
        if p.real_age() >= 40:
            p.game_over = True
            p.game_over_msg = f"Te retiraste a los {p.real_age()} años. {p.goals} goles, {p.matches} partidos, {p.national_caps} caps internacionales. Una vida en el fútbol."
        elif p.health <= 0:
            p.game_over = True
            p.game_over_msg = "Una lesión grave terminó tu carrera prematuramente. El fútbol no siempre es justo."
        elif p.happiness <= 0:
            p.game_over = True
            p.game_over_msg = "Perdiste la pasión por el juego. Sin alegría, el fútbol no tiene sentido."
        elif p.gambling_debt >= 150_000:
            p.game_over = True
            p.game_over_msg = "Las deudas del casino te devoraron por completo. Tuviste que retirarte del fútbol para saldar todo."
        elif p.fan_love <= 0 and p.fame > 15:
            p.game_over = True
            p.game_over_msg = "Ningún club quiso contratarte. Los hinchas y la prensa te dieron la espalda definitivamente."

    # ── Resolver evento con elección ──────────────────────────────────────────

    def apply_event_choice(self, effects: dict) -> dict:
        p = self.player
        changes = {}
        for stat, delta in effects.items():
            if stat == "gambling_debt_clear":
                p.money -= p.gambling_debt
                p.gambling_debt = 0
                changes["gambling_debt"] = 0
            elif stat == "national_called":
                p.national_called = True
                changes["national_called"] = True
            elif stat == "salary":
                p.salary += delta
                changes["salary"] = delta
            elif hasattr(p, stat):
                old = getattr(p, stat)
                setattr(p, stat, old + delta)
                changes[stat] = delta

        p.advance_day()
        p.clamp()
        self._check_game_over()

        return {
            "ok":      True,
            "changes": changes,
            "game_over": p.game_over,
            "game_over_msg": p.game_over_msg,
        }

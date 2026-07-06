"""
Motor de partidos. Simulación diferenciada por posición.
"""
import random
from engine.world_data import POSITIONS


INJURIES = [
    ("Esguince de tobillo",   10, 20),
    ("Distensión muscular",    7, 14),
    ("Contractura",            4,  8),
    ("Rotura de ligamentos",  45, 90),
    ("Fractura metatarso",    30, 50),
    ("Contusión rodilla",      5, 10),
    ("Desgarro isquiotibial", 15, 25),
    ("Tendinitis",             8, 15),
]

RIVAL_CLUBS = [
    "Atletismo FC","Deportivo Norte","FC Estrella","Club Unión","Real Barrio",
    "CF Olimpia","Deportes Sur","FC Atlántico","Club Progreso","FC Victoria",
    "Deportivo Central","Athletic Norte","Real Deportivo","FC Libertad","Club Amanecer",
]


def simulate_match(player, is_national=False):
    """
    Simula un partido completo. Devuelve dict con resultado + narrativa.
    player: instancia de Player
    is_national: si es partido de selección
    """
    pos_data  = POSITIONS.get(player.position, POSITIONS["Delantero Centro"])
    mod       = player.performance_mod()

    # ── Rating base ────────────────────────────────────────────────
    skill_factor = player.skill / 100
    base_rating  = 3.5 + (skill_factor * 5.0 * mod) + pos_data["rating_bonus"]
    noise        = random.uniform(-1.8, 1.8)
    rating       = round(max(1.0, min(10.0, base_rating + noise)), 1)

    # ── Goles y asistencias ────────────────────────────────────────
    goals_prob   = pos_data["goal_weight"] * mod * (player.finishing / 80)
    assists_prob = pos_data["assist_weight"] * mod * (player.vision / 80)
    scored   = sum(1 for _ in range(3) if random.random() < goals_prob * 0.55)
    assisted = sum(1 for _ in range(3) if random.random() < assists_prob * 0.45)

    # ── Para arqueros ──────────────────────────────────────────────
    saves_made  = 0
    clean_sheet = False
    if player.position == "Arquero":
        saves_made  = random.randint(1, 8) if rating >= 5 else random.randint(0, 3)
        clean_sheet = rating >= 7 and random.random() < 0.45

    # ── Resultado del equipo ───────────────────────────────────────
    team_score  = random.randint(0, 4)
    rival_score = random.randint(0, 3)
    if scored > 0:
        team_score = max(team_score, scored)
    win  = team_score > rival_score
    draw = team_score == rival_score

    # ── Tarjetas ───────────────────────────────────────────────────
    yellow = random.random() < 0.10
    red    = random.random() < 0.02

    # ── Lesión ────────────────────────────────────────────────────
    injury_base = 0.04
    if player.health < 60:   injury_base += 0.08
    if player.fitness < 40:  injury_base += 0.06
    injured_match = random.random() < injury_base
    injury_data   = None
    if injured_match:
        inj        = random.choice(INJURIES)
        inj_days   = random.randint(inj[1], inj[2])
        injury_data = {"name": inj[0], "days": inj_days}

    # ── Rival ─────────────────────────────────────────────────────
    rival_name = random.choice(RIVAL_CLUBS) if not is_national else "Selección rival"

    # ── Efectos sobre el jugador ───────────────────────────────────
    energy_cost    = random.randint(28, 45)
    fitness_gain   = random.randint(1, 4)
    fame_gain      = int(rating * 1.8) + (4 if scored > 0 else 0)
    happiness_d    = 18 if win else (-10 if not win and not draw else 3)
    fan_delta      = 12 if rating >= 7.5 else (-8 if rating < 4.5 else 3)
    dt_delta       = 10 if rating >= 6.5 else (-8 if rating < 4.5 else 2)
    goal_bonus     = scored * 700 + assisted * 300
    if is_national:
        fame_gain  = int(fame_gain * 1.5)
        goal_bonus = int(goal_bonus * 0.5)

    # ── Narrativa por posición ─────────────────────────────────────
    event_text = _build_narrative(player.position, rating, scored, assisted,
                                  saves_made, clean_sheet, win, draw,
                                  yellow, red, injured_match,
                                  team_score, rival_score, rival_name, is_national)

    return {
        "rating":       rating,
        "scored":       scored,
        "assisted":     assisted,
        "saves":        saves_made,
        "clean_sheet":  clean_sheet,
        "team_score":   team_score,
        "rival_score":  rival_score,
        "rival_name":   rival_name,
        "win":          win,
        "draw":         draw,
        "yellow":       yellow,
        "red":          red,
        "injured":      injured_match,
        "injury_data":  injury_data,
        "energy_cost":  energy_cost,
        "fitness_gain": fitness_gain,
        "fame_gain":    fame_gain,
        "happiness_d":  happiness_d,
        "fan_delta":    fan_delta,
        "dt_delta":     dt_delta,
        "goal_bonus":   goal_bonus,
        "event_text":   event_text,
        "is_national":  is_national,
    }


def _build_narrative(pos, rating, scored, assisted, saves, clean_sheet,
                     win, draw, yellow, red, injured,
                     team_score, rival_score, rival_name, is_national):
    prefix = "🌍 Partido de selección — " if is_national else ""
    result_str = f"{team_score}–{rival_score} vs {rival_name}"

    if pos == "Arquero":
        if rating >= 8.5:
            base = f"Tapaste {saves} remates{'y mantuviste el arco en cero' if clean_sheet else ''}. Figura del partido."
        elif rating >= 6.5:
            base = f"Buena actuación bajo los palos. {saves} atajadas, rating {rating}."
        elif rating >= 4.5:
            base = f"Noche regular. Pudiste hacer más en alguno de los goles. Rating {rating}."
        else:
            base = f"El partido se te escapó de las manos. Rating {rating}. El DT no está contento."

    elif pos in ("Defensor Central", "Lateral", "Mediocampista Defensivo"):
        if rating >= 8.5:
            base = f"Actuación defensiva impecable. No dejaste pasar nada. Rating {rating}."
        elif rating >= 6.5:
            base = f"Sólido atrás. Ganaste la mayoría de los duelos. Rating {rating}."
        elif rating >= 4.5:
            base = f"Jornada discreta. Algunos errores posicionales. Rating {rating}."
        else:
            base = f"Partido para olvidar. Te superaron varias veces. Rating {rating}."
        if assisted:
            base += f" Además sumaste {assisted} asistencia{'s' if assisted > 1 else ''}."

    elif pos in ("Mediocampista Central", "Mediocampista Ofensivo"):
        if scored and assisted:
            base = f"Dominaste el medio. {scored} gol{'es' if scored > 1 else ''} y {assisted} asistencia{'s' if assisted > 1 else ''}. Rating {rating}."
        elif scored:
            base = f"Apareciste desde el mediocampo para marcar. {scored} gol{'es' if scored > 1 else ''}. Rating {rating}."
        elif assisted:
            base = f"Conductor total. {assisted} asistencia{'s' if assisted > 1 else ''} con visión de juego élite. Rating {rating}."
        elif rating >= 7:
            base = f"Controlaste el mediocampo de punta a punta. Rating {rating}."
        else:
            base = f"Partido intrascendente. Faltó profundidad e impacto. Rating {rating}."

    elif pos == "Extremo":
        if scored and assisted:
            base = f"Desbordaste por las bandas toda la noche. {scored} gol{'es' if scored > 1 else ''} y {assisted} asistencia{'s' if assisted > 1 else ''}. Brillante."
        elif scored:
            base = f"Entraste por la banda y fusilaste al arquero. {scored} gol{'es' if scored > 1 else ''}. Rating {rating}."
        elif rating >= 7:
            base = f"Creaste el caos por las bandas. El lateral rival no pudo contigo. Rating {rating}."
        else:
            base = f"El lateral rival te anuló. Poca aparición en el juego. Rating {rating}."

    else:  # Delantero Centro
        if scored >= 3:
            base = f"¡HAT-TRICK! {scored} goles. Sos el jugador del partido indiscutido. Rating {rating}."
        elif scored == 2:
            base = f"Doblete histórico. {scored} goles. Los hinchas cantan tu nombre. Rating {rating}."
        elif scored == 1:
            base = f"El gol llegó en el momento justo. Delantero de área. Rating {rating}."
        elif rating >= 7:
            base = f"No convertiste pero generaste peligro constantemente. Rating {rating}."
        elif rating >= 5:
            base = f"Partido discreto como referencia ofensiva. Rating {rating}."
        else:
            base = f"Desapareciste del partido. El DT te sacó antes de tiempo. Rating {rating}."

    extras = []
    if yellow: extras.append("Tarjeta amarilla.")
    if red:    extras.append("⛔ Expulsado. El equipo terminó con 10.")
    if injured: extras.append("⚠️ Saliste lesionado.")
    result_line = f"Resultado: {result_str}. {'Victoria' if win else 'Empate' if draw else 'Derrota'}."

    return prefix + base + (" " + " ".join(extras) if extras else "") + " " + result_line

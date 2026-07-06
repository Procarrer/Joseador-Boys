"""
Sistema de eventos aleatorios: DT, hinchada, pareja, compañeros, etc.
Se disparan en momentos específicos del juego.
"""
import random


def get_random_event(player) -> dict | None:
    """
    Con cierta probabilidad, devuelve un evento narrativo especial.
    Retorna dict con {title, text, effects, choices} o None.
    """
    p = player
    candidates = []

    # ── Eventos DT ────────────────────────────────────────────────
    if p.dt_relationship < 30 and p.matches > 3:
        candidates.append(_ev_dt_tension(p))
    elif p.dt_relationship > 75 and p.fame > 20:
        candidates.append(_ev_dt_confianza(p))
    if p.bench_days >= 3:
        candidates.append(_ev_dt_suplente(p))

    # ── Eventos pareja ────────────────────────────────────────────
    if p.partner and p.partner_happiness < 30:
        candidates.append(_ev_pareja_crisis(p))
    if p.partner and p.relationship > 80 and random.random() < 0.3:
        candidates.append(_ev_pareja_apoyo(p))

    # ── Eventos hinchada ──────────────────────────────────────────
    if p.fan_love < 25 and p.matches > 5:
        candidates.append(_ev_hinchas_silban(p))
    if p.fan_love > 80:
        candidates.append(_ev_hinchas_idolo(p))

    # ── Eventos compañeros ────────────────────────────────────────
    if p.matches > 5 and random.random() < 0.15:
        candidates.append(_ev_companero(p))

    # ── Eventos de carrera ────────────────────────────────────────
    if p.fame > 40 and random.random() < 0.2:
        candidates.append(_ev_oferta_club(p))
    if p.national_caps == 0 and p.fame > 30 and p.skill > 55:
        candidates.append(_ev_primera_convocatoria(p))

    # ── Eventos casino ────────────────────────────────────────────
    if p.casino_visits > 4 and p.gambling_debt > 0:
        candidates.append(_ev_casino_deuda(p))

    # ── Eventos lesión ────────────────────────────────────────────
    if not p.injured and p.health < 50:
        candidates.append(_ev_molestia_fisica(p))

    if not candidates:
        return None

    # Filtra Nones y elige uno al azar
    valid = [e for e in candidates if e is not None]
    if not valid:
        return None
    return random.choice(valid)


# ── EVENTOS DT ────────────────────────────────────────────────────────────────

def _ev_dt_tension(p):
    return {
        "type":   "dt",
        "icon":   "⚡",
        "title":  "Tensión con el DT",
        "text":   f"El DT te llamó a su despacho. 'Tu actitud en el entrenamiento no está siendo la correcta', te dijo directamente. La relación está en su peor momento.",
        "choices": [
            {"label": "Disculparse y comprometerse", "effects": {"dt_relationship": +18, "stress": +10, "happiness": -5}},
            {"label": "Defender tu postura",         "effects": {"dt_relationship": -10, "happiness": +5, "stress": +15}},
            {"label": "Ignorarlo y seguir",           "effects": {"dt_relationship": -20, "stress": -5, "fan_love": -5}},
        ],
    }

def _ev_dt_confianza(p):
    return {
        "type":   "dt",
        "icon":   "🤜",
        "title":  "El DT confía en vos",
        "text":   f"El DT te llamó para decirte que sos uno de sus referentes en el vestuario. 'Necesito que seas el capitán frente al equipo.' Una responsabilidad que cambia todo.",
        "choices": [
            {"label": "Aceptar el liderazgo",     "effects": {"dt_relationship": +15, "fame": +10, "stress": +10, "salary": 300}},
            {"label": "Preferir el bajo perfil",  "effects": {"dt_relationship": +5,  "stress": -5, "happiness": +5}},
        ],
    }

def _ev_dt_suplente(p):
    return {
        "type":   "dt",
        "icon":   "🪑",
        "title":  "Conversación por el banco",
        "text":   f"Llevás {p.bench_days} días seguidos en el banco. Pediste hablar con el DT. 'Necesito más minutos', le dijiste. Él escucha, pero la decisión es suya.",
        "choices": [
            {"label": "Exigir titularidad",      "effects": {"dt_relationship": -8,  "stress": +12, "happiness": -5}},
            {"label": "Pedir paciencia y trabajo","effects": {"dt_relationship": +12, "stress": +5,  "happiness": +3}},
            {"label": "Amenazar con irse",       "effects": {"dt_relationship": -20, "fame": +5,   "stress": +20}},
        ],
    }


# ── EVENTOS PAREJA ────────────────────────────────────────────────────────────

def _ev_pareja_crisis(p):
    return {
        "type":   "pareja",
        "icon":   "💔",
        "title":  f"Crisis con {p.partner}",
        "text":   f"{p.partner} está agotada de quedar siempre segunda después del fútbol. 'Necesito saber si soy importante para vos', te dice. El silencio dura demasiado.",
        "choices": [
            {"label": "Comprometerte de verdad",        "effects": {"relationship": +25, "partner_happiness": +30, "stress": +15, "fitness": -3}},
            {"label": "Explicar que el fútbol es todo", "effects": {"relationship": -15, "partner_happiness": -20, "happiness": -10}},
            {"label": "Pedirle tiempo",                 "effects": {"relationship": +5,  "partner_happiness": 0,  "stress": +8}},
        ],
    }

def _ev_pareja_apoyo(p):
    return {
        "type":   "pareja",
        "icon":   "❤️",
        "title":  f"{p.partner} te sorprende",
        "text":   f"Después de un partido complicado, {p.partner} te esperó con la cena hecha y te dijo algo que necesitabas escuchar. Esa persona vale oro.",
        "choices": [
            {"label": "Disfrutar el momento juntos", "effects": {"happiness": +20, "stress": -18, "relationship": +10, "energy": +10}},
        ],
    }


# ── EVENTOS HINCHADA ──────────────────────────────────────────────────────────

def _ev_hinchas_silban(p):
    return {
        "type":   "hinchas",
        "icon":   "📣",
        "title":  "Los hinchas te silban",
        "text":   "Tu nombre se escuchó con silbidos en el último partido. Un grupo de hinchas colgó una bandera criticándote. La presión es real.",
        "choices": [
            {"label": "Responder públicamente",   "effects": {"fan_love": +15, "stress": +18, "fame": +8}},
            {"label": "Silencio y trabajar duro", "effects": {"fan_love": +5,  "stress": +5,  "skill": +2}},
            {"label": "Ignorarlos totalmente",    "effects": {"fan_love": -10, "happiness": -5}},
        ],
    }

def _ev_hinchas_idolo(p):
    return {
        "type":   "hinchas",
        "icon":   "🏆",
        "title":  "Ídolo de la hinchada",
        "text":   "Los hinchas corearon tu nombre durante 15 minutos seguidos antes del partido. Hay una remera con tu apellido en cada tribuna.",
        "choices": [
            {"label": "Salir a saludar a la hinchada", "effects": {"fan_love": +15, "happiness": +20, "fame": +10, "stress": -5}},
        ],
    }


# ── EVENTOS COMPAÑEROS ────────────────────────────────────────────────────────

def _ev_companero(p):
    eventos = [
        {
            "type":   "vestuario",
            "icon":   "👕",
            "title":  "Conflicto en el vestuario",
            "text":   "Un compañero te acusó frente al grupo de no esforzarte lo suficiente. El vestuario está dividido. ¿Cómo reaccionás?",
            "choices": [
                {"label": "Hablar en privado con él",     "effects": {"stress": +8,  "happiness": +5,  "dt_relationship": +3}},
                {"label": "Enfrentarlo en el vestuario",  "effects": {"stress": +20, "happiness": -10, "fan_love": -5}},
                {"label": "Hablar con el DT",             "effects": {"stress": +12, "dt_relationship": +8, "happiness": -3}},
            ],
        },
        {
            "type":   "vestuario",
            "icon":   "🤝",
            "title":  "El capitán te busca",
            "text":   "El capitán del equipo te ofreció ser su sucesor el próximo año. 'El grupo te respeta', te dijo. Una responsabilidad enorme.",
            "choices": [
                {"label": "Aceptar con orgullo",     "effects": {"fame": +12, "stress": +10, "salary": 400, "dt_relationship": +8}},
                {"label": "Declinar por ahora",      "effects": {"stress": -5, "happiness": +5}},
            ],
        },
    ]
    return random.choice(eventos)


# ── EVENTOS CARRERA ───────────────────────────────────────────────────────────

def _ev_oferta_club(p):
    return {
        "type":   "carrera",
        "icon":   "✈️",
        "title":  "Oferta de otro club",
        "text":   f"Tu representante recibió una oferta formal de un club de mayor nivel. El dinero es mejor y el proyecto es ambicioso. Tu club actual no quiere dejarte ir.",
        "choices": [
            {"label": "Aceptar el traspaso",     "effects": {"salary": 2000, "fame": +20, "money": 8000, "stress": +20, "dt_relationship": -15}},
            {"label": "Quedarse y renovar",      "effects": {"salary": 1000, "happiness": +8,  "dt_relationship": +12, "stress": +5}},
            {"label": "Pedir tiempo para pensar","effects": {"stress": +10, "fame": +5}},
        ],
    }

def _ev_primera_convocatoria(p):
    from engine.world_data import NATIONALITIES
    nt = NATIONALITIES.get(p.nationality, {})
    team_name = nt.get("national_team", "la Selección")
    return {
        "type":   "seleccion",
        "icon":   "🌍",
        "title":  "Primera convocatoria a la selección",
        "text":   f"¡HISTÓRICO! El técnico de {team_name} te convocó por primera vez. El sueño de todo futbolista hecho realidad. El país entero habla de vos.",
        "choices": [
            {"label": "¡Es un honor representar a mi país!", "effects": {"happiness": +30, "fame": +25, "fan_love": +20, "stress": +15, "national_called": True}},
        ],
    }


# ── EVENTOS CASINO ────────────────────────────────────────────────────────────

def _ev_casino_deuda(p):
    return {
        "type":   "casino",
        "icon":   "⚠️",
        "title":  "El casino te está buscando",
        "text":   f"Tenés una deuda de ${p.gambling_debt:,} con el casino. Un representante se presentó en el club para hablar con la directiva. Esto puede escalar.",
        "choices": [
            {"label": "Pagar la deuda ahora",         "effects": {"money": -p.gambling_debt, "stress": -20, "gambling_debt_clear": True}},
            {"label": "Negociar un plan de pagos",    "effects": {"stress": +10, "money": -(p.gambling_debt // 3)}},
            {"label": "Ignorar y esperar que pase",   "effects": {"stress": +25, "fan_love": -15, "dt_relationship": -10}},
        ],
    }


# ── EVENTOS FÍSICOS ───────────────────────────────────────────────────────────

def _ev_molestia_fisica(p):
    return {
        "type":   "lesion",
        "icon":   "🩺",
        "title":  "Molestia física",
        "text":   "Sentís una molestia en el isquiotibial desde hace días. El médico recomienda parar, pero hay un partido importante. ¿Qué hacés?",
        "choices": [
            {"label": "Hacer caso al médico y parar", "effects": {"health": +15, "fitness": -5, "stress": +5, "dt_relationship": -5}},
            {"label": "Forzar y jugar igual",          "effects": {"health": -20, "energy": -15, "stress": +10}},
        ],
    }

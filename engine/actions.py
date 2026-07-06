"""
Catálogo completo de acciones. Cada acción puede tener:
  - requires: condiciones del jugador
  - effects: cambios fijos
  - _dynamic: True si la lógica es calculada en el motor
  - position_blocked: lista de posiciones que NO pueden hacer esta acción
"""

ACTIONS = {

    # ══════════════════════════════════════════════════════════════
    # ENTRENAMIENTO
    # ══════════════════════════════════════════════════════════════
    "entrenar_tecnica": {
        "id": "entrenar_tecnica", "category": "entrenamiento",
        "label": "Entrenar técnica", "icon": "⚽",
        "desc": "Control, pase, remate. Los fundamentos no mienten.",
        "requires": {"energy": (30, 100), "health": (40, 100), "not_blocked": True},
        "effects": {"skill": +3, "finishing": +2, "energy": -25, "stress": +5, "fitness": +2},
        "events_by_pos": {
            "Delantero Centro":      ["Estuviste rematando dos horas. El arco se ve más grande.", "Tu definición está mejorando partido a partido."],
            "Extremo":               ["Los cambios de ritmo son tu arma. Hoy los perfeccionaste.", "Driblaste conos como si fueran defensores reales."],
            "Mediocampista Ofensivo":["Tu pase filtrado hoy fue quirúrgico. El DT lo vio.", "Trabajaste la visión de juego con ejercicios específicos."],
            "Mediocampista Central": ["Distribución y recuperación. Dos horas de trabajo táctico.", "El juego entre líneas empieza a fluirte natural."],
            "Mediocampista Defensivo":["Anticipación e intercepción. Hoy nadie te pasó.", "El DT destacó tu lectura del juego en la práctica."],
            "Lateral":               ["Centros y desborde. El carril lateral es tuyo.", "Trabajaste la proyección ofensiva con el técnico."],
            "Defensor Central":      ["Marcación, anticipación, juego aéreo. Clásico día de defensa.", "Tu posicionamiento mejoró notablemente esta semana."],
            "Arquero":               ["Salidas, posición y reflejos. El arco es tu territorio.", "Dos horas de penales. Tu porcentaje de atajadas subió."],
        },
    },
    "entrenar_fisico": {
        "id": "entrenar_fisico", "category": "entrenamiento",
        "label": "Preparación física", "icon": "🏋️",
        "desc": "Velocidad, resistencia y fuerza. El físico es la base.",
        "requires": {"energy": (35, 100), "health": (50, 100), "not_blocked": True},
        "effects": {"fitness": +6, "stamina": +3, "speed": +2, "energy": -30, "stress": +8, "health": +2},
        "events_by_pos": {
            "Delantero Centro":      ["Explosividad en el área. Tus sprints de 5 metros son letales.", "El preparador físico dice que tus números son de élite."],
            "Extremo":               ["Velocidad punta y aceleración. Sos el más rápido del plantel.", "Cuatro kilómetros de sprints cortos. Agotador, pero efectivo."],
            "Mediocampista Ofensivo":["Resistencia para cubrir todo el campo durante 90 minutos.", "Tu motor no para. El preparador está satisfecho."],
            "Mediocampista Central": ["Box to box training. Nadie corre más que vos en el equipo.", "Tu resistencia aeróbica es una de las mejores del plantel."],
            "Mediocampista Defensivo":["Fuerza y anticipación física. Ganás cada duelo.", "Musculación específica para los duelos uno a uno."],
            "Lateral":               ["Ida y vuelta por el carril. Resistencia a tope.", "Tu capacidad aeróbica mejoró un escalón esta semana."],
            "Defensor Central":      ["Fuerza para los choques aéreos. Ningún delantero te va a pasar.", "Potencia y velocidad de reacción. Sólido como una roca."],
            "Arquero":               ["Agilidad lateral y saltos. Tu explosividad mejoró.", "Ejercicios específicos de reacción para el palo a palo."],
        },
    },
    "entrenar_tactica": {
        "id": "entrenar_tactica", "category": "entrenamiento",
        "label": "Entrenamiento táctico", "icon": "📋",
        "desc": "Video análisis y ensayo del sistema del equipo.",
        "requires": {"energy": (20, 100), "not_blocked": True},
        "effects": {"skill": +2, "vision": +3, "dt_relationship": +5, "energy": -15, "stress": +3},
        "events_by_pos": {
            "Delantero Centro":      ["Estudiaste los movimientos sin balón para desmarcar al equipo.", "El DT te explicó la presión alta que necesita de sus delanteros."],
            "Extremo":               ["Posicionamiento y timing de los desmarques en profundidad.", "Analizaste los espacios que deja el lateral rival."],
            "Mediocampista Ofensivo":["Tres horas de video sobre el esquema del rival. Sos el cerebro.", "El DT confía en tu capacidad de leer el partido."],
            "Mediocampista Central": ["El DT valoró tu comprensión táctica del juego colectivo.", "Líneas de pase, coberturas, transiciones. Lo absorbiste todo."],
            "Mediocampista Defensivo":["Presión, recuperación y salida limpia. Tu rol en el esquema es clave.", "El DT te dio instrucciones específicas para el próximo rival."],
            "Lateral":               ["Cómo atacar y cómo volver. Tu rol en el sistema es doble.", "El técnico destacó tu lectura defensiva en el vídeo."],
            "Defensor Central":      ["Salida con balón desde el fondo. El DT quiere un defensa moderno.", "Línea defensiva, coberturas y anticipación. Tres horas de pizarrón."],
            "Arquero":               ["El juego con los pies y la construcción desde atrás. El DT te lo exige.", "Análisis de los remates del rival. Sabés dónde van a tirar."],
        },
    },
    "descansar": {
        "id": "descansar", "category": "entrenamiento",
        "label": "Descansar", "icon": "😴",
        "desc": "El cuerpo necesita recuperarse para rendir al máximo.",
        "requires": {},
        "effects": {"energy": +40, "stress": -25, "fitness": -1, "happiness": +10, "health": +8},
        "events": [
            "Diez horas de sueño y el cuerpo lo agradeció.",
            "Un día sin balón pero con la cabeza más despejada.",
            "Masajes, hielo y siesta. Mañana sos nuevo.",
            "El descanso activo también es entrenamiento.",
        ],
    },
    "ir_medico": {
        "id": "ir_medico", "category": "entrenamiento",
        "label": "Consultar al médico", "icon": "🏥",
        "desc": "Chequeo médico para prevenir lesiones y optimizar el rendimiento.",
        "requires": {"money": (200, None)},
        "effects": {"health": +25, "money": -400, "stress": -10, "energy": +10},
        "events": [
            "Chequeo completo: todo en orden. Podés exigirte al máximo.",
            "Detectaron una inflamación a tiempo. Evitaste semanas afuera.",
            "El médico te ajustó el plan nutricional. Resultados inmediatos.",
            "Fisioterapia y electroestimulación. Tu cuerpo está como nuevo.",
        ],
    },
    "nutricion": {
        "id": "nutricion", "category": "entrenamiento",
        "label": "Plan nutricional", "icon": "🥗",
        "desc": "La dieta correcta potencia cada entrenamiento.",
        "requires": {"money": (100, None)},
        "effects": {"health": +10, "fitness": +4, "energy": +20, "money": -200, "happiness": +3},
        "events": [
            "El nutricionista diseñó un plan que ya notás en el cuerpo.",
            "Proteínas, carbohidratos complejos y descanso. La fórmula funciona.",
            "Tu recuperación entre sesiones mejoró notablemente.",
            "Eliminaste el ultraprocesado. El rendimiento subió un escalón.",
        ],
    },

    # ══════════════════════════════════════════════════════════════
    # PARTIDO (obligatorio — gestionado por el motor)
    # ══════════════════════════════════════════════════════════════
    "jugar_partido": {
        "id": "jugar_partido", "category": "partido",
        "label": "Jugar partido", "icon": "🏟️",
        "desc": "Es día de jornada. Dalo todo en el campo.",
        "requires": {"fitness": (20, 100), "health": (10, 100), "not_injured": True},
        "effects": {},
        "_dynamic": True,
    },
    "hablar_dt": {
        "id": "hablar_dt", "category": "partido",
        "label": "Hablar con el DT", "icon": "🗣️",
        "desc": "Pedí minutos, mejorá tu relación o negociá tu posición.",
        "requires": {"not_blocked": True},
        "effects": {"dt_relationship": +10, "stress": +8, "happiness": +5},
        "_dynamic": True,
    },
    "estudiar_rival": {
        "id": "estudiar_rival", "category": "partido",
        "label": "Estudiar al rival", "icon": "🔍",
        "desc": "Video análisis del próximo oponente.",
        "requires": {"energy": (15, 100), "not_blocked": True},
        "effects": {"skill": +2, "vision": +2, "energy": -12, "stress": +4},
        "events": [
            "Encontraste un patrón defensivo que podés explotar.",
            "El análisis táctico te dio ventaja antes de pisar el campo.",
            "Sabés exactamente qué hacer en los primeros 15 minutos.",
            "Le mostraste el análisis al DT. Ganaste puntos con él.",
        ],
    },

    # ══════════════════════════════════════════════════════════════
    # VIDA COTIDIANA
    # ══════════════════════════════════════════════════════════════
    "salir_fiesta": {
        "id": "salir_fiesta", "category": "vida",
        "label": "Salir de fiesta", "icon": "🎉",
        "desc": "Una noche de desconexión... con consecuencias al día siguiente.",
        "requires": {"money": (150, None), "not_blocked": True},
        "effects": {"happiness": +22, "energy": -35, "fitness": -8, "stress": -18, "money": -350, "fan_love": -5, "dt_relationship": -8},
        "events": [
            "Fotos en redes, titulares al día siguiente. El DT no está contento.",
            "Una noche increíble. Mañana vas a pagar el precio en el campo.",
            "Llegaste a las 4 AM. Tu preparador lo va a notar.",
            "La prensa te fotografió saliendo del boliche. Otra vez.",
        ],
    },
    "comprar_auto": {
        "id": "comprar_auto", "category": "vida",
        "label": "Comprar auto de lujo", "icon": "🚗",
        "desc": "Un capricho que mejora tu imagen pública.",
        "requires": {"money": (20000, None), "fame": (25, 100)},
        "effects": {"money": -20000, "happiness": +18, "fame": +10, "stress": -8},
        "events": [
            "El nuevo auto ya apareció en todas las redes sociales.",
            "Llegaste a entrenamiento con el Ferrari. Los compañeros enloquecieron.",
            "La prensa deportiva habla de tu 'llegada al estrellato'.",
        ],
    },
    "comprar_casa": {
        "id": "comprar_casa", "category": "vida",
        "label": "Comprar casa / depto", "icon": "🏡",
        "desc": "Inversión en tu estabilidad personal.",
        "requires": {"money": (50000, None)},
        "effects": {"money": -50000, "happiness": +25, "stress": -20, "energy": +10},
        "events": [
            "Tu nuevo hogar tiene gimnasio privado y piscina. Game changer.",
            "Propietario a los 20 años. El futuro está asegurado.",
            "Tu nueva dirección ya está en las revistas de lifestyle.",
        ],
    },
    "invertir_dinero": {
        "id": "invertir_dinero", "category": "vida",
        "label": "Invertir ahorros", "icon": "📈",
        "desc": "Hacé trabajar tu dinero fuera del fútbol.",
        "requires": {"money": (5000, None)},
        "effects": {"money": 3500, "stress": +6, "happiness": +5},
        "events": [
            "Tu asesor financiero hizo un gran movimiento. +$3.500.",
            "La inversión en el fondo rindió más de lo esperado.",
            "Diversificaste bien. El retiro cada vez más asegurado.",
        ],
    },
    "donar_beneficencia": {
        "id": "donar_beneficencia", "category": "vida",
        "label": "Donación benéfica", "icon": "🤲",
        "desc": "Una acción que mejora tu imagen y te hace sentir bien.",
        "requires": {"money": (1000, None)},
        "effects": {"money": -1000, "fame": +8, "fan_love": +12, "happiness": +10, "stress": -5},
        "events": [
            "Tu donación a la escuela del barrio llegó a todos los medios.",
            "Los hinchas te adoran más que nunca. El gesto habló por vos.",
            "La Fundación te nombró embajador. Tu imagen subió un escalón.",
        ],
    },
    "villa_vacacional": {
        "id": "villa_vacacional", "category": "vida",
        "label": "Escapada de fin de semana", "icon": "🌴",
        "desc": "Un respiro lejos del ruido del fútbol.",
        "requires": {"money": (800, None), "stress": (30, 100)},
        "effects": {"money": -900, "stress": -30, "happiness": +20, "energy": +20, "fitness": -3},
        "events": [
            "Dos días desconectado del fútbol. Necesitabas esto.",
            "La playa, el sol y el silencio. Volvés recargado al 100%.",
            "Descanso total. El cuerpo y la mente te lo agradecen.",
        ],
    },

    # ══════════════════════════════════════════════════════════════
    # CASINO
    # ══════════════════════════════════════════════════════════════
    "casino_ruleta": {
        "id": "casino_ruleta", "category": "casino",
        "label": "Ruleta", "icon": "🎰",
        "desc": "Pura suerte. Podés ganar el doble o perderlo todo.",
        "requires": {"money": (500, None), "casino_banned": False},
        "effects": {}, "_dynamic": True,
    },
    "casino_poker": {
        "id": "casino_poker", "category": "casino",
        "label": "Mesa de póker", "icon": "🃏",
        "desc": "Algo de habilidad, mucho de suerte.",
        "requires": {"money": (1000, None), "casino_banned": False},
        "effects": {}, "_dynamic": True,
    },
    "casino_blackjack": {
        "id": "casino_blackjack", "category": "casino",
        "label": "Blackjack", "icon": "🂡",
        "desc": "21. Simple en teoría, adictivo en la práctica.",
        "requires": {"money": (300, None), "casino_banned": False},
        "effects": {}, "_dynamic": True,
    },
    "apostar_partido": {
        "id": "apostar_partido", "category": "casino",
        "label": "Apostar en tu propio partido", "icon": "💸",
        "desc": "⚠️ Ilegal. Si te descubren, tu carrera termina.",
        "requires": {"money": (1000, None), "casino_banned": False},
        "effects": {}, "_dynamic": True,
    },

    # ══════════════════════════════════════════════════════════════
    # RELACIONES — PAREJA
    # ══════════════════════════════════════════════════════════════
    "conocer_pareja": {
        "id": "conocer_pareja", "category": "relaciones",
        "label": "Conocer a alguien especial", "icon": "💘",
        "desc": "El amor puede cambiar todo.",
        "requires": {"happiness": (35, 100), "partner": False, "not_blocked": True},
        "effects": {"happiness": +20, "stress": -12, "energy": -5},
        "_sets_partner": True,
        "events": [
            "La conociste después de un partido. Intercambiaron números.",
            "Una conexión inesperada en una cena de sponsors.",
            "Dice que no le importa que seas famoso. Eso es diferente.",
            "Primera cita en un restaurante discreto. Sin paparazzi.",
        ],
    },
    "salir_pareja": {
        "id": "salir_pareja", "category": "relaciones",
        "label": "Cita romántica", "icon": "❤️",
        "desc": "Invertí tiempo en tu relación.",
        "requires": {"partner": True, "money": (200, None), "not_blocked": True},
        "effects": {"relationship": +15, "partner_happiness": +20, "happiness": +12, "stress": -10, "money": -350, "energy": -8},
        "events": [
            "Una cena increíble. Los dos se olvidaron del fútbol.",
            "La sorprendiste con un detalle. La relación está en su mejor momento.",
            "Viaje de fin de semana. Las baterías recargadas.",
            "Noche perfecta. Se siente la conexión.",
        ],
    },
    "hablar_pareja": {
        "id": "hablar_pareja", "category": "relaciones",
        "label": "Hablar / resolver conflicto", "icon": "💬",
        "desc": "La comunicación es clave para sostener una relación.",
        "requires": {"partner": True, "relationship": (0, 65)},
        "effects": {"relationship": +20, "partner_happiness": +15, "stress": +12, "happiness": -5},
        "events": [
            "Conversación difícil pero necesaria. Algo sanó.",
            "No llegaron a un acuerdo total, pero se entendieron.",
            "Las cosas se aclararon. La presión bajó.",
            "Encontraron un equilibrio entre el fútbol y la vida juntos.",
        ],
    },
    "proponer_matrimonio": {
        "id": "proponer_matrimonio", "category": "relaciones",
        "label": "Proponer matrimonio", "icon": "💍",
        "desc": "El paso más grande fuera de la cancha.",
        "requires": {"partner": True, "relationship": (75, 100), "money": (5000, None)},
        "effects": {"happiness": +35, "stress": +15, "money": -5000, "fame": +10, "fan_love": +8},
        "events": [
            "¡Dijo que sí! Las redes sociales explotaron de mensajes.",
            "La propuesta fue en el estadio. Los hinchas aplaudieron.",
            "El vestuario entero celebró con vos. Noche para recordar.",
        ],
    },
    "ruptura": {
        "id": "ruptura", "category": "relaciones",
        "label": "Terminar la relación", "icon": "💔",
        "desc": "A veces el fútbol y el amor no pueden coexistir.",
        "requires": {"partner": True},
        "effects": {"happiness": -28, "stress": +22, "energy": -15, "fan_love": +5},
        "_ends_partner": True,
        "events": [
            "La separación fue inevitable. El fútbol siempre fue el tercero.",
            "Priorizaste tu carrera. No fue fácil para ninguno.",
            "La prensa ya sabe. La tapa de mañana va a doler.",
            "Fin de una etapa. El corazón tarda pero la mente ya decidió.",
        ],
    },
    "llamar_familia": {
        "id": "llamar_familia", "category": "relaciones",
        "label": "Llamar a la familia", "icon": "👨‍👩‍👦",
        "desc": "El apoyo familiar es irremplazable.",
        "requires": {},
        "effects": {"happiness": +18, "stress": -15, "energy": +8},
        "events": [
            "Tu vieja te recordó por qué empezaste a jugar al fútbol.",
            "Una hora con la familia te devolvió a la tierra.",
            "Tu hermano te vio en la tele y no para de contarle a todos.",
            "La familia es el ancla. Siempre vas a necesitarla.",
        ],
    },
    "pelea_hinchada": {
        "id": "pelea_hinchada", "category": "relaciones",
        "label": "Responder a la crítica de los hinchas", "icon": "📣",
        "desc": "Los hinchas te están silbando. ¿Ignorás o respondés?",
        "requires": {"fan_love": (0, 45)},
        "effects": {}, "_dynamic": True,
    },

    # ══════════════════════════════════════════════════════════════
    # CARRERA
    # ══════════════════════════════════════════════════════════════
    "contratar_representante": {
        "id": "contratar_representante", "category": "carrera",
        "label": "Contratar representante", "icon": "🤝",
        "desc": "Un buen agente puede catapultar tu carrera.",
        "requires": {"fame": (10, 100), "money": (2000, None)},
        "effects": {"money": -2000, "salary": 500, "fame": +12, "stress": -8},
        "events": [
            "Tu nuevo representante ya tiene tres clubes interesados.",
            "Firmaste con el agente top del mercado.",
            "En dos semanas te consiguió un sponsor de indumentaria.",
            "Negoció un aumento de sueldo del 35% en la primera reunión.",
        ],
    },
    "renovar_contrato": {
        "id": "renovar_contrato", "category": "carrera",
        "label": "Renovar contrato", "icon": "📝",
        "desc": "Negociá mejores condiciones con el club.",
        "requires": {"fame": (15, 100), "matches": (8, 9999)},
        "effects": {"salary": 1200, "happiness": +12, "stress": +15, "fame": +5, "dt_relationship": +8},
        "events": [
            "Firmaste por tres años más. El club cree en vos.",
            "La negociación fue dura pero saliste ganando.",
            "Nuevo contrato, nuevo sueldo. El esfuerzo tuvo recompensa.",
        ],
    },
    "pedir_traspaso": {
        "id": "pedir_traspaso", "category": "carrera",
        "label": "Pedir traspaso", "icon": "✈️",
        "desc": "Es hora de dar el salto a otro club.",
        "requires": {"fame": (30, 100), "skill": (50, 100)},
        "effects": {}, "_dynamic": True,
    },
    "redes_sociales": {
        "id": "redes_sociales", "category": "carrera",
        "label": "Gestionar redes sociales", "icon": "📱",
        "desc": "Construí tu marca personal online.",
        "requires": {"not_blocked": True},
        "effects": {"fame": +8, "fan_love": +10, "stress": +4, "energy": -6, "money": 400},
        "events": [
            "Tu post del entrenamiento rompió récord de likes.",
            "Un video se viralizó. Los seguidores se disparan.",
            "Nuevo sponsor gracias a tu crecimiento en redes.",
            "100k seguidores nuevos en una semana.",
        ],
    },
    "entrevista_prensa": {
        "id": "entrevista_prensa", "category": "carrera",
        "label": "Entrevista a la prensa", "icon": "🎤",
        "desc": "Mostrá tu faceta humana fuera de la cancha.",
        "requires": {"fame": (8, 100), "not_blocked": True},
        "effects": {"fame": +14, "fan_love": +10, "stress": +10, "happiness": +5, "money": 700},
        "events": [
            "La entrevista fue un éxito. La gente te quiere más.",
            "Una frase tuya se hizo viral. Para bien.",
            "Mostraste tu lado humano. Los hinchas se identificaron.",
        ],
    },
    "sponsor_publicidad": {
        "id": "sponsor_publicidad", "category": "carrera",
        "label": "Firmar contrato de publicidad", "icon": "💼",
        "desc": "Una marca quiere tu imagen. Buena plata extra.",
        "requires": {"fame": (20, 100), "money": (0, None)},
        "effects": {"money": 5000, "fame": +6, "stress": +8, "energy": -10},
        "events": [
            "Firmaste con una marca deportiva internacional.",
            "El contrato de publicidad incluye ropa, zapatillas y bono de imagen.",
            "Tu cara va a estar en vallas por todo el país.",
        ],
    },
    "academia_jovenes": {
        "id": "academia_jovenes", "category": "carrera",
        "label": "Dar clínica a jóvenes", "icon": "🧒",
        "desc": "Enseñale a la próxima generación. Te devuelve más de lo que das.",
        "requires": {"skill": (50, 100), "matches": (20, 9999)},
        "effects": {"fame": +10, "fan_love": +15, "happiness": +12, "money": 500, "stress": -5},
        "events": [
            "Treinta pibes con los ojos brillando. Eso vale todo.",
            "La clínica fue un éxito. Las redes de la academia explotaron.",
            "Un chico te dijo que sos su ídolo. Te fuiste llorando.",
        ],
    },

    # ══════════════════════════════════════════════════════════════
    # SELECCIÓN NACIONAL
    # ══════════════════════════════════════════════════════════════
    "entrenar_seleccion": {
        "id": "entrenar_seleccion", "category": "seleccion",
        "label": "Concentración con la selección", "icon": "🌍",
        "desc": "Representar a tu país es el honor más grande.",
        "requires": {"national_called": True, "not_blocked": True},
        "effects": {"skill": +4, "fame": +15, "stress": +10, "energy": -20, "happiness": +18},
        "events": [
            "La concentración de la selección es otro nivel de profesionalismo.",
            "Compartiste vestuario con los mejores jugadores del país.",
            "El técnico nacional quedó muy conforme con tu actitud.",
        ],
    },
    "partido_seleccion": {
        "id": "partido_seleccion", "category": "seleccion",
        "label": "Partido con la selección", "icon": "🏆",
        "desc": "Defender los colores de tu país ante el mundo.",
        "requires": {"national_called": True, "not_injured": True},
        "effects": {}, "_dynamic": True,
    },
    "jugar_champions": {
        "id": "jugar_champions", "category": "torneos",
        "label": "Champions League", "icon": "🏆",
        "desc": "Noche internacional contra la elite europea.",
        "requires": {"not_injured": True, "fitness": (25, 100)},
        "effects": {}, "_dynamic": True,
    },
    "jugar_libertadores": {
        "id": "jugar_libertadores", "category": "torneos",
        "label": "Copa Libertadores", "icon": "🏆",
        "desc": "Partido caliente de copa sudamericana.",
        "requires": {"not_injured": True, "fitness": (25, 100)},
        "effects": {}, "_dynamic": True,
    },
    "jugar_mundial": {
        "id": "jugar_mundial", "category": "torneos",
        "label": "Mundial", "icon": "🌍",
        "desc": "El escenario mas grande del futbol.",
        "requires": {"national_called": True, "not_injured": True},
        "effects": {}, "_dynamic": True,
    },
    "jugar_eurocopa": {
        "id": "jugar_eurocopa", "category": "torneos",
        "label": "Eurocopa", "icon": "🌍",
        "desc": "Torneo continental con tu seleccion europea.",
        "requires": {"national_called": True, "not_injured": True},
        "effects": {}, "_dynamic": True,
    },
    "jugar_copa_america": {
        "id": "jugar_copa_america", "category": "torneos",
        "label": "Copa America", "icon": "🌎",
        "desc": "Representa a tu seleccion en Sudamerica.",
        "requires": {"national_called": True, "not_injured": True},
        "effects": {}, "_dynamic": True,
    },
    "retirarse": {
        "id": "retirarse", "category": "carrera",
        "label": "Retirarse", "icon": "👟",
        "desc": "Cerrar tu carrera y guardar tu legado definitivo.",
        "requires": {"matches": (1, 99999)},
        "effects": {}, "_dynamic": True,
    },
}

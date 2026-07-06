from flask import Flask, jsonify, request, session, render_template
from engine.simulation import SimulationEngine
from engine.world_data import NATIONALITY_LIST, POSITION_LIST, CLUBS
from engine.database import create_career, init_db, save_snapshot
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
init_db()


# ── Helpers ───────────────────────────────────────────────────────────────────

def get_engine() -> SimulationEngine | None:
    state = session.get("state")
    if not state:
        return None
    return SimulationEngine.from_dict(state)

def save_engine(eng: SimulationEngine, extra: dict = None) -> dict:
    save_snapshot(eng.player)
    state = eng.to_dict()
    session["state"] = state
    if extra:
        state.update(extra)
    return state


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/meta", methods=["GET"])
def meta():
    """Devuelve las opciones de creación de personaje."""
    return jsonify({
        "nationalities": NATIONALITY_LIST,
        "positions":     POSITION_LIST,
        "leagues":       list(CLUBS.keys()),
    })


@app.route("/api/start", methods=["POST"])
def start():
    data = request.get_json() or {}
    name = data.get("name", "").strip()
    if not name:
        return jsonify({"error": "El nombre es obligatorio"}), 400

    position    = data.get("position", "Delantero Centro")
    nationality = data.get("nationality", "Argentina")

    if position not in POSITION_LIST:
        return jsonify({"error": "Posición inválida"}), 400
    if nationality not in NATIONALITY_LIST:
        return jsonify({"error": "Nacionalidad inválida"}), 400

    eng   = SimulationEngine(name, position, nationality)
    state = save_engine(eng)
    return jsonify({"ok": True, "state": state})


@app.route("/api/state", methods=["GET"])
def get_state():
    eng = get_engine()
    if not eng:
        return jsonify({"error": "Sin sesión activa"}), 404
    return jsonify(save_engine(eng))


@app.route("/api/action", methods=["POST"])
def action():
    eng = get_engine()
    if not eng:
        return jsonify({"error": "Sin sesión activa"}), 404

    data      = request.get_json() or {}
    action_id = data.get("action")
    if not action_id:
        return jsonify({"error": "Falta el campo 'action'"}), 400

    result = eng.apply_action(action_id)
    if "error" in result:
        return jsonify(result), 400

    state = save_engine(eng)
    return jsonify({"ok": True, "result": result, "state": state})


@app.route("/api/event_choice", methods=["POST"])
def event_choice():
    """Procesa la elección del jugador en un evento narrativo."""
    eng = get_engine()
    if not eng:
        return jsonify({"error": "Sin sesión activa"}), 404

    data    = request.get_json() or {}
    effects = data.get("effects", {})

    result = eng.apply_event_choice(effects)
    state  = save_engine(eng)
    return jsonify({"ok": True, "result": result, "state": state})


@app.route("/api/reset", methods=["POST"])
def reset():
    session.clear()
    return jsonify({"ok": True})


# ── Entry ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True)

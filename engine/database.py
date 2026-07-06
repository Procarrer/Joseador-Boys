"""
Persistencia simple de carreras y estadisticas acumuladas.
"""
import json
import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent.parent / "career_stats.db"


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS player_careers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                nationality TEXT NOT NULL,
                position TEXT NOT NULL,
                starting_league TEXT,
                current_club TEXT,
                current_league TEXT,
                status TEXT NOT NULL DEFAULT 'active',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                retired_at TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS player_snapshots (
                player_id INTEGER PRIMARY KEY,
                season INTEGER NOT NULL,
                day INTEGER NOT NULL,
                age INTEGER NOT NULL,
                club TEXT,
                league TEXT,
                matches INTEGER NOT NULL,
                goals INTEGER NOT NULL,
                assists INTEGER NOT NULL,
                saves INTEGER NOT NULL,
                clean_sheets INTEGER NOT NULL,
                avg_rating REAL NOT NULL,
                fame INTEGER NOT NULL,
                awards_json TEXT NOT NULL,
                trophies_json TEXT NOT NULL,
                state_json TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(player_id) REFERENCES player_careers(id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS season_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_id INTEGER NOT NULL,
                season INTEGER NOT NULL,
                club TEXT,
                league TEXT,
                matches INTEGER NOT NULL,
                goals INTEGER NOT NULL,
                assists INTEGER NOT NULL,
                saves INTEGER NOT NULL,
                clean_sheets INTEGER NOT NULL,
                avg_rating REAL NOT NULL,
                awards_json TEXT NOT NULL,
                trophies_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(player_id, season),
                FOREIGN KEY(player_id) REFERENCES player_careers(id)
            )
        """)


def create_career(player) -> int:
    init_db()
    with _connect() as conn:
        cur = conn.execute("""
            INSERT INTO player_careers
                (name, nationality, position, starting_league, current_club, current_league)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            player.name, player.nationality, player.position, player.starting_league,
            player.club_name, player.club_league,
        ))
        return int(cur.lastrowid)


def save_snapshot(player):
    if not getattr(player, "player_id", None):
        return
    init_db()
    state = player.to_dict()
    status = "retired" if player.game_over else "active"
    with _connect() as conn:
        conn.execute("""
            UPDATE player_careers
            SET current_club = ?, current_league = ?, status = ?,
                retired_at = CASE WHEN ? = 'retired' AND retired_at IS NULL THEN CURRENT_TIMESTAMP ELSE retired_at END,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (player.club_name, player.club_league, status, status, player.player_id))
        conn.execute("""
            INSERT INTO player_snapshots (
                player_id, season, day, age, club, league, matches, goals, assists,
                saves, clean_sheets, avg_rating, fame, awards_json, trophies_json, state_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(player_id) DO UPDATE SET
                season=excluded.season, day=excluded.day, age=excluded.age,
                club=excluded.club, league=excluded.league, matches=excluded.matches,
                goals=excluded.goals, assists=excluded.assists, saves=excluded.saves,
                clean_sheets=excluded.clean_sheets, avg_rating=excluded.avg_rating,
                fame=excluded.fame, awards_json=excluded.awards_json,
                trophies_json=excluded.trophies_json, state_json=excluded.state_json,
                updated_at=CURRENT_TIMESTAMP
        """, (
            player.player_id, player.season, player.day, player.real_age(),
            player.club_name, player.club_league, player.matches, player.goals,
            player.assists, player.saves, player.clean_sheets, player.avg_rating(),
            player.fame, json.dumps(player.awards, ensure_ascii=False),
            json.dumps(player.trophies, ensure_ascii=False),
            json.dumps(state, ensure_ascii=False),
        ))


def save_season(player, season: int, awards: list[str], trophies: list[str]):
    if not getattr(player, "player_id", None):
        return
    init_db()
    with _connect() as conn:
        conn.execute("""
            INSERT INTO season_stats (
                player_id, season, club, league, matches, goals, assists, saves,
                clean_sheets, avg_rating, awards_json, trophies_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(player_id, season) DO UPDATE SET
                club=excluded.club, league=excluded.league, matches=excluded.matches,
                goals=excluded.goals, assists=excluded.assists, saves=excluded.saves,
                clean_sheets=excluded.clean_sheets, avg_rating=excluded.avg_rating,
                awards_json=excluded.awards_json, trophies_json=excluded.trophies_json
        """, (
            player.player_id, season, player.club_name, player.club_league,
            player.matches, player.goals, player.assists, player.saves,
            player.clean_sheets, player.avg_rating(),
            json.dumps(awards, ensure_ascii=False),
            json.dumps(trophies, ensure_ascii=False),
        ))

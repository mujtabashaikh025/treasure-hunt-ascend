import sqlite3
import os

DB_PATH = 'treasure_hunt.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Create table for team progress
    c.execute('''
        CREATE TABLE IF NOT EXISTS teams (
            team_id TEXT PRIMARY KEY,
            current_clue INTEGER DEFAULT 1,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def get_team_progress(team_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT current_clue FROM teams WHERE team_id = ?', (team_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return row[0]
    return None

def update_team_progress(team_id, clue_number):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Insert or replace (update) the current clue
    c.execute('''
        INSERT INTO teams (team_id, current_clue, last_updated)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(team_id) DO UPDATE SET
            current_clue = excluded.current_clue,
            last_updated = CURRENT_TIMESTAMP
        WHERE excluded.current_clue > teams.current_clue
    ''', (team_id, clue_number))
    conn.commit()
    conn.close()

def get_all_teams():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT team_id, current_clue, last_updated FROM teams ORDER BY team_id')
    rows = c.fetchall()
    conn.close()
    return [{'team_id': r[0], 'current_clue': r[1], 'last_updated': r[2]} for r in rows]

def reset_all_teams():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('DELETE FROM teams')
    conn.commit()
    conn.close()

# Initialize on import
init_db()

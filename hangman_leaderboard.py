import sqlite3

LB_PATH = "hangman-leaderboard.db"


##Ensure creation/connection of leaderboard
def init_leaderboard():
    with sqlite3.connect(LB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                user_id INTEGER PRIMARY KEY,
                wins INTEGER DEFAULT 0,
                losses INTEGER DEFAULT 0,
                win_percent REAL GENERATED ALWAYS AS (
                    COALESCE(ROUND((wins * 100.0) / NULLIF(wins+losses, 0), 1), 0.0)
                ) VIRTUAL
            )
        """)


def lb_win(user_id: int):
    with sqlite3.connect(LB_PATH) as conn:
        conn.execute("""
            INSERT INTO scores (user_id, wins)
            VALUES (?, 1)
            ON CONFLICT(user_id) DO UPDATE SET wins = wins + 1
        """, (user_id,))


def lb_loss(user_id: int):
    with sqlite3.connect(LB_PATH) as conn:
        conn.execute("""
           INSERT INTO scores (user_id, losses)
           VALUES (?, 1)
           ON CONFLICT(user_id) DO UPDATE SET losses = losses + 1 
        """, (user_id,))


def get_top_lb(limit: int = 5):
    with sqlite3.connect(LB_PATH) as conn:
        cursor = conn.execute(
            """SELECT user_id, wins, losses, win_percent
              FROM scores 
              ORDER BY wins DESC, win_percent DESC
              LIMIT ?
              """,
            (limit,),
        )
        return cursor.fetchall()
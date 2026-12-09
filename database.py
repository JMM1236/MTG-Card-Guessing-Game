
import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().with_name("high_scores.db")


def create_table(connection):
    # Initialize the new table and import old scores only once.
    connection.execute("BEGIN IMMEDIATE")
    existing = connection.execute("""
        SELECT 1 FROM sqlite_master
        WHERE type = 'table' AND name = 'personal_bests'
    """).fetchone()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS personal_bests (
            difficulty TEXT NOT NULL,
            set_code TEXT NOT NULL,
            score INTEGER NOT NULL,
            correct_answers INTEGER NOT NULL,
            incorrect_answers INTEGER NOT NULL,
            best_streak INTEGER NOT NULL,
            PRIMARY KEY (difficulty, set_code)
        )
    """)

    if existing is None:
        old_table = connection.execute("""
            SELECT 1 FROM sqlite_master
            WHERE type = 'table' AND name = 'high_scores'
        """).fetchone()

        if old_table:
            connection.execute("""
                INSERT INTO personal_bests (
                    difficulty, set_code, score, correct_answers,
                    incorrect_answers, best_streak
                )
                SELECT difficulty, set_code, score, correct_answers,
                       incorrect_answers, best_streak
                FROM (
                    SELECT *, ROW_NUMBER() OVER (
                        PARTITION BY difficulty, set_code
                        ORDER BY score DESC, best_streak DESC, id ASC
                    ) AS position
                    FROM high_scores
                )
                WHERE position = 1
            """)


def save_score(difficulty, set_code, player):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        create_table(connection)
        result = connection.execute("""
            INSERT INTO personal_bests (
                difficulty, set_code, score, correct_answers,
                incorrect_answers, best_streak
            ) VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(difficulty, set_code) DO UPDATE SET
                score = excluded.score,
                correct_answers = excluded.correct_answers,
                incorrect_answers = excluded.incorrect_answers,
                best_streak = excluded.best_streak
            WHERE excluded.score > personal_bests.score
               OR (excluded.score = personal_bests.score
                   AND excluded.best_streak > personal_bests.best_streak)
        """, (
            difficulty, set_code or "", player.score,
            player.correct_answers, player.incorrect_answers,
            player.best_streak
        ))
        return result.rowcount > 0


def get_personal_best(difficulty, set_code):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        create_table(connection)
        return connection.execute("""
            SELECT score, correct_answers, incorrect_answers, best_streak
            FROM personal_bests
            WHERE difficulty = ? AND set_code = ?
        """, (difficulty, set_code or "")).fetchone()

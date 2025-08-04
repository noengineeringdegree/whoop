from typing import Optional
import sqlite3
from contextlib import contextmanager
import uuid
import json

class Database:
    _instance: Optional['Database'] = None
    
    def __init__(self):
        self.conn = None
    
    @classmethod
    def get_instance(cls) -> 'Database':
        if cls._instance is None:
            cls._instance = Database()
        return cls._instance
    
    def connect(self):
        """Connect to the SQLite database"""
        if not self.conn:
            self.conn = sqlite3.connect('data/workout_tracker.db')
            self.conn.row_factory = sqlite3.Row
    
    def disconnect(self):
        """Close the database connection"""
        if self.conn:
            self.conn.close()
            self.conn = None
    
    @contextmanager
    def transaction(self):
        """Context manager for database transactions"""
        if not self.conn:
            self.connect()
        
        try:
            yield self.conn
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            raise e

# Repository base class
class BaseRepository:
    def __init__(self):
        self.db = Database.get_instance()
    
    def _execute(self, query: str, params: tuple = None):
        """Execute a query and return results"""
        with self.db.transaction() as conn:
            cur = conn.cursor()
            try:
                cur.execute(query, params or ())
                if query.strip().upper().startswith('SELECT'):
                    return [dict(row) for row in cur.fetchall()]
                elif 'RETURNING' in query.upper():
                    # For SQLite, we need to get the last inserted row
                    last_id = cur.lastrowid
                    cur.execute(f"SELECT * FROM {query.split()[2]} WHERE rowid = ?", (last_id,))
                    return [dict(row) for row in cur.fetchall()]
                return None
            except sqlite3.OperationalError as e:
                print(f"SQL Error: {e}")
                raise

# Example repository implementation
class ExerciseSetRepository(BaseRepository):
    def create(self, workout_exercise_id: str, set_data: dict) -> dict:
        query = """
        INSERT INTO sets (
            id, workout_exercise_id, set_number, weight, reps,
            avg_velocity, peak_velocity, was_difficult, failed
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        RETURNING *
        """
        params = (
            str(uuid.uuid4()), workout_exercise_id, set_data['set_number'],
            set_data['weight'], set_data['reps'], set_data['avg_velocity'],
            set_data['peak_velocity'], set_data['was_difficult'],
            set_data.get('failed', False)
        )
        
        with self.db.transaction() as conn:
            cur = conn.cursor()
            cur.execute(query, params)
            cur.execute("SELECT * FROM sets WHERE id = ?", (params[0],))
            return dict(cur.fetchone())

    def get_by_workout(self, workout_exercise_id: str) -> list:
        query = "SELECT * FROM sets WHERE workout_exercise_id = ? ORDER BY set_number;"
        return self._execute(query, (workout_exercise_id,))
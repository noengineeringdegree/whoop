from typing import Optional, List
import sqlite3
from contextlib import contextmanager
import uuid
from datetime import datetime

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

class WorkoutRepository(BaseRepository):
    def create(self, user_id: str, notes: Optional[str] = None) -> dict:
        query = """
        INSERT INTO workouts (id, user_id, timestamp, notes)
        VALUES (?, ?, ?, ?)
        """
        workout_id = str(uuid.uuid4())
        self._execute(query, (workout_id, user_id, datetime.now(), notes))
        return self.get_by_id(workout_id)
    
    def get_by_id(self, workout_id: str) -> Optional[dict]:
        query = "SELECT * FROM workouts WHERE id = ?"
        result = self._execute(query, (workout_id,))
        return result[0] if result else None
    
    def get_by_user(self, user_id: str, limit: int = 10) -> List[dict]:
        query = "SELECT * FROM workouts WHERE user_id = ? ORDER BY timestamp DESC LIMIT ?"
        return self._execute(query, (user_id, limit))

class WorkoutExerciseRepository(BaseRepository):
    def create(self, workout_id: str, exercise_id: str, order: int) -> dict:
        query = """
        INSERT INTO workout_exercises (id, workout_id, exercise_id, "order")
        VALUES (?, ?, ?, ?)
        """
        exercise_id = str(uuid.uuid4())
        self._execute(query, (exercise_id, workout_id, exercise_id, order))
        return self.get_by_id(exercise_id)
    
    def get_by_id(self, exercise_id: str) -> Optional[dict]:
        query = "SELECT * FROM workout_exercises WHERE id = ?"
        result = self._execute(query, (exercise_id,))
        return result[0] if result else None
    
    def get_by_workout(self, workout_id: str) -> List[dict]:
        query = """
        SELECT we.*, e.name, e.muscle_group
        FROM workout_exercises we
        JOIN exercises e ON we.exercise_id = e.id
        WHERE we.workout_id = ?
        ORDER BY we."order"
        """
        return self._execute(query, (workout_id,))

class SetRepository(BaseRepository):
    def create(self, workout_exercise_id: str, set_data: dict) -> dict:
        query = """
        INSERT INTO sets (
            id, workout_exercise_id, set_number, reps,
            weight_kg, effort_rating, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        set_id = str(uuid.uuid4())
        params = (
            set_id,
            workout_exercise_id,
            set_data['set_number'],
            set_data['reps'],
            set_data['weight_kg'],
            set_data['effort_rating'],
            set_data.get('notes')
        )
        self._execute(query, params)
        return self.get_by_id(set_id)
    
    def get_by_id(self, set_id: str) -> Optional[dict]:
        query = "SELECT * FROM sets WHERE id = ?"
        result = self._execute(query, (set_id,))
        return result[0] if result else None
    
    def get_by_workout_exercise(self, workout_exercise_id: str) -> List[dict]:
        query = "SELECT * FROM sets WHERE workout_exercise_id = ? ORDER BY set_number"
        return self._execute(query, (workout_exercise_id,))

class ExerciseRepository(BaseRepository):
    def get_all(self) -> List[dict]:
        return self._execute("SELECT * FROM exercises ORDER BY name")
    
    def get_by_id(self, exercise_id: str) -> Optional[dict]:
        query = "SELECT * FROM exercises WHERE id = ?"
        result = self._execute(query, (exercise_id,))
        return result[0] if result else None
    
    def get_by_muscle_group(self, muscle_group: str) -> List[dict]:
        query = "SELECT * FROM exercises WHERE muscle_group = ? ORDER BY name"
        return self._execute(query, (muscle_group,))
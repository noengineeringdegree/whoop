from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Dict
from datetime import datetime
import uuid

class MuscleGroup(str, Enum):
    CHEST = "CHEST"
    SHOULDERS = "SHOULDERS"
    TRICEPS = "TRICEPS"
    BICEPS = "BICEPS"
    UPPER_BACK = "UPPER_BACK"
    MID_BACK = "MID_BACK"
    LOWER_BACK = "LOWER_BACK"
    QUADS = "QUADS"
    HAMSTRINGS = "HAMSTRINGS"
    CALVES = "CALVES"

    @property
    def label(self) -> str:
        return self.value.replace("_", " ").title()

@dataclass
class WhoopData:
    """WHOOP biometric data for a workout session"""
    strain_score: float
    average_heart_rate: Optional[int] = None
    max_heart_rate: Optional[int] = None
    zone_durations: Optional[Dict[str, float]] = None
    
    @classmethod
    def from_api_response(cls, data: dict) -> 'WhoopData':
        score = data.get('score', {})
        return cls(
            strain_score=score.get('strain', 0.0),
            average_heart_rate=score.get('average_heart_rate'),
            max_heart_rate=score.get('max_heart_rate'),
            zone_durations=score.get('zone_durations', {})
        )

@dataclass
class ExerciseSet:
    """Represents a single set of an exercise with performance metrics"""
    id: str
    workout_exercise_id: str
    set_number: int
    reps: int
    weight_kg: float
    effort_rating: int  # 1-10 scale
    strain_score: float = 0.0  # Computed as reps * effort_rating
    notes: Optional[str] = None
    
    @property
    def weight_lbs(self) -> float:
        """Convert weight to lbs for display"""
        return self.weight_kg * 2.20462
    
    @classmethod
    def from_lbs(cls, id: str, workout_exercise_id: str, set_number: int,
                 reps: int, weight_lbs: float, effort_rating: int,
                 notes: Optional[str] = None) -> 'ExerciseSet':
        """Create a set using weight in lbs"""
        weight_kg = weight_lbs / 2.20462
        return cls(
            id=id,
            workout_exercise_id=workout_exercise_id,
            set_number=set_number,
            reps=reps,
            weight_kg=weight_kg,
            effort_rating=effort_rating,
            strain_score=reps * effort_rating,
            notes=notes
        )

@dataclass
class Exercise:
    """Represents an exercise definition"""
    id: str
    name: str
    muscle_group: MuscleGroup

@dataclass
class WorkoutExercise:
    """Represents an exercise within a workout"""
    id: str
    workout_id: str
    exercise_id: str
    order: int
    sets: List[ExerciseSet] = None
    
    def add_set(self, reps: int, weight_kg: float, effort_rating: int,
                notes: Optional[str] = None) -> ExerciseSet:
        """Add a new set to this exercise"""
        if self.sets is None:
            self.sets = []
            
        new_set = ExerciseSet(
            id=str(uuid.uuid4()),
            workout_exercise_id=self.id,
            set_number=len(self.sets) + 1,
            reps=reps,
            weight_kg=weight_kg,
            effort_rating=effort_rating,
            notes=notes
        )
        self.sets.append(new_set)
        return new_set

@dataclass
class Workout:
    """Represents a complete workout session"""
    id: str
    user_id: str
    timestamp: datetime
    notes: Optional[str] = None
    exercises: List[WorkoutExercise] = None
    whoop_data: Optional[WhoopData] = None
    
    def add_exercise(self, exercise_id: str) -> WorkoutExercise:
        """Add a new exercise to this workout"""
        if self.exercises is None:
            self.exercises = []
            
        new_exercise = WorkoutExercise(
            id=str(uuid.uuid4()),
            workout_id=self.id,
            exercise_id=exercise_id,
            order=len(self.exercises) + 1
        )
        self.exercises.append(new_exercise)
        return new_exercise
    
    @property
    def total_strain_score(self) -> float:
        """Calculate total strain score for the workout"""
        if not self.exercises:
            return 0.0
            
        total = 0.0
        for exercise in self.exercises:
            if exercise.sets:
                total += sum(s.strain_score for s in exercise.sets)
        return total
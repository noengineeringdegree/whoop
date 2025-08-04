from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Dict
from datetime import datetime
import uuid

# Convert to database enums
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

class MovementCategory(str, Enum):
    UPPER = "UPPER"
    LOWER = "LOWER"
    ACCESSORY = "ACCESSORY"

@dataclass
class WhoopData:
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
    id: uuid.UUID
    workout_exercise_id: uuid.UUID
    set_number: int
    weight: float
    reps: float  # Changed to float for partial reps
    avg_velocity: float
    peak_velocity: float
    was_difficult: bool
    failed: bool = False
    muscle_groups: List[MuscleGroup] = None
    whoop_data: Optional[WhoopData] = None
    
    @property
    def primary_category(self) -> MovementCategory:
        """Determine the primary movement category based on muscle groups"""
        if not self.muscle_groups:
            return MovementCategory.ACCESSORY
            
        lower_body = {MuscleGroup.QUADS, MuscleGroup.HAMSTRINGS, MuscleGroup.CALVES}
        upper_body = {MuscleGroup.CHEST, MuscleGroup.SHOULDERS, MuscleGroup.TRICEPS,
                     MuscleGroup.BICEPS, MuscleGroup.UPPER_BACK, MuscleGroup.MID_BACK}
                     
        muscle_set = set(self.muscle_groups)
        if muscle_set & lower_body:
            return MovementCategory.LOWER
        elif muscle_set & upper_body:
            return MovementCategory.UPPER
        return MovementCategory.ACCESSORY
    
    def calculate_sr_score(self) -> float:
        """Calculate Strength-Rep score for this set"""
        if self.failed:
            return 0.0
            
        # Base score is weight * reps
        base_score = self.weight * self.reps
        
        # Velocity multiplier
        velocity_mult = 1.0
        if self.avg_velocity >= 0.5:  # Good velocity
            velocity_mult = 1.1
        elif self.avg_velocity <= 0.2:  # Poor velocity
            velocity_mult = 0.9
            
        # Difficulty multiplier
        difficulty_mult = 1.1 if self.was_difficult else 1.0
        
        return base_score * velocity_mult * difficulty_mult
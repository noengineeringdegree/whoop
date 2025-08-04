from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime
import uuid
from snowball import ExerciseSet, MuscleGroup, MovementCategory, WhoopData
from database import Database, BaseRepository, ExerciseSetRepository

class WorkoutExerciseRepository(BaseRepository):
    def create(self, user_id: str, exercise_id: str, strain_log_id: Optional[str] = None) -> dict:
        query = """
        INSERT INTO workout_exercises (id, user_id, exercise_id)
        VALUES (?, ?, ?)
        RETURNING *;
        """
        params = (str(uuid.uuid4()), user_id, exercise_id)
        result = self._execute(query, params)
        return result[0] if result else None

    def update_score(self, id: str, total_score: float) -> dict:
        # First update
        update_query = "UPDATE workout_exercises SET total_score = ? WHERE id = ?"
        self._execute(update_query, (total_score, id))
        
        # Then select
        select_query = "SELECT * FROM workout_exercises WHERE id = ?"
        result = self._execute(select_query, (id,))
        return result[0] if result else None

class WorkoutScorer:
    """Service that handles real-time workout scoring and aggregation"""
    
    def __init__(self):
        self.db = Database.get_instance()
        self.exercise_repo = WorkoutExerciseRepository()
        self.set_repo = ExerciseSetRepository()
        self.current_workout_exercise: Optional[dict] = None
        self.current_sets: List[ExerciseSet] = []
        
    def start_workout(self, user_id: str, whoop_data: Optional[WhoopData] = None) -> None:
        """Initialize a new workout session"""
        self.user_id = str(user_id)  # Ensure user_id is string
        self.whoop_data = whoop_data
        
    def start_exercise(self, 
                      exercise_id: str,
                      muscle_groups: List[MuscleGroup],
                      target_reps: int = 10) -> None:
        """Start a new exercise in the current workout"""
        if not hasattr(self, 'user_id'):
            raise ValueError("Must start workout before starting exercise")
            
        print(f"DEBUG: Starting exercise with ID: {exercise_id}")
        print(f"DEBUG: User ID: {self.user_id}")
            
        # Create new workout exercise record
        strain_log_id = None
        if self.whoop_data:
            # Here you would create strain log and get its ID
            pass
            
        result = self.exercise_repo.create(
            self.user_id,
            exercise_id,
            strain_log_id
        )
        
        print(f"DEBUG: Exercise creation result: {result}")
        
        if not result:
            raise ValueError("Failed to create workout exercise record")
            
        self.current_workout_exercise = result
        self.current_muscle_groups = muscle_groups  # Store muscle groups for later use
        self.current_sets = []
    
    def record_set(self,
                  weight: float,
                  reps: float,
                  avg_velocity: float,
                  peak_velocity: float,
                  was_difficult: bool) -> dict:
        """Record a single set and get immediate feedback"""
        if not self.current_workout_exercise:
            raise ValueError("Must start exercise before recording sets")
            
        print(f"DEBUG: Recording set with weight: {weight}, reps: {reps}")
            
        # Create new set
        set_data = {
            'set_number': len(self.current_sets) + 1,
            'weight': weight,
            'reps': reps,
            'avg_velocity': avg_velocity,
            'peak_velocity': peak_velocity,
            'was_difficult': was_difficult,
            'failed': int(reps) != reps  # Detect partial reps
        }
        
        print(f"DEBUG: Set data: {set_data}")
        print(f"DEBUG: Current workout exercise: {self.current_workout_exercise}")
        
        new_set = self.set_repo.create(
            self.current_workout_exercise['id'],
            set_data
        )
        
        print(f"DEBUG: New set result: {new_set}")
        
        # Convert to ExerciseSet for analysis
        exercise_set = ExerciseSet(
            id=new_set['id'],
            workout_exercise_id=new_set['workout_exercise_id'],
            set_number=new_set['set_number'],
            weight=new_set['weight'],
            reps=new_set['reps'],
            avg_velocity=new_set['avg_velocity'],
            peak_velocity=new_set['peak_velocity'],
            was_difficult=new_set['was_difficult'],
            failed=new_set['failed'],
            muscle_groups=self.current_muscle_groups  # Add muscle groups from current exercise
        )
        
        self.current_sets.append(exercise_set)
        
        # Get immediate feedback
        return self.analyze_set(exercise_set)
    
    def analyze_set(self, set_data: ExerciseSet) -> dict:
        """Analyze a single set for immediate feedback"""
        # Constants from research
        VELOCITY_THRESHOLDS = {
            MovementCategory.UPPER: {"min": 0.15, "optimal": 0.3, "power": 0.5},
            MovementCategory.LOWER: {"min": 0.3, "optimal": 0.5, "power": 0.7},
            MovementCategory.ACCESSORY: {"min": 0.2, "optimal": 0.4, "power": 0.6}
        }
        
        PROGRESSION_RATES = {
            MovementCategory.UPPER: {"min": 0.025, "max": 0.05},
            MovementCategory.LOWER: {"min": 0.05, "max": 0.10},
            MovementCategory.ACCESSORY: {"min": 0.01, "max": 0.025}
        }

        if set_data.failed:
            return {
                "current_weight": set_data.weight,
                "new_weight": round(set_data.weight * 0.9, 1),
                "recommendation": "DECREASE WEIGHT - FAILED SET",
                "score": 0
            }

        category = set_data.primary_category
        thresh = VELOCITY_THRESHOLDS[category]
        prog_rates = PROGRESSION_RATES[category]

        if set_data.avg_velocity < thresh["min"]:
            recommendation = "DECREASE WEIGHT"
            new_weight = set_data.weight * 0.95
        elif set_data.avg_velocity > thresh["power"] and not set_data.was_difficult:
            recommendation = "INCREASE WEIGHT SIGNIFICANTLY"
            new_weight = set_data.weight * (1 + prog_rates["max"])
        elif set_data.avg_velocity >= thresh["optimal"] and not set_data.was_difficult:
            recommendation = "INCREASE WEIGHT MODERATELY"
            new_weight = set_data.weight * (1 + prog_rates["min"])
        else:
            recommendation = "MAINTAIN WEIGHT"
            new_weight = set_data.weight

        return {
            "current_weight": set_data.weight,
            "new_weight": round(new_weight, 1),
            "recommendation": recommendation,
            "score": set_data.calculate_sr_score()
        }
    
    def complete_exercise(self) -> dict:
        """Complete current exercise and get exercise summary"""
        print(f"DEBUG: Completing exercise. Current sets: {self.current_sets}")
        print(f"DEBUG: Current workout exercise: {self.current_workout_exercise}")
        
        if not self.current_workout_exercise or not self.current_sets:
            raise ValueError("Cannot complete exercise with no sets")
            
        # Calculate total score
        total_score = sum(set.calculate_sr_score() for set in self.current_sets)
        print(f"DEBUG: Calculated total score: {total_score}")
        
        # Update workout exercise score
        result = self.exercise_repo.update_score(
            self.current_workout_exercise['id'],
            total_score
        )
        print(f"DEBUG: Update score result: {result}")
        
        # Calculate summary
        total_reps = sum(set.reps for set in self.current_sets if not set.failed)
        failed_sets = sum(1 for set in self.current_sets if set.failed)
        
        exercise_summary = {
            "total_score": total_score,
            "total_reps": total_reps,
            "failed_sets": failed_sets,
            "muscle_groups": {
                muscle.label: total_score for muscle in self.current_sets[0].muscle_groups
            } if self.current_sets else {}
        }
        
        # Reset current exercise
        self.current_workout_exercise = None
        self.current_sets = []
        
        return exercise_summary
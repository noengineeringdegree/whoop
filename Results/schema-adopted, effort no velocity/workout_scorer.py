from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime
import uuid
from snowball import (
    ExerciseSet, MuscleGroup, WhoopData, Workout,
    WorkoutExercise, Exercise
)
from database import (
    WorkoutRepository, WorkoutExerciseRepository,
    SetRepository, ExerciseRepository
)

class WorkoutSession:
    """Manages an active workout session"""
    
    def __init__(self):
        self.workout_repo = WorkoutRepository()
        self.exercise_repo = WorkoutExerciseRepository()
        self.set_repo = SetRepository()
        self.current_workout: Optional[Workout] = None
        self.current_exercise: Optional[WorkoutExercise] = None
        
    def start_workout(self, user_id: str, notes: Optional[str] = None,
                     whoop_data: Optional[WhoopData] = None) -> Workout:
        """Initialize a new workout session"""
        # Create workout record
        workout_data = self.workout_repo.create(user_id, notes)
        
        # Create Workout object
        self.current_workout = Workout(
            id=workout_data['id'],
            user_id=user_id,
            timestamp=datetime.now(),
            notes=notes,
            whoop_data=whoop_data
        )
        
        return self.current_workout
    
    def add_exercise(self, exercise_id: str) -> WorkoutExercise:
        """Add a new exercise to the current workout"""
        if not self.current_workout:
            raise ValueError("Must start workout before adding exercises")
        
        # Create workout exercise record
        exercise_data = self.exercise_repo.create(
            self.current_workout.id,
            exercise_id,
            len(self.current_workout.exercises or []) + 1
        )
        
        # Create WorkoutExercise object
        self.current_exercise = WorkoutExercise(
            id=exercise_data['id'],
            workout_id=self.current_workout.id,
            exercise_id=exercise_id,
            order=exercise_data['order']
        )
        
        # Add to workout
        if not self.current_workout.exercises:
            self.current_workout.exercises = []
        self.current_workout.exercises.append(self.current_exercise)
        
        return self.current_exercise
    
    def record_set(self, reps: int, weight_kg: float, effort_rating: int,
                  notes: Optional[str] = None) -> dict:
        """Record a set and get immediate feedback"""
        if not self.current_exercise:
            raise ValueError("Must start exercise before recording sets")
        
        # Validate effort rating
        if not 1 <= effort_rating <= 10:
            raise ValueError("Effort rating must be between 1 and 10")
        
        # Create set data
        set_data = {
            'set_number': len(self.current_exercise.sets or []) + 1,
            'reps': reps,
            'weight_kg': weight_kg,
            'effort_rating': effort_rating,
            'notes': notes
        }
        
        # Create set record
        set_record = self.set_repo.create(
            self.current_exercise.id,
            set_data
        )
        
        # Create ExerciseSet object and add to exercise
        new_set = ExerciseSet(
            id=set_record['id'],
            workout_exercise_id=self.current_exercise.id,
            set_number=set_record['set_number'],
            reps=set_record['reps'],
            weight_kg=set_record['weight_kg'],
            effort_rating=set_record['effort_rating'],
            strain_score=set_record['strain_score'],
            notes=set_record['notes']
        )
        
        if not self.current_exercise.sets:
            self.current_exercise.sets = []
        self.current_exercise.sets.append(new_set)
        
        # Analyze set and provide feedback
        return self.analyze_set(new_set)
    
    def analyze_set(self, set_data: ExerciseSet) -> dict:
        """Analyze a single set and provide recommendations"""
        # Calculate relative intensity based on effort rating
        relative_intensity = set_data.effort_rating / 10.0
        
        # Determine weight adjustment based on effort and reps
        if set_data.effort_rating >= 9:  # Very hard
            if set_data.reps >= 8:
                recommendation = "INCREASE WEIGHT SIGNIFICANTLY"
                weight_change = 0.1  # 10% increase
            else:
                recommendation = "MAINTAIN WEIGHT"
                weight_change = 0
        elif set_data.effort_rating >= 7:  # Appropriately challenging
            if set_data.reps >= 12:
                recommendation = "INCREASE WEIGHT MODERATELY"
                weight_change = 0.05  # 5% increase
            else:
                recommendation = "MAINTAIN WEIGHT"
                weight_change = 0
        elif set_data.effort_rating <= 4:  # Too easy
            recommendation = "INCREASE WEIGHT SIGNIFICANTLY"
            weight_change = 0.15  # 15% increase
        else:  # Moderate effort
            if set_data.reps > 12:
                recommendation = "INCREASE WEIGHT MODERATELY"
                weight_change = 0.05
            else:
                recommendation = "MAINTAIN WEIGHT"
                weight_change = 0
        
        new_weight = set_data.weight_kg * (1 + weight_change)
        
        return {
            "set_number": set_data.set_number,
            "weight_kg": set_data.weight_kg,
            "weight_lbs": set_data.weight_lbs,
            "reps": set_data.reps,
            "effort_rating": set_data.effort_rating,
            "strain_score": set_data.strain_score,
            "relative_intensity": relative_intensity,
            "recommendation": recommendation,
            "next_weight_kg": round(new_weight, 1),
            "next_weight_lbs": round(new_weight * 2.20462, 1)
        }
    
    def complete_exercise(self) -> dict:
        """Complete current exercise and get summary"""
        if not self.current_exercise or not self.current_exercise.sets:
            raise ValueError("Cannot complete exercise with no sets")
        
        total_volume_kg = sum(s.weight_kg * s.reps for s in self.current_exercise.sets)
        total_strain = sum(s.strain_score for s in self.current_exercise.sets)
        avg_effort = sum(s.effort_rating for s in self.current_exercise.sets) / len(self.current_exercise.sets)
        
        summary = {
            "total_sets": len(self.current_exercise.sets),
            "total_reps": sum(s.reps for s in self.current_exercise.sets),
            "total_volume_kg": round(total_volume_kg, 1),
            "total_volume_lbs": round(total_volume_kg * 2.20462, 1),
            "average_effort": round(avg_effort, 1),
            "total_strain": total_strain,
            "sets": [self.analyze_set(s) for s in self.current_exercise.sets]
        }
        
        # Reset current exercise
        self.current_exercise = None
        
        return summary
    
    def complete_workout(self) -> dict:
        """Complete the workout and get full summary"""
        if not self.current_workout or not self.current_workout.exercises:
            raise ValueError("Cannot complete workout with no exercises")
        
        total_volume_kg = 0
        total_strain = 0
        exercise_summaries = []
        
        for exercise in self.current_workout.exercises:
            if exercise.sets:
                volume = sum(s.weight_kg * s.reps for s in exercise.sets)
                strain = sum(s.strain_score for s in exercise.sets)
                total_volume_kg += volume
                total_strain += strain
                
                exercise_summaries.append({
                    "exercise_id": exercise.exercise_id,
                    "sets": len(exercise.sets),
                    "volume_kg": round(volume, 1),
                    "volume_lbs": round(volume * 2.20462, 1),
                    "strain_score": strain
                })
        
        summary = {
            "workout_id": self.current_workout.id,
            "timestamp": self.current_workout.timestamp,
            "total_exercises": len(self.current_workout.exercises),
            "total_volume_kg": round(total_volume_kg, 1),
            "total_volume_lbs": round(total_volume_kg * 2.20462, 1),
            "total_strain": total_strain,
            "exercises": exercise_summaries
        }
        
        if self.current_workout.whoop_data:
            summary["whoop_strain"] = self.current_workout.whoop_data.strain_score
        
        # Reset session
        self.current_workout = None
        self.current_exercise = None
        
        return summary
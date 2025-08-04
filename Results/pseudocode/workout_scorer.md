```python
from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime
from enum import Enum
from snowball import (
    ExerciseSet, 
    MuscleGroup, 
    MovementCategory,
    WhoopData, 
    analyze_workout_performance
)

@dataclass
class Exercise:
    """Represents a single exercise in a workout"""
    name: str
    muscle_groups: List[MuscleGroup]
    sets: List[ExerciseSet]
    target_reps_per_set: int = 10
    
    @property
    def total_score(self) -> float:
        """Calculate total S*R score for this exercise"""
        return sum(set.calculate_sr_score() for set in self.sets if not set.failed)

@dataclass
class Workout:
    """Represents a full workout session"""
    date: datetime
    exercises: List[Exercise]
    whoop_data: Optional[WhoopData] = None

class WorkoutScorer:
    """Service that handles real-time workout scoring and aggregation"""
    
    def __init__(self):
        self.current_workout: Optional[Workout] = None
        self.current_exercise: Optional[Exercise] = None
        
    def start_workout(self, whoop_data: Optional[WhoopData] = None) -> None:
        """Initialize a new workout session"""
        self.current_workout = Workout(
            date=datetime.now(),
            exercises=[],
            whoop_data=whoop_data
        )
    
    def start_exercise(self, 
                      name: str,
                      muscle_groups: List[MuscleGroup],
                      target_reps: int = 10) -> None:
        """Start a new exercise in the current workout"""
        if not self.current_workout:
            raise ValueError("Must start workout before starting exercise")
            
        self.current_exercise = Exercise(
            name=name,
            muscle_groups=muscle_groups,
            sets=[],
            target_reps_per_set=target_reps
        )
    
    def record_set(self,
                  weight: float,
                  reps: int,
                  avg_velocity: float,
                  peak_velocity: float,
                  was_difficult: bool,
                  failed: bool = False) -> dict:
        """
        Record a single set and get immediate feedback
        Returns the analysis of the set for real-time feedback
        """
        if not self.current_exercise:
            raise ValueError("Must start exercise before recording sets")
            
        new_set = ExerciseSet(
            weight=weight,
            reps=reps,
            avg_velocity=avg_velocity,
            peak_velocity=peak_velocity,
            muscle_groups=self.current_exercise.muscle_groups,
            whoop_data=self.current_workout.whoop_data,
            was_difficult=was_difficult,
            failed=failed
        )
        
        self.current_exercise.sets.append(new_set)
        
        # Get immediate feedback for this set
        return analyze_workout_performance([new_set])
    
    def complete_exercise(self) -> dict:
        """
        Complete current exercise and get exercise summary
        Returns exercise-level analysis
        """
        if not self.current_exercise or not self.current_exercise.sets:
            raise ValueError("Cannot complete exercise with no sets")
            
        # Analyze full exercise performance
        exercise_analysis = analyze_workout_performance(
            self.current_exercise.sets,
            target_reps=len(self.current_exercise.sets) * self.current_exercise.target_reps_per_set
        )
        
        # Add exercise to workout
        self.current_workout.exercises.append(self.current_exercise)
        self.current_exercise = None
        
        return exercise_analysis
    
    def complete_workout(self) -> dict:
        """
        Complete the workout and get full workout summary
        Returns comprehensive workout analysis
        """
        if not self.current_workout or not self.current_workout.exercises:
            raise ValueError("Cannot complete workout with no exercises")
            
        # Calculate total workout scores by muscle group
        muscle_group_totals: Dict[MuscleGroup, float] = {}
        category_totals: Dict[MovementCategory, float] = {}
        total_volume = 0
        failed_sets = 0
        
        for exercise in self.current_workout.exercises:
            # Track volume and failed sets
            total_volume += sum(set.reps for set in exercise.sets if not set.failed)
            failed_sets += sum(1 for set in exercise.sets if set.failed)
            
            # Aggregate scores by muscle group
            for muscle in exercise.muscle_groups:
                if muscle not in muscle_group_totals:
                    muscle_group_totals[muscle] = 0
                muscle_group_totals[muscle] += exercise.total_score
                
                # Also track by movement category
                category = muscle.category
                if category not in category_totals:
                    category_totals[category] = 0
                category_totals[category] += exercise.total_score
        
        workout_summary = {
            "date": self.current_workout.date,
            "total_exercises": len(self.current_workout.exercises),
            "total_volume": total_volume,
            "failed_sets": failed_sets,
            "muscle_group_scores": {
                muscle.label: score 
                for muscle, score in muscle_group_totals.items()
            },
            "movement_category_scores": {
                category.value: score 
                for category, score in category_totals.items()
            },
            "total_workout_score": sum(category_totals.values())
        }
        
        # Reset for next workout
        self.current_workout = None
        return workout_summary

# Example Usage:
scorer = WorkoutScorer()

# Start workout with WHOOP data
scorer.start_workout(whoop_data=WhoopData.from_api_response({
    "score": {
        "strain": 8.2463,
        "average_heart_rate": 123,
        "max_heart_rate": 146,
        "zone_durations": {}
    }
}))

# Do bench press
scorer.start_exercise("Bench Press", [MuscleGroup.CHEST])

# Record sets
set1_feedback = scorer.record_set(
    weight=100,
    reps=10,
    avg_velocity=0.45,
    peak_velocity=0.55,
    was_difficult=False
)
print("Set 1 Feedback:", set1_feedback["recommendation"])

set2_feedback = scorer.record_set(
    weight=100,
    reps=9,
    avg_velocity=0.42,
    peak_velocity=0.52,
    was_difficult=True
)
print("Set 2 Feedback:", set2_feedback["recommendation"])

# Complete exercise
bench_summary = scorer.complete_exercise()
print("Bench Press Summary:", bench_summary)

# Do another exercise...
scorer.start_exercise("Shoulder Press", [MuscleGroup.SHOULDERS])
# ... record sets ...

# Get full workout summary
workout_summary = scorer.complete_workout()
print("Workout Summary:", workout_summary)
```
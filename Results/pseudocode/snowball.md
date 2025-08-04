```python
from enum import Enum
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime

class MovementCategory(Enum):
    UPPER = "upper"
    LOWER = "lower"
    ACCESSORY = "accessory"

class MuscleGroup(Enum):
    CHEST = ("chest", MovementCategory.UPPER)
    SHOULDERS = ("shoulders", MovementCategory.ACCESSORY)
    TRICEPS = ("arms_triceps", MovementCategory.ACCESSORY)
    BICEPS = ("arms_biceps", MovementCategory.ACCESSORY)
    DELTOIDS = ("arms_shoulders", MovementCategory.ACCESSORY)
    UPPER_BACK = ("back_upper", MovementCategory.UPPER)
    LOWER_BACK = ("back_lower", MovementCategory.UPPER)
    MID_BACK = ("back_mid", MovementCategory.UPPER)
    QUADS = ("legs_quads", MovementCategory.LOWER)
    HAMSTRINGS = ("legs_hams", MovementCategory.LOWER)
    CALVES = ("legs_calves", MovementCategory.ACCESSORY)

    def __init__(self, label: str, category: MovementCategory):
        self.label = label
        self.category = category

@dataclass
class WhoopData:
    strain: float
    avg_heart_rate: int
    max_heart_rate: int
    zone_durations: Dict[str, int]

    @classmethod
    def from_api_response(cls, api_data: dict) -> 'WhoopData':
        score = api_data.get('score', {})
        return cls(
            strain=score.get('strain', 0.0),
            avg_heart_rate=score.get('average_heart_rate', 0),
            max_heart_rate=score.get('max_heart_rate', 0),
            zone_durations=score.get('zone_durations', {})
        )

class ExerciseSet:
    def __init__(self, 
                 weight: float,
                 reps: int,
                 avg_velocity: float,
                 peak_velocity: float,
                 muscle_groups: List[MuscleGroup],
                 whoop_data: Optional[WhoopData] = None,
                 was_difficult: Optional[bool] = None,
                 failed: bool = False):
        self.weight = weight
        self.reps = reps
        self.avg_velocity = avg_velocity
        self.peak_velocity = peak_velocity
        self.muscle_groups = muscle_groups
        self.whoop_data = whoop_data
        self.was_difficult = was_difficult
        self.failed = failed

    @property
    def primary_category(self) -> MovementCategory:
        """Get the movement category of the primary muscle group"""
        return self.muscle_groups[0].category if self.muscle_groups else MovementCategory.ACCESSORY

    def calculate_sr_score(self) -> float:
        """Calculate base Sets×Reps score, before strain multiplication"""
        if self.failed:
            return 0
        
        base_score = self.weight * self.reps
        
        if self.whoop_data:
            strain_multiplier = min(15, max(1, self.whoop_data.strain))
            return base_score * strain_multiplier
        
        return base_score

def analyze_workout_performance(sets: List[ExerciseSet], target_reps: int = 36):
    """
    Enhanced analyzer that maps muscle groups to their movement categories
    for proper velocity and progression thresholds
    """
    # Base thresholds from research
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

    def calculate_velocity_score(set_data: ExerciseSet) -> float:
        # Get thresholds based on movement category
        category = set_data.primary_category
        thresh = VELOCITY_THRESHOLDS[category]
        
        if set_data.avg_velocity < thresh["min"]:
            return 0  # Too heavy
        elif set_data.avg_velocity > thresh["power"]:
            return 2  # Too light
        else:
            return 1  # Optimal range

    # Track scores by both muscle group and movement category
    muscle_group_scores: Dict[MuscleGroup, float] = {}
    category_scores: Dict[MovementCategory, float] = {}
    
    for set in sets:
        if not set.failed:
            sr_score = set.calculate_sr_score()
            
            # Track by muscle group
            for muscle in set.muscle_groups:
                if muscle not in muscle_group_scores:
                    muscle_group_scores[muscle] = 0
                muscle_group_scores[muscle] += sr_score
                
                # Also track by category
                category = muscle.category
                if category not in category_scores:
                    category_scores[category] = 0
                category_scores[category] += sr_score

    # Analyze total volume
    total_reps = sum(set.reps for set in sets if not set.failed)
    volume_score = 1 if total_reps >= target_reps else 0

    # Analyze velocity trends with early-set weighting
    velocity_scores = []
    for idx, set in enumerate(sets):
        if not set.failed:
            set_weight = 1.0 - (idx * 0.1)  # Weight earlier sets more heavily
            velocity_scores.append(calculate_velocity_score(set) * set_weight)
    
    avg_velocity_score = sum(velocity_scores) / len(velocity_scores) if velocity_scores else 0

    # Get progression rates based on movement category
    primary_category = sets[0].primary_category
    prog_rates = PROGRESSION_RATES[primary_category]
    current_weight = sets[0].weight

    # Decision logic combining volume, velocity, and difficulty feedback
    difficulty_feedback = [s.was_difficult for s in sets if s.was_difficult is not None]
    was_difficult = any(difficulty_feedback) if difficulty_feedback else None

    if volume_score == 1 and avg_velocity_score > 1.5 and was_difficult is False:
        new_weight = current_weight * (1 + prog_rates["max"])
        recommendation = "INCREASE WEIGHT SIGNIFICANTLY"
    elif volume_score == 1 and avg_velocity_score >= 1:
        new_weight = current_weight * (1 + prog_rates["min"])
        recommendation = "INCREASE WEIGHT MODERATELY"
    elif volume_score == 0 or avg_velocity_score < 0.5 or was_difficult is True:
        new_weight = current_weight * 0.95
        recommendation = "DECREASE WEIGHT"
    else:
        new_weight = current_weight
        recommendation = "MAINTAIN CURRENT WEIGHT"

    return {
        "current_weight": current_weight,
        "new_weight": round(new_weight, 1),
        "recommendation": recommendation,
        "velocity_analysis": {
            "avg_score": avg_velocity_score,
            "trend": velocity_scores
        },
        "volume_analysis": {
            "total_reps": total_reps,
            "target_met": volume_score == 1
        },
        "muscle_group_scores": muscle_group_scores,
        "category_scores": category_scores,
        "failed_sets": sum(1 for set in sets if set.failed),
        "difficulty_feedback": difficulty_feedback
    }

# Example Usage:
whoop_data = WhoopData.from_api_response({
    "score": {
        "strain": 8.2463,
        "average_heart_rate": 123,
        "max_heart_rate": 146,
        "zone_durations": {
            "zone_zero_milli": 300000,
            "zone_one_milli": 600000,
            "zone_two_milli": 900000,
            "zone_three_milli": 900000,
            "zone_four_milli": 600000,
            "zone_five_milli": 300000
        }
    }
})

# Example of chest exercise (UPPER category)
workout_data = [
    ExerciseSet(100, 10, 0.45, 0.55, [MuscleGroup.CHEST], whoop_data, was_difficult=False),
    ExerciseSet(100, 9, 0.42, 0.52, [MuscleGroup.CHEST], whoop_data, was_difficult=False),
    ExerciseSet(100, 9, 0.40, 0.48, [MuscleGroup.CHEST], whoop_data, was_difficult=True),
    ExerciseSet(100, 8, 0.38, 0.45, [MuscleGroup.CHEST], whoop_data, was_difficult=True)
]

result = analyze_workout_performance(workout_data)
```
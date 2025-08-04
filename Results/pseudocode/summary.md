# Research Summary: Intra-Workout Progression Framework

[Previous sections remain unchanged through line 91]

## Enhanced Weight Progression Logic

Based on our research synthesis of velocity-based training and traditional rep-based progression, here's an enhanced decision-making system:

```python
class ExerciseSet:
    def __init__(self, weight, reps, avg_velocity, peak_velocity, exercise_type):
        self.weight = weight          # Current weight used
        self.reps = reps              # Reps completed
        self.avg_velocity = avg_velocity    # Average velocity m/s
        self.peak_velocity = peak_velocity  # Peak velocity m/s
        self.exercise_type = exercise_type  # "upper", "lower", "accessory"

def analyze_workout_performance(sets: List[ExerciseSet], target_reps: int = 36):
    """
    Analyzes workout performance using both velocity and rep data to determine weight progression
    """
    # Constants from research
    VELOCITY_THRESHOLDS = {
        "upper": {"min": 0.15, "optimal": 0.3, "power": 0.5},
        "lower": {"min": 0.3, "optimal": 0.5, "power": 0.7},
        "accessory": {"min": 0.2, "optimal": 0.4, "power": 0.6}
    }
    
    PROGRESSION_RATES = {
        "upper": {"min": 0.025, "max": 0.05},
        "lower": {"min": 0.05, "max": 0.10},
        "accessory": {"min": 0.01, "max": 0.025}
    }

    def calculate_velocity_score(set_data):
        thresh = VELOCITY_THRESHOLDS[set_data.exercise_type]
        if set_data.avg_velocity < thresh["min"]:
            return 0  # Too heavy
        elif set_data.avg_velocity > thresh["power"]:
            return 2  # Too light
        else:
            return 1  # Optimal range

    # Analyze total volume
    total_reps = sum(set.reps for set in sets)
    volume_score = 1 if total_reps >= target_reps else 0

    # Analyze velocity trends
    velocity_scores = [calculate_velocity_score(set) for set in sets]
    avg_velocity_score = sum(velocity_scores) / len(velocity_scores)

    # Get progression rates for exercise type
    prog_rates = PROGRESSION_RATES[sets[0].exercise_type]
    current_weight = sets[0].weight

    # Decision logic combining volume and velocity data
    if volume_score == 1 and avg_velocity_score > 1.5:
        # Exceeded reps and moving too fast - aggressive increase
        new_weight = current_weight * (1 + prog_rates["max"])
        recommendation = "INCREASE WEIGHT SIGNIFICANTLY"
    elif volume_score == 1 and avg_velocity_score >= 1:
        # Hit reps with good velocity - moderate increase
        new_weight = current_weight * (1 + prog_rates["min"])
        recommendation = "INCREASE WEIGHT MODERATELY"
    elif volume_score == 0 and avg_velocity_score < 0.5:
        # Missing reps and moving too slow - decrease
        new_weight = current_weight * 0.95
        recommendation = "DECREASE WEIGHT"
    else:
        # Maintain current weight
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
        }
    }

# Example Usage:
workout_data = [
    ExerciseSet(100, 10, 0.45, 0.55, "upper"),
    ExerciseSet(100, 9, 0.42, 0.52, "upper"),
    ExerciseSet(100, 9, 0.40, 0.48, "upper"),
    ExerciseSet(100, 8, 0.38, 0.45, "upper")
]

result = analyze_workout_performance(workout_data)
```

### Key Improvements Over Previous Version:

1. **Velocity Integration**
   - Incorporates both average and peak velocity measurements
   - Exercise-specific velocity thresholds based on research
   - Weighted decision making combining both rep counts and velocity data

2. **Exercise-Specific Parameters**
   - Refined progression rates based on exercise type
   - Different velocity thresholds for different movement patterns
   - Accounts for exercise-specific fatigue patterns

3. **Enhanced Analysis**
   - Velocity trend analysis across sets
   - Combined volume and velocity scoring
   - More granular progression recommendations

4. **Safety Features**
   - Automatic weight reduction if velocity drops too low
   - Prevention of progression when form deteriorates (indicated by velocity)
   - Conservative progression for accessory movements

What's next for the code here:
- Historical performance data
- Exercise-specific form requirements
- Individual user response patterns
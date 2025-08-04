# Refactoring Plan for Workout Tracker

## Phase 1: Schema Migration

### 1. Database Structure Updates
- Modify `setup_db.py` to create new schema:
  - Add `workouts` table as parent container
  - Modify `exercises` to use single muscle_group
  - Update `sets` with new fields (effort_rating, weight_kg)
  - Add computed strain_score column
  - Implement all specified indexes

### 2. Data Model Updates (`snowball.py`)
- Modify `MuscleGroup` from array to single value
- Add `Workout` class as parent container
- Update `ExerciseSet`:
  ```python
  class ExerciseSet:
      id: UUID
      workout_exercise_id: UUID
      set_number: int
      reps: int  # Change from float to int (partial reps handled differently)
      weight_kg: float  # Convert from lbs
      effort_rating: int  # Replace velocity/difficulty metrics
      strain_score: float  # Computed property
  ```

### 3. Repository Layer Updates (`database.py`)
- Add new repositories:
  ```python
  class WorkoutRepository:
      - create(user_id, timestamp, notes)
      - get_by_user(user_id)
      - get_recent_workouts(user_id, limit)

  class WorkoutExerciseRepository:
      - create(workout_id, exercise_id, order)
      - get_by_workout(workout_id)

  class SetRepository:
      - create(workout_exercise_id, set_data)
      - get_by_workout_exercise(workout_exercise_id)
  ```

## Phase 2: Business Logic Updates

### 1. Scoring System (`workout_scorer.py`)
- Replace velocity-based scoring with effort rating system:
  - Remove velocity calculations
  - Apply whoop's 6-21 scale (the borg scale of effort) on a set-level where the score is applied properly to the set and achieves an effort score.
  - Use computed strain_score from database
  - Update recommendation logic based on effort ratings

### 2. Session Management
- Add workout session handling:
  ```python
  class WorkoutSession:
      - start_workout(user_id, notes)
      - add_exercise(exercise_id)
      - record_set(reps, weight_kg, effort)
      - complete_workout()
  ```

### 3. Unit Conversion
- Add weight conversion utilities:
  ```python
  def lbs_to_kg(weight_lbs: float) -> float
  def kg_to_lbs(weight_kg: float) -> float
  ```
- Update all weight handling to use kg internally

## Phase 3: UI Updates (`workout_game.py`)

### 1. Workflow Changes
- Add workout session initialization
- Update exercise selection to show current workout
- Modify set input:
  - Add effort rating input (1-10 scale)
  - Convert weight input to kg
  - Remove velocity simulation
  - Update feedback display

### 2. Display Updates
- Show workout summary after completion
- Display strain scores
- Add exercise order/progression
- Show WHOOP integration points

## Phase 4: WHOOP Integration

### 1. Data Structure Setup
- Implement remaining WHOOP tables:
  - recovery_logs
  - heart_rate_zones
  - strain_logs

### 2. Integration Points
- Add WHOOP data correlation:
  - Link workouts to strain logs
  - Track recovery scores
  - Monitor heart rate zones

## Implementation Order

1. Schema Updates
   - Update database schema
   - Create new repositories
   - Add data migration utilities

2. Core Logic
   - Update data models
   - Modify scoring system
   - Implement unit conversions

3. UI Layer
   - Update input handling
   - Modify display logic
   - Add new workflow steps

4. Testing
   - Update test cases
   - Add schema validation
   - Test data migration
   - Verify scoring changes

## Migration Strategy

1. Create new tables alongside existing ones
2. Add version flag to differentiate schema versions
3. Implement data migration utilities
4. Allow fallback to old schema during transition
5. Remove old schema after verification

## Compatibility Notes

- Store weights in kg but display in user's preferred unit
- Handle partial reps through notes rather than decimal reps
- Use effort rating (1-10) instead of velocity metrics
- Maintain backward compatibility during transition
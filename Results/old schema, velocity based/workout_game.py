from typing import List, Optional
import random
import uuid
from getpass import getpass
from database import Database, BaseRepository
from snowball import MuscleGroup, WhoopData, ExerciseSet
from workout_scorer import WorkoutScorer

class UserRepository(BaseRepository):
    def get_by_email(self, email: str) -> Optional[dict]:
        query = "SELECT * FROM users WHERE email = %s;"
        result = self._execute(query, (email,))
        return result[0] if result else None

    def create(self, email: str) -> dict:
        query = "INSERT INTO users (id, email) VALUES (%s, %s) RETURNING *;"
        result = self._execute(query, (uuid.uuid4(), email))
        return result[0] if result else None

class ExerciseRepository(BaseRepository):
    def get_all(self) -> List[dict]:
        return self._execute("SELECT * FROM exercises ORDER BY name;")

    def get_by_name(self, name: str) -> Optional[dict]:
        query = "SELECT * FROM exercises WHERE name = %s;"
        result = self._execute(query, (name,))
        return result[0] if result else None

class Session:
    def __init__(self):
        self.user: Optional[dict] = None
        self.db = Database.get_instance()
        self.user_repo = UserRepository()
    
    def login(self) -> bool:
        print("\n=== Login ===")
        email = input("Email: ").strip()
        
        user = self.user_repo.get_by_email(email)
        if not user:
            create = input("User not found. Create new account? (y/n): ").lower() == 'y'
            if create:
                user = self.user_repo.create(email)
            else:
                return False
        
        self.user = user
        return True

def print_menu(options: List[str]) -> None:
    print("\n=== Available Exercises ===")
    for idx, option in enumerate(options, 1):
        print(f"{idx}. {option}")
    print("0. Exit")

def get_muscle_group_for_exercise(exercise_name: str) -> List[MuscleGroup]:
    """Map exercise names to their primary muscle groups"""
    exercise_mapping = {
        "Bench Press": [MuscleGroup.CHEST],
        "Shoulder Press": [MuscleGroup.SHOULDERS],
        "Tricep Extension": [MuscleGroup.TRICEPS],
        "Bicep Curl": [MuscleGroup.BICEPS],
        "Lat Pulldown": [MuscleGroup.UPPER_BACK],
        "Deadlift": [MuscleGroup.LOWER_BACK],
        "Row": [MuscleGroup.MID_BACK],
        "Squat": [MuscleGroup.QUADS, MuscleGroup.HAMSTRINGS],
        "Leg Press": [MuscleGroup.QUADS],
        "Calf Raise": [MuscleGroup.CALVES]
    }
    return exercise_mapping.get(exercise_name, [MuscleGroup.CHEST])

def simulate_velocity(weight: float, reps: float) -> tuple[float, float]:
    """Simulate velocity data based on weight and reps"""
    # Base velocity decreases as weight increases and reps accumulate
    base_velocity = 1.0 - (weight/1000) - (reps/20)
    # Add some random variation
    avg_velocity = max(0.1, min(1.0, base_velocity + random.uniform(-0.1, 0.1)))
    peak_velocity = avg_velocity + random.uniform(0.05, 0.15)
    return avg_velocity, peak_velocity

def main():
    print("\n🏋️‍♂️ Welcome to the Workout Tracker! 🏋️‍♀️")
    print("TEST MODE: Using test user account")
    
    # Initialize session with test user
    session = Session()
    session.user = {
        'id': uuid.uuid4(),
        'email': 'test@example.com'
    }
    
    # Initialize scorer
    scorer = WorkoutScorer()
    
    # Start a new workout with simulated WHOOP data
    whoop_data = WhoopData.from_api_response({
        "score": {
            "strain": random.uniform(5.0, 15.0),
            "average_heart_rate": random.randint(80, 150),
            "max_heart_rate": random.randint(150, 180),
            "zone_durations": {}
        }
    })
    scorer.start_workout(session.user['id'], whoop_data)
    
    # Initialize database connection
    Database.get_instance().connect()
    
    # Get exercises from database
    exercise_repo = ExerciseRepository()
    exercises = exercise_repo.get_all()
    
    if not exercises:
        print("❌ No exercises found in database. Please run setup_db.py first.")
        return
    
    while True:
        print_menu([ex['name'] for ex in exercises])
        
        try:
            choice = input("\nSelect an exercise (0 to exit): ")
            if choice == "0":
                break
            
            exercise_idx = int(choice) - 1
            if exercise_idx < 0 or exercise_idx >= len(exercises):
                print("❌ Invalid choice. Please try again.")
                continue
            
            exercise = exercises[exercise_idx]
            muscle_groups = get_muscle_group_for_exercise(exercise['name'])
            
            # Start the exercise
            scorer.start_exercise(exercise['id'], muscle_groups)
            
            # Get weight and reps
            weight = float(input("\nEnter weight (in lbs): "))
            reps = float(input("Enter reps performed (use .1-.9 for partial reps): "))
            
            # Simulate velocity data
            avg_velocity, peak_velocity = simulate_velocity(weight, reps)
            
            # Get difficulty feedback
            difficulty = input("Was this set difficult? (y/n): ").lower() == 'y'
            
            # Record the set
            set_analysis = scorer.record_set(
                weight=weight,
                reps=reps,
                avg_velocity=avg_velocity,
                peak_velocity=peak_velocity,
                was_difficult=difficulty
            )
            
            # Complete the exercise to get full analysis
            exercise_summary = scorer.complete_exercise()
            
            # Display results
            print("\n=== Set Analysis ===")
            print(f"Weight: {weight} lbs")
            print(f"Reps: {reps}")
            if int(reps) != reps:
                partial = round((reps - int(reps)) * 10)
                print(f"⚠️ Partial Rep Detected: {int(reps)} full reps + {partial}/10 of last rep")
                print("Set marked as failed due to partial rep")
            print(f"Simulated Velocity: {avg_velocity:.2f} m/s")
            print(f"Recommendation: {set_analysis['recommendation']}")
            print(f"Score: {set_analysis['score']:.2f}")
            
            if "FAILED" in set_analysis['recommendation']:
                print("⚠️ Failed set detected - weight will be reduced")
            elif set_analysis['recommendation'] == "INCREASE WEIGHT SIGNIFICANTLY":
                print("💪 Great job! Time to go heavier!")
            elif set_analysis['recommendation'] == "INCREASE WEIGHT MODERATELY":
                print("👍 Good work! A small increase next time.")
            elif set_analysis['recommendation'] == "DECREASE WEIGHT":
                print("⚠️ Consider reducing the weight next time.")
            else:
                print("✅ Keep at this weight for now.")
                
        except ValueError as e:
            print(f"❌ Error: {e}")
            print("Please enter valid numbers for weight and reps.")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
        
        print("\n" + "="*40)
        
        again = input("\nTry another exercise? (y/n): ").lower()
        if again != 'y':
            break
    
    print("\n👋 Thanks for working out! See you next time! 💪")

if __name__ == "__main__":
    main()
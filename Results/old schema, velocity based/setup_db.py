import os
import sqlite3
import uuid

def setup_database():
    """Set up the database with all required tables and test data"""
    print("🔧 Setting up test database...")
    print("This will create all tables and insert test data.")
    
    # Create database directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    # Connect to SQLite database
    conn = sqlite3.connect('data/workout_tracker.db')
    conn.execute("PRAGMA foreign_keys = ON")
    
    try:
        cur = conn.cursor()
        
        # Create tables
        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS exercises (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            muscle_groups TEXT NOT NULL,
            movement_category TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS workout_exercises (
            id TEXT PRIMARY KEY,
            user_id TEXT REFERENCES users(id) ON DELETE CASCADE,
            exercise_id TEXT REFERENCES exercises(id) ON DELETE CASCADE,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_score FLOAT DEFAULT 0.0
        )
        """)
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS sets (
            id TEXT PRIMARY KEY,
            workout_exercise_id TEXT REFERENCES workout_exercises(id) ON DELETE CASCADE,
            set_number INTEGER NOT NULL,
            weight FLOAT NOT NULL,
            reps FLOAT NOT NULL,
            avg_velocity FLOAT,
            peak_velocity FLOAT,
            was_difficult BOOLEAN,
            failed BOOLEAN DEFAULT FALSE,
            UNIQUE(workout_exercise_id, set_number)
        )
        """)
        
        # Insert test user
        cur.execute("""
        INSERT OR IGNORE INTO users (id, email)
        VALUES (?, ?)
        """, (str(uuid.uuid4()), 'test@example.com'))
        
        # Insert sample exercises
        exercises = [
            ("Bench Press", '["CHEST"]', "UPPER"),
            ("Shoulder Press", '["SHOULDERS"]', "UPPER"),
            ("Tricep Extension", '["TRICEPS"]', "ACCESSORY"),
            ("Bicep Curl", '["BICEPS"]', "ACCESSORY"),
            ("Lat Pulldown", '["UPPER_BACK"]', "UPPER"),
            ("Deadlift", '["LOWER_BACK"]', "LOWER"),
            ("Row", '["MID_BACK"]', "UPPER"),
            ("Squat", '["QUADS", "HAMSTRINGS"]', "LOWER"),
            ("Leg Press", '["QUADS"]', "LOWER"),
            ("Calf Raise", '["CALVES"]', "ACCESSORY")
        ]
        
        for name, muscles, category in exercises:
            cur.execute("""
                INSERT OR IGNORE INTO exercises (id, name, muscle_groups, movement_category)
                VALUES (?, ?, ?, ?)
            """, (str(uuid.uuid4()), name, muscles, category))
        
        conn.commit()
        print("✅ Database setup complete!")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error setting up database: {e}")
        raise
    finally:
        conn.close()

def run_test_cases():
    """Run a series of test cases"""
    print("\n🧪 Running test cases...")
    
    # Test Case 1: Normal Set
    print("\nTest Case 1: Normal Set")
    print("- Exercise: Bench Press")
    print("- Weight: 225 lbs")
    print("- Reps: 8")
    print("Expected: Should record as successful set")
    
    # Test Case 2: Partial Rep
    print("\nTest Case 2: Partial Rep")
    print("- Exercise: Lat Pulldown")
    print("- Weight: 160 lbs")
    print("- Reps: 7.7")
    print("Expected: Should detect partial rep and mark as failed")
    
    # Test Case 3: Multiple Exercise Session
    print("\nTest Case 3: Full Session")
    print("- Multiple exercises")
    print("- Mix of normal and partial reps")
    print("Expected: Should track all sets and provide summary")
    
    print("\n✨ Test cases ready! Run workout_game.py to execute them.")

if __name__ == "__main__":
    setup_database()
    run_test_cases()
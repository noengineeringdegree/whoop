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
        
        # Create tables in order of dependencies
        print("\nCreating tables...")
        
        # Users table
        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT NOT NULL UNIQUE,
            dob DATE,
            gender TEXT,
            height_cm INTEGER,
            weight_kg FLOAT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        print("✓ Users table created")
        
        # WHOOP Integration Tables
        cur.execute("""
        CREATE TABLE IF NOT EXISTS strain_logs (
            id TEXT PRIMARY KEY,
            user_id TEXT REFERENCES users(id) ON DELETE CASCADE,
            date DATE NOT NULL,
            strain_score FLOAT NOT NULL,
            avg_hr INTEGER,
            max_hr INTEGER,
            kilojoules FLOAT,
            activity_type TEXT,
            start_time TIMESTAMP,
            end_time TIMESTAMP
        )
        """)
        print("✓ Strain logs table created")
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS heart_rate_zones (
            id TEXT PRIMARY KEY,
            strain_id TEXT REFERENCES strain_logs(id) ON DELETE CASCADE,
            zone_1 FLOAT DEFAULT 0.0,
            zone_2 FLOAT DEFAULT 0.0,
            zone_3 FLOAT DEFAULT 0.0,
            zone_4 FLOAT DEFAULT 0.0,
            zone_5 FLOAT DEFAULT 0.0
        )
        """)
        print("✓ Heart rate zones table created")
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS recovery_logs (
            id TEXT PRIMARY KEY,
            user_id TEXT REFERENCES users(id) ON DELETE CASCADE,
            date DATE NOT NULL,
            recovery_score INTEGER,
            hrv_ms FLOAT,
            rhr_bpm FLOAT,
            skin_temp_dev FLOAT
        )
        """)
        print("✓ Recovery logs table created")
        
        # Workout Tables
        cur.execute("""
        CREATE TABLE IF NOT EXISTS workouts (
            id TEXT PRIMARY KEY,
            user_id TEXT REFERENCES users(id) ON DELETE CASCADE,
            timestamp TIMESTAMP NOT NULL,
            notes TEXT
        )
        """)
        print("✓ Workouts table created")
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS exercises (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            muscle_group TEXT NOT NULL
        )
        """)
        print("✓ Exercises table created")
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS workout_exercises (
            id TEXT PRIMARY KEY,
            workout_id TEXT REFERENCES workouts(id) ON DELETE CASCADE,
            exercise_id TEXT REFERENCES exercises(id),
            "order" INTEGER
        )
        """)
        print("✓ Workout exercises table created")
        
        cur.execute("""
        CREATE TABLE IF NOT EXISTS sets (
            id TEXT PRIMARY KEY,
            workout_exercise_id TEXT REFERENCES workout_exercises(id) ON DELETE CASCADE,
            set_number INTEGER NOT NULL,
            reps INTEGER NOT NULL,
            weight_kg FLOAT NOT NULL,
            effort_rating INTEGER NOT NULL,
            strain_score FLOAT GENERATED ALWAYS AS (reps * effort_rating) STORED,
            UNIQUE(workout_exercise_id, set_number)
        )
        """)
        print("✓ Sets table created")
        
        # Create indexes
        print("\nCreating indexes...")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_strain_user_date ON strain_logs(user_id, date)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_recovery_user_date ON recovery_logs(user_id, date)")
        print("✓ Indexes created")
        
        # Insert test user
        print("\nCreating test data...")
        test_user_id = str(uuid.uuid4())
        cur.execute("""
        INSERT OR IGNORE INTO users (id, email)
        VALUES (?, ?)
        """, (test_user_id, 'test@example.com'))
        
        # Insert sample exercises with single muscle groups
        exercises = [
            ("Bench Press", "CHEST"),
            ("Shoulder Press", "SHOULDERS"),
            ("Tricep Extension", "TRICEPS"),
            ("Bicep Curl", "BICEPS"),
            ("Lat Pulldown", "UPPER_BACK"),
            ("Deadlift", "LOWER_BACK"),
            ("Row", "MID_BACK"),
            ("Squat", "QUADS"),
            ("Leg Press", "QUADS"),
            ("Calf Raise", "CALVES")
        ]
        
        for name, muscle_group in exercises:
            cur.execute("""
                INSERT OR IGNORE INTO exercises (id, name, muscle_group)
                VALUES (?, ?, ?)
            """, (str(uuid.uuid4()), name, muscle_group))
        print("✓ Sample exercises created")
        
        conn.commit()
        print("\n✅ Database setup complete!")
        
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
    print("- Weight: 100 kg")
    print("- Reps: 8")
    print("- Effort: 8/10")
    print("Expected: Should record set with strain score of 64")
    
    # Test Case 2: High Effort Set
    print("\nTest Case 2: High Effort Set")
    print("- Exercise: Squat")
    print("- Weight: 120 kg")
    print("- Reps: 5")
    print("- Effort: 10/10")
    print("Expected: Should record set with strain score of 50")
    
    print("\n✨ Test cases ready! Run workout_game.py to execute them.")

if __name__ == "__main__":
    setup_database()
    run_test_cases()
Current Implementation Phase:

### 2. Core Functionality
- Modify `ExerciseSet` for database integration
- Update scoring system for persistence
- Add transaction support

Next up: 

UI Implementation.

This document outlines the technical architecture, design preferences, and system flow for a hypertrophy-focused training app that integrates WHOOP data and custom workout tracking.

---

## 1. 📱 Frontend

- **Framework**: Flutter  
- **Platform**: iOS MVP  
- **Primary Functions**:
  - Log workouts with sets, reps, weight, effort
  - Calculate and display per-set strain (reps × effort)
  - Use reusable split templates (Push/Pull/Legs, etc.)
  - Export logged data to CSV (iOS Files app)

---

## 2. 💽 Storage

- **Device-Level**:
  - **CSV Export** to iPhone local storage
  - Fields include:
    - `user_id`, `timestamp`
    - Exercises, sets, reps, weights, effort, strain

- **Laptop-Level**:
  - Imported into a **local SQLite database**
  - Schema includes:
    - `users`, `workouts`, `exercises`, `sets`, `strain_logs`, `recovery_logs`, `heart_rate_zones`
  - Supports analytics, comparisons, and iteration

---

## 3. 🧠 Backend (Future Phase)

- **Not yet implemented**, but potential components:
  - Python (Flask / FastAPI) or Node.js for API service
  - WHOOP OAuth 2.0 token authentication
  - Ingestion of WHOOP strain and recovery data
  - Potential sync layer to Firebase, Supabase, or AWS for backups or cloud dashboards

---

## 4. 📊 Analytics Engine

- **Local analysis using SQLite queries**
- Joins:
  - In-gym strain (`sets.strain_score`)
  - WHOOP cardiovascular strain (`strain_logs`)
  - Recovery readiness (`recovery_logs`)
- Future logic:
  - Determine recovery-based training adaptations
  - Track volume and strain over time by muscle group

---

## 5. 🖌️ UI Design Preferences

| Feature                              | Preference / Notes                                                   |
|--------------------------------------|----------------------------------------------------------------------|
| Workout Logging                      | Quick, clean entry for sets, reps, weight, effort                    |
| Set Strain Feedback                  | Auto-calculate and display `strain_score` = reps × effort            |
| Reusable Workout Splits              | Save/load structured routines (e.g., "Push A", "Quads Day")          |
| CSV Export                           | Manual or auto-export to Files app                                   |
| Offline-First Architecture           | No backend dependency for initial logging and tracking               |
| WHOOP Integration                    | Align on `user_id`, `date`, or `timestamp` between logs and workouts |
| Dashboard (Future)                   | Show historical trends in total strain, volume, recovery, muscle group fatigue |

---

## ✅ Next Steps (Optional)

- [ ] Map UI screens to DB actions (e.g., "Add Set" → insert into `sets`)
- [ ] Create technical implementation plan / project phases
- [ ] Draft Figma or Flutter wireframes
- [ ] Write test scripts for data sync and strain calculation
- [ ] Add analytics views for strain + recovery trend analysis


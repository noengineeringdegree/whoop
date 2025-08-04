# Technical Questions for Effort Scoring System

1. **Volume and Exercise Type Scoring**

Aggregate Answer: Good would the subset of all values that does not trigger any of the logic in snowball to be "too heavy" "too light". Any value that falls out of that subset should immediately trigger logic to recommend to the end user a better or compliant exercise. The user will then retain the ability to accept or reject that recommendation (Rep and Weight). This should not be necessarily specific to certain exercises until we have asked you to research more into this. 

If you have areas of the code that you can intentionally avoid scoring multipliers for specific exercises, then great. We will be basing our scoring off of "how much more or less of "last exercise" is like this current set the user just entered. if its that much or too much aka TOO HEAVY or STRENUOUS, tell them to do less. If its TOO LIGHT or NOT CHALLENGING, tell them to do more.

2. **Velocity Integration**
   - Higher velocity indicates relative ease of moving the weight. In general, if I can move X weight that much faster this time than the last time, then im doing it more smoothly and not as challenged.
   - Throughout the overall course of a workout (which is a list of exercises), the human body is depleted of energy so velocity understandably debuffs as the workout continues.
   - UNSURE FOR NOW. PLACEHOLDER please reference @summary.md
   - We should create global variables that can be explicitly called out or tweaked when it comes to weighing velocity more or less based on how early late into na exercise we are.

3. **Strain Calculation**
   - I would like to use the strain value in the public WHOOP api where we can assume a user/password global variable by me can be entered for you to use it properly. For now, I have this strain value as part of several JSON payloads you can receive when you hit the API. Heres an example POST:
   {
  "id": "ecfc6a15-4661-442f-a9a4-f160dd7afae8",
  "v1_id": 1043,
  "user_id": 9012,
  "created_at": "2022-04-24T11:25:44.774Z",
  "updated_at": "2022-04-24T14:25:44.774Z",
  "start": "2022-04-24T02:25:44.774Z",
  "end": "2022-04-24T10:25:44.774Z",
  "timezone_offset": "-05:00",
  "sport_name": "running",
  "score_state": "SCORED",
  "score": {
    "strain": 8.2463,
    "average_heart_rate": 123,
    "max_heart_rate": 146,
    "kilojoule": 1569.34033203125,
    "percent_recorded": 100,
    "distance_meter": 1772.77035916,
    "altitude_gain_meter": 46.64384460449,
    "altitude_change_meter": -0.781372010707855,
    "zone_durations": {
      "zone_zero_milli": 300000,
      "zone_one_milli": 600000,
      "zone_two_milli": 900000,
      "zone_three_milli": 900000,
      "zone_four_milli": 600000,
      "zone_five_milli": 300000
    }
  },
  "sport_id": 1
}


   - Please ask me for more POSTs or what this API data corresponds to. I dont fully know it but I can work with you on what it may mean.

4. **Set Quality Metrics**
   - A simple "Thumbs Up/Thumbs Down" from the end user that asks "Was that difficult enough?" each time you get an indication that a given set (locked in at X weight and Y reps) is done.

5. **Scoring Bounds**
   - What should be the minimum and maximum possible scores for a single set?
   Maximum would be very last SetxRep combination that does not trigger the "Too Heavy" delineation logic. Minimum would be the very first SetxRep combination that does not trigger the "too light" delineation logic.
   - What score range indicates "increase weight next time"? See @snowball.
   - What score range indicates "decrease weight next time"? See @snowball

6. **Implementation Details**
   - Should scores be calculated in real-time or post-workout?
   Real-time and post as a summary
   - How should we handle failed sets in scoring?
   For now, mark a set as FAIL as an imaginary button a user can put on screen
   - Should we track separate scores for different muscle groups?
   yes, you should imagine MuscleGroups = chest, shoulders, arms(triceps), arms(biceps), arms(shoulders), back(upper), back(lower), back(mid), legs(quads), legs(hams), legs(calves) each have their own score we'd be curious to track to know if someone's specific muscle group is lagging or not.
   - How should we aggregate individual set scores into a workout score?
   we should use an Effort Metric that is scaled further by Strain in some small part AKA

   (Assuming Set is Valid based off existing logic in @snowball.md), then
   - On a given exercise (which is associated with a specific muscle group)
   - On a given set of a given weight in the above-mentioned exercise
   - Take the Reps and the Weight to get S&R 
   Then take the S*R and multiply it by a scaled version of Strain provided by the WHOOP API where we use Strain as a 15* multiplier upon S&R to get a scored S&R

   The exercise, consisting of X sets which is a list of scored S&R's) will be summed into one "Exercise Score". This will be associated with a specific muscle group.

   On a given workout, all of these exercise scores will be summed and associated with that workout of the day. Then, you cna imagine where a past day the same workout and scoring and tracking took place could be compared head to head with a current workout with same scoring and tracking but different inputs.

Please provide your thoughts on these questions to help design a scoring system that accurately reflects your experience and goals.
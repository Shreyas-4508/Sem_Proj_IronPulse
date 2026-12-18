"""Extra movements. Positive counts mean reps, negative counts mean timed seconds."""
MOVES = """
Arm Circles|warmup|0|none|-40|Make small circles, then change direction halfway.
Heel Digs|warmup|0|none|-45|Tap alternate heels in front while swinging your arms gently.
Side Steps|warmup|0|none|-60|Step to the side and bring the trailing foot in. Alternate directions.
Shoulder Rolls|warmup|0|none|-30|Roll both shoulders slowly back and down.
Wall Push-up|chest|0|none|10|Stand facing a wall. Bend elbows to bring your chest closer and press away.
Push-up|chest|1|none|8|Keep your trunk aligned. Lower your chest under control and press back up.
Close-grip Push-up|arms|2|none|8|Place hands under shoulders, keep elbows close and press up as one unit.
Dumbbell Floor Press|chest|1|dumbbells|10|Lie on your back, elbows on floor. Press weights up and lower slowly.
Wall Sit|legs|0|none|-25|Rest your back on a wall. Slide down slightly and hold with feet flat.
Standing Calf Raise|legs|0|none|15|Rise onto both toes and lower slowly, using a wall for balance.
Lateral Lunge|legs|1|none|10|Step wide, bend one knee and push back. Alternate sides.
Split Squat|legs|1|none|10|Use a staggered stance and lower the back knee. Switch halfway.
Goblet Squat|legs|1|dumbbells|10|Hold one weight near your chest, sit back, then rise steadily.
Single-leg Sit to Stand|legs|2|bench_or_chair|8|Use a sturdy chair. Rise on one foot and sit slowly. Change sides halfway.
Clamshell|glutes|0|none|16|Lie on one side with knees bent. Open the upper knee, feet together. Switch halfway.
Standing Hip Extension|glutes|0|none|12|Hold a wall and move one straight leg back without arching. Switch halfway.
Single-leg Bridge|glutes|1|none|12|Lie on your back. Lift hips with one foot grounded. Switch halfway.
Hip Hinge|glutes|0|none|12|Bend the knees slightly and push hips back with a long spine. Return upright.
Bird Dog|core|0|none|10|From hands and knees, reach opposite arm and leg out. Alternate sides.
Heel Taps|core|0|none|12|Lie on your back with knees raised. Lower one heel at a time to tap the floor.
Side Plank|core|1|none|-30|Place elbow under shoulder and lift hips. Change sides halfway.
Shoulder Taps|core|1|none|12|From high plank tap the opposite shoulder and keep hips level.
Hollow Hold|core|2|none|-20|Lie on your back, brace and raise shoulders and feet while keeping your back grounded.
Prone W Raise|back|0|none|10|Lie face down with elbows bent. Draw shoulder blades together and gently lift arms.
Reverse Snow Angel|back|0|none|10|Lie face down, neck neutral. Sweep arms toward your sides and back.
Band Pull Apart|back|0|resistance_bands|12|Hold a light band at chest level. Open arms slowly and return.
Dumbbell Reverse Fly|back|1|dumbbells|10|Hinge at the hips, open arms out to the sides and lower slowly.
Wall Slide|shoulders|0|none|10|Stand against a wall. Slide arms upward within a comfortable range.
Dumbbell Lateral Raise|shoulders|1|dumbbells|10|Raise light weights to shoulder level with soft elbows and lower.
Pike Push-up|shoulders|2|none|6|Form an inverted V. Bend elbows and press back up without loading the neck.
Hammer Curl|arms|0|dumbbells|10|Keep palms inward and elbows still as you bend and straighten arms.
Band Curl|arms|0|resistance_bands|12|Stand on the middle of a band. Keep elbows close and curl both ends.
Step Jack|full_body|0|none|-45|Step one foot out and lift arms. Return to centre and switch feet.
Shadow Boxing|full_body|0|none|-45|Stand with soft knees and alternate gentle forward punches without locking elbows.
Mountain Climber|full_body|1|none|-30|In a high plank, alternate bringing one knee toward the chest.
Squat to Reach|full_body|0|none|10|Lower into a comfortable squat, stand and reach overhead.
Slow Burpee|full_body|2|none|6|Squat, place hands down, step back to plank, then step in and stand.
Calf Stretch|cooldown|0|none|-40|Face a wall with one foot back. Keep back heel grounded and switch halfway.
Seated Breathing|cooldown|0|none|-60|Sit comfortably, relax your shoulders and breathe slowly.
Chest Opener|cooldown|0|none|-30|Stand tall and gently draw shoulders back as you breathe.
"""


def extra_exercises():
    for row in MOVES.strip().splitlines():
        name, group, rank, gear, count, cue = row.split("|")
        count = int(count)
        yield dict(name=name, category=group, primary_muscle_group=group,
                   difficulty=("beginner", "intermediate", "advanced")[int(rank)],
                   required_equipment=gear, description=cue, instructions=cue,
                   exercise_type="timed" if count < 0 else "reps",
                   default_sets=1 if count < 0 else 3, default_rest_seconds=45,
                   default_duration_seconds=-count if count < 0 else None,
                   default_reps=count if count > 0 else None)

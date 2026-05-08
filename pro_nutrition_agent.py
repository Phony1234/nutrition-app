from flask import Flask, request, render_template_string
import sqlite3

app = Flask(__name__)
from flask import Flask, request, render_template_string
import sqlite3

app = Flask(__name__)

def save_report(name, age, gender, weight, height, bmi, bodyfat, calories):
    conn = sqlite3.connect("nutrition_reports.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO reports (
        name, age, gender, weight, height,
        bmi, bodyfat, calories
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name, age, gender, weight, height,
        bmi, bodyfat, calories
    ))

    conn.commit()
    conn.close()


# ------------------------------
# CALCULATION FUNCTIONS
# ------------------------------
# -----------------------------
# CALCULATION FUNCTIONS
# -----------------------------

def calculate_bmi(weight, height_cm):
    height_m = height_cm / 100
    return round(weight / (height_m ** 2), 1)

def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Healthy weight"
    elif bmi < 30:
        return "Overweight"
    return "Obese range"

def calculate_body_fat(bmi, age, gender):
    if gender == "Male":
        return round((1.20 * bmi) + (0.23 * age) - 16.2, 1)
    return round((1.20 * bmi) + (0.23 * age) - 5.4, 1)

def calculate_bmr(weight, height_cm, age, gender):
    if gender == "Male":
        return round((10 * weight) + (6.25 * height_cm) - (5 * age) + 5)
    return round((10 * weight) + (6.25 * height_cm) - (5 * age) - 161)

def activity_multiplier(activity):
    return {
        "Very Low": 1.2,
        "Low": 1.35,
        "Moderate": 1.55,
        "High": 1.75,
        "Very High": 1.9
    }.get(activity, 1.2)

# -----------------------------
# PROBLEM DIAGNOSIS ENGINE
# -----------------------------

def diagnose_problems(data, bmi, body_fat):
    problems = []

    if data["body_type"] == "Skinny Fat":
        problems.append({
            "name": "Skinny Fat Body",
            "root": "Low muscle mass, low protein, poor training stimulus, sedentary lifestyle.",
            "solution": "Body recomposition: high protein, moderate calories, resistance training, walking, better sleep.",
            "avoid": "Avoid crash dieting and excessive cardio."
        })

    if data["fat_distribution"] == "Belly Fat":
        problems.append({
            "name": "Belly Fat / Visceral Fat Risk",
            "root": "Possible insulin resistance, high stress, poor sleep, alcohol/sugar intake, low activity.",
            "solution": "Calorie deficit, high fibre, protein prioritisation, walking after meals, reduced processed foods.",
            "avoid": "Avoid sugary drinks, alcohol excess, and long sedentary periods."
        })

    if bmi >= 30:
        problems.append({
            "name": "Obesity Pattern",
            "root": "Chronic calorie surplus, low satiety, emotional eating, low movement, possible hormonal/medical factors.",
            "solution": "Behaviour correction first, sustainable calorie deficit, gradual activity increase, long-term maintenance system.",
            "avoid": "Avoid extreme starvation diets."
        })

    if bmi < 18.5 or data["goal"] == "Weight Gain":
        problems.append({
            "name": "Underweight / Very Skinny Pattern",
            "root": "Low calorie intake, low appetite, anxiety, poor digestion, poor meal timing.",
            "solution": "Increase calorie density, meal frequency, liquid calories, protein, and strength training.",
            "avoid": "Avoid excessive cardio."
        })

    if data["muscle_level"] == "Low":
        problems.append({
            "name": "Muscle Loss / Low Muscle Mass",
            "root": "Low protein, no resistance training, crash dieting, aging, poor recovery.",
            "solution": "Protein 1.6–2.2g/kg, progressive strength training, hydration, sleep, recovery support.",
            "avoid": "Avoid very low-calorie diets without training."
        })

    if data["stress"] == "High":
        problems.append({
            "name": "High Stress / High Cortisol Pattern",
            "root": "Overwork, emotional stress, poor sleep, overtraining, nervous system overload.",
            "solution": "Stable meals, magnesium-rich foods, balanced carbs, sunlight, sleep routine, stress management.",
            "avoid": "Avoid excessive high-intensity workouts."
        })

    if data["insulin_signs"] == "Yes":
        problems.append({
            "name": "Insulin Resistance Signs",
            "root": "Belly fat, sugar cravings, energy crashes, sleepiness after meals, poor glucose control.",
            "solution": "High protein, high fibre, controlled carbs, lower sugary foods, walking after meals.",
            "avoid": "Avoid refined sugars and frequent snacking."
        })

    if data["medical"] == "Diabetes":
        problems.append({
            "name": "Diabetes Nutrition Focus",
            "root": "Blood-glucose instability and insulin-control issues.",
            "solution": "Balanced meals with protein, fibre, controlled carbs, consistent meal timing.",
            "avoid": "Avoid sugary drinks, refined sugars, and extreme starvation."
        })

    if data["medical"] == "High BP":
        problems.append({
            "name": "High Blood Pressure Pattern",
            "root": "Obesity, sodium imbalance, stress, low potassium, inactivity.",
            "solution": "Increase potassium-rich foods, hydration, walking, reduce ultra-processed foods.",
            "avoid": "Avoid excess sodium and highly processed meals."
        })

    if data["medical"] == "Fatty Liver":
        problems.append({
            "name": "Fatty Liver Risk",
            "root": "Alcohol, obesity, excess sugar, insulin resistance.",
            "solution": "Weight loss, lower sugar, less processed food, high protein, daily movement.",
            "avoid": "Avoid alcohol excess and sugary drinks."
        })

    if data["hormonal_signs"] == "Low Testosterone Signs":
        problems.append({
            "name": "Low Testosterone Pattern",
            "root": "Poor sleep, obesity, low healthy fats, chronic stress, inactivity.",
            "solution": "Improve sleep, resistance training, healthy fats, vitamin D, zinc, reduce alcohol/stress.",
            "avoid": "Avoid chronic sleep deprivation and alcohol excess."
        })

    if data["digestion"] != "Normal":
        problems.append({
            "name": "Poor Digestion / Bloating",
            "root": "Food intolerance, stress, poor gut health, low hydration, eating too fast.",
            "solution": "Hydration, slow fibre increase, chewing properly, probiotics, remove triggers one by one.",
            "avoid": "Avoid adding too much fibre suddenly."
        })

    if data["emotional_eating"] == "Often":
        problems.append({
            "name": "Emotional Eating",
            "root": "Food used for emotional regulation, stress, dopamine reward loops.",
            "solution": "Awareness, structured meals, stress management, higher satiety meals.",
            "avoid": "Avoid extreme restriction because it can worsen binges."
        })

    if data["binge_eating"] == "Yes":
        problems.append({
            "name": "Binge Eating Pattern",
            "root": "Severe dieting, emotional suppression, dopamine seeking, irregular eating.",
            "solution": "Normalize eating first, regular meals, protein, fibre, satiety, reduce food guilt.",
            "avoid": "Avoid good-food vs bad-food mindset."
        })

    if data["food_addiction"] == "High":
        problems.append({
            "name": "Food Addiction / Hyper-palatable Foods",
            "root": "High exposure to sugar, ultra-processed snacks, dopamine-driven eating.",
            "solution": "Reduce exposure, environment control, increase whole foods and protein.",
            "avoid": "Avoid keeping trigger foods easily available."
        })

    if data["energy"] == "Low":
        problems.append({
            "name": "Low Energy / Chronic Fatigue",
            "root": "Poor sleep, under-eating, low iron/B12/vitamin D, stress, thyroid possibility.",
            "solution": "Check sleep, hydration, protein, calories, micronutrients; consider GP blood tests if persistent.",
            "avoid": "Avoid aggressive calorie cutting."
        })

    if float(data["sleep"]) < 6:
        problems.append({
            "name": "Poor Sleep Pattern",
            "root": "Irregular schedule, stress, caffeine timing, poor recovery.",
            "solution": "Consistent sleep routine, morning light, reduce caffeine late day, magnesium-rich foods.",
            "avoid": "Avoid screen/caffeine close to bedtime."
        })

    if data["hair_fall"] == "Yes":
        problems.append({
            "name": "Hair Fall Nutrition Risk",
            "root": "Possible low protein, iron, zinc, stress, crash dieting.",
            "solution": "Improve protein, iron/zinc foods, avoid crash diets, manage stress; consider blood tests.",
            "avoid": "Avoid severe calorie restriction."
        })

    if data["skin_issues"] == "Yes":
        problems.append({
            "name": "Acne / Skin Issue Pattern",
            "root": "Possible high sugar, dairy sensitivity, inflammation, poor sleep, stress.",
            "solution": "Reduce inflammation load, improve sleep, reduce sugar, monitor dairy sensitivity.",
            "avoid": "Avoid high-sugar processed foods."
        })

    if data["gym_not_losing"] == "Yes":
        problems.append({
            "name": "Gym Person Not Losing Fat",
            "root": "Underestimating calories, liquid calories, low NEAT, poor sleep, stress.",
            "solution": "Track accurately, increase NEAT, improve sleep, manage calories.",
            "avoid": "Avoid relying only on gym sessions."
        })

    if data["plateau"] == "Yes":
        problems.append({
            "name": "Weight Loss Plateau",
            "root": "Metabolic adaptation, reduced movement, hidden calories, poor adherence.",
            "solution": "Adjust calories, increase steps, use diet break if needed, improve tracking.",
            "avoid": "Avoid panic-cutting too aggressively."
        })

    if data["hunger"] == "High":
        problems.append({
            "name": "Constant Hunger",
            "root": "Low protein, low fibre, poor sleep, emotional eating, calorie deficit too aggressive.",
            "solution": "Increase satiety foods, protein, fibre, water, meal volume.",
            "avoid": "Avoid liquid calories and low-volume meals."
        })

    if data["cravings"] == "High":
        problems.append({
            "name": "Extreme Cravings",
            "root": "Poor sleep, stress, restriction, unstable blood sugar.",
            "solution": "Stabilize meals, protein breakfast, balanced carbs, stress control.",
            "avoid": "Avoid skipping meals."
        })

    if data["athlete"] == "Yes":
        problems.append({
            "name": "Athlete Performance Nutrition",
            "root": "Low glycogen, poor hydration, electrolyte imbalance, poor recovery timing.",
            "solution": "Sport-specific carbs, hydration, electrolytes, protein timing, recovery meals.",
            "avoid": "Avoid under-fuelling training."
        })

    if data["recovery"] == "Poor":
        problems.append({
            "name": "Bad Recovery",
            "root": "Low sleep, low protein, dehydration, overtraining, insufficient calories.",
            "solution": "Increase sleep, protein, hydration, rest days, recovery nutrition.",
            "avoid": "Avoid training hard every day without recovery."
        })

    if not problems:
        problems.append({
            "name": "General Health Optimisation",
            "root": "No major red flags detected.",
            "solution": "Maintain balanced calories, protein, sleep, hydration, movement, and consistency.",
            "avoid": "Avoid unnecessary extreme diets."
        })

    return problems

def create_plan(data):
    bmi = calculate_bmi(data["weight"], data["height"])
    body_fat = calculate_body_fat(bmi, data["age"], data["gender"])
    bmr = calculate_bmr(data["weight"], data["height"], data["age"], data["gender"])
    tdee = round(bmr * activity_multiplier(data["activity"]))

    if data["goal"] == "Fat Loss":
        calories = max(1200, tdee - 400)
    elif data["goal"] in ["Muscle Gain", "Weight Gain"]:
        calories = tdee + 300
    else:
        calories = tdee
    save_report(     
    data["name"],
    data["age"],
    data["gender"],
    data["weight"],
    data["height"],
    bmi,
    body_fat,
    calories
    )
    protein = round(data["weight"] * 1.6)
    water = round(data["weight"] * 0.035, 1)

    if data["food_type"] == "Vegetarian":
        breakfast = "Oats / Greek yogurt / paneer / tofu + fruit."
        lunch = "Rice/roti + dal/chickpeas/paneer/tofu + vegetables + curd."
        snack = "Fruit + nuts / Greek yogurt / roasted chana / smoothie."
        dinner = "Soup/salad + paneer/tofu/dal + small carb portion if needed."
    else:
        breakfast = "Eggs / Greek yogurt / oats / protein smoothie + fruit."
        lunch = "Rice/roti + chicken/fish/eggs + vegetables + curd."
        snack = "Fruit + nuts / Greek yogurt / boiled eggs / smoothie."
        dinner = "Chicken/fish/eggs + soup/salad + small carb portion if needed."

    problems = diagnose_problems(data, bmi, body_fat)

    return {
        "bmi": bmi,
        "bmi_category": bmi_category(bmi),
        "body_fat": body_fat,
        "bmr": bmr,
        "tdee": tdee,
        "calories": calories,
        "protein": protein,
        "water": water,
        "breakfast": breakfast,
        "lunch": lunch,
        "snack": snack,
        "dinner": dinner,
        "problems": problems
    }

CSS = """
<style>
body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: linear-gradient(135deg, #e8fff0, #eef4ff);
    padding: 30px;
}
.container {
    max-width: 1200px;
    margin: auto;
}
.hero {
    text-align: center;
    margin-bottom: 25px;
}
.hero h1 {
    font-size: 42px;
    margin-bottom: 8px;
}
.hero p {
    font-size: 18px;
    color: #444;
}
.box {
    background: white;
    padding: 30px;
    border-radius: 25px;
    box-shadow: 0 15px 35px rgba(0,0,0,0.15);
}
.section-title {
    margin-top: 28px;
    padding: 12px;
    background: #e8f5e9;
    border-radius: 12px;
    font-size: 21px;
    font-weight: bold;
}
.form-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px;
}
.field label {
    display: block;
    font-weight: bold;
    margin-bottom: 8px;
}
input, select {
    width: 100%;
    padding: 14px;
    font-size: 16px;
    border-radius: 12px;
    border: 1px solid #ccc;
}
button, .btn {
    display: block;
    width: 100%;
    padding: 16px;
    margin-top: 25px;
    background: linear-gradient(135deg, #111, #2e7d32);
    color: white;
    border: none;
    border-radius: 15px;
    font-size: 18px;
    text-align: center;
    text-decoration: none;
    cursor: pointer;
}
.stats {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 15px;
}
.card {
    background: #f1fff4;
    padding: 20px;
    border-radius: 18px;
    text-align: center;
}
.card b {
    font-size: 26px;
}
.report-section {
    background: #f8f9ff;
    padding: 20px;
    border-radius: 18px;
    margin-top: 20px;
}
.warning {
    background: #fff4e5;
    padding: 20px;
    border-radius: 18px;
    margin-top: 20px;
}
.problem {
    background: #ffffff;
    border-left: 6px solid #2e7d32;
    padding: 18px;
    border-radius: 14px;
    margin-top: 15px;
    box-shadow: 0 5px 15px rgba(0,0,0,0.08);
}
@media (max-width: 750px) {
    .form-grid, .stats {
        grid-template-columns: 1fr;
    }
    .hero h1 {
        font-size: 30px;
    }
}
</style>
"""

@app.route("/")
def form_page():
    return render_template_string(f"""
    <html>
    <head>
        <title>Pro Nutritionist Solution Agent</title>
        {CSS}
    </head>
    <body>
        <div class="container">
            <div class="hero">
                <h1>🧠 Pro Nutritionist Solution Agent</h1>
                <p>Problem → root cause → system → solution → monitoring</p>
            </div>

            <div class="box">
                <form method="POST" action="/result">

                    <div class="section-title">1. Body Information</div>
                    <div class="form-grid">
                        <div class="field"><label>Full Name</label><input name="name" required></div>
                        <div class="field"><label>Age</label><input type="number" name="age" required></div>
                        <div class="field"><label>Gender</label><select name="gender"><option>Female</option><option>Male</option></select></div>
                        <div class="field"><label>Height in CM</label><input type="number" step="0.1" name="height" required></div>
                        <div class="field"><label>Current Weight in KG</label><input type="number" step="0.1" name="weight" required></div>
                        <div class="field"><label>Target Weight in KG</label><input type="number" step="0.1" name="target_weight" required></div>
                    </div>

                    <div class="section-title">2. Body Problem Identification</div>
                    <div class="form-grid">
                        <div class="field"><label>Body Type</label><select name="body_type"><option>Normal</option><option>Skinny Fat</option><option>Overweight</option><option>Very Skinny</option><option>Muscular</option></select></div>
                        <div class="field"><label>Fat Distribution</label><select name="fat_distribution"><option>Even</option><option>Belly Fat</option><option>Chest Fat</option><option>Face Puffiness</option><option>Lower Body Fat</option></select></div>
                        <div class="field"><label>Muscle Level</label><select name="muscle_level"><option>Low</option><option>Moderate</option><option>High</option></select></div>
                        <div class="field"><label>Main Goal</label><select name="goal"><option>Fat Loss</option><option>Muscle Gain</option><option>Weight Gain</option><option>Maintain Health</option></select></div>
                    </div>

                    <div class="section-title">3. Metabolism, Activity & Performance</div>
                    <div class="form-grid">
                        <div class="field"><label>Daily Activity Level</label><select name="activity"><option>Very Low</option><option>Low</option><option>Moderate</option><option>High</option><option>Very High</option></select></div>
                        <div class="field"><label>Gym Person Not Losing Fat?</label><select name="gym_not_losing"><option>No</option><option>Yes</option></select></div>
                        <div class="field"><label>Weight Loss Plateau?</label><select name="plateau"><option>No</option><option>Yes</option></select></div>
                        <div class="field"><label>Athlete / Performance Goal?</label><select name="athlete"><option>No</option><option>Yes</option></select></div>
                        <div class="field"><label>Recovery Quality</label><select name="recovery"><option>Good</option><option>Average</option><option>Poor</option></select></div>
                        <div class="field"><label>Energy Level</label><select name="energy"><option>Low</option><option>Medium</option><option>High</option></select></div>
                    </div>

                    <div class="section-title">4. Hormones, Sleep & Stress</div>
                    <div class="form-grid">
                        <div class="field"><label>Sleep Hours</label><input type="number" step="0.5" name="sleep" required></div>
                        <div class="field"><label>Stress Level</label><select name="stress"><option>Low</option><option>Medium</option><option>High</option></select></div>
                        <div class="field"><label>Insulin Resistance Signs?</label><select name="insulin_signs"><option>No</option><option>Yes</option></select></div>
                        <div class="field"><label>Hormonal Signs</label><select name="hormonal_signs"><option>None</option><option>Low Testosterone Signs</option><option>Thyroid-like Symptoms</option><option>PCOS-like Symptoms</option></select></div>
                    </div>

                    <div class="section-title">5. Food, Hunger & Behaviour</div>
                    <div class="form-grid">
                        <div class="field"><label>Food Preference</label><select name="food_type"><option>Vegetarian</option><option>Non-Vegetarian</option></select></div>
                        <div class="field"><label>Hunger Level</label><select name="hunger"><option>Low</option><option>Normal</option><option>High</option></select></div>
                        <div class="field"><label>Cravings Level</label><select name="cravings"><option>Low</option><option>Medium</option><option>High</option></select></div>
                        <div class="field"><label>Emotional Eating</label><select name="emotional_eating"><option>No</option><option>Sometimes</option><option>Often</option></select></div>
                        <div class="field"><label>Binge Eating Pattern</label><select name="binge_eating"><option>No</option><option>Yes</option></select></div>
                        <div class="field"><label>Food Addiction / Trigger Foods</label><select name="food_addiction"><option>Low</option><option>Medium</option><option>High</option></select></div>
                    </div>

                    <div class="section-title">6. Medical, Digestion & Skin/Hair</div>
                    <div class="form-grid">
                        <div class="field"><label>Medical Condition</label><select name="medical"><option>None</option><option>Diabetes</option><option>High BP</option><option>Fatty Liver</option><option>Thyroid</option><option>PCOS</option></select></div>
                        <div class="field"><label>Digestion</label><select name="digestion"><option>Normal</option><option>Bloating</option><option>Constipation</option><option>Acidity</option><option>Diarrhoea</option></select></div>
                        <div class="field"><label>Hair Fall</label><select name="hair_fall"><option>No</option><option>Yes</option></select></div>
                        <div class="field"><label>Acne / Skin Issues</label><select name="skin_issues"><option>No</option><option>Yes</option></select></div>
                    </div>

                    <button type="submit">✨ Generate Complete Nutritionist Solution</button>
                </form>
            </div>
        </div>
    </body>
    </html>
    """)

@app.route("/result", methods=["POST"])
def result_page():
    data = {
        "name": request.form["name"],
        "age": int(request.form["age"]),
        "gender": request.form["gender"],
        "height": float(request.form["height"]),
        "weight": float(request.form["weight"]),
        "target_weight": float(request.form["target_weight"]),
        "body_type": request.form["body_type"],
        "fat_distribution": request.form["fat_distribution"],
        "muscle_level": request.form["muscle_level"],
        "goal": request.form["goal"],
        "activity": request.form["activity"],
        "gym_not_losing": request.form["gym_not_losing"],
        "plateau": request.form["plateau"],
        "athlete": request.form["athlete"],
        "recovery": request.form["recovery"],
        "energy": request.form["energy"],
        "sleep": request.form["sleep"],
        "stress": request.form["stress"],
        "insulin_signs": request.form["insulin_signs"],
        "hormonal_signs": request.form["hormonal_signs"],
        "food_type": request.form["food_type"],
        "hunger": request.form["hunger"],
        "cravings": request.form["cravings"],
        "emotional_eating": request.form["emotional_eating"],
        "binge_eating": request.form["binge_eating"],
        "food_addiction": request.form["food_addiction"],
        "medical": request.form["medical"],
        "digestion": request.form["digestion"],
        "hair_fall": request.form["hair_fall"],
        "skin_issues": request.form["skin_issues"]
    }

    plan = create_plan(data)

    problems_html = ""
    for p in plan["problems"]:
        problems_html += f"""
        <div class="problem">
            <h3>{p["name"]}</h3>
            <p><b>Root Cause:</b> {p["root"]}</p>
            <p><b>Solution Strategy:</b> {p["solution"]}</p>
            <p><b>Avoid:</b> {p["avoid"]}</p>
        </div>
        """

    return render_template_string(f"""
    <html>
    <head>
        <title>Nutritionist Solution Report</title>
        {CSS}
    </head>
    <body>
        <div class="container">
            <div class="hero">
                <h1>📊 Complete Nutritionist Solution Report</h1>
                <p>Personal report for {data["name"]}</p>
            </div>

            <div class="box">
                <div class="stats">
                    <div class="card"><span>BMI</span><br><b>{plan["bmi"]}</b><br>{plan["bmi_category"]}</div>
                    <div class="card"><span>Body Fat</span><br><b>{plan["body_fat"]}%</b><br>Estimated</div>
                    <div class="card"><span>BMR</span><br><b>{plan["bmr"]}</b><br>kcal/day</div>
                    <div class="card"><span>TDEE</span><br><b>{plan["tdee"]}</b><br>kcal/day</div>
                </div>

                <div class="report-section">
                    <h2>🔥 Core Daily Targets</h2>
                    <p><b>Calories:</b> {plan["calories"]} kcal/day</p>
                    <p><b>Protein:</b> {plan["protein"]}g/day</p>
                    <p><b>Water:</b> {plan["water"]} litres/day</p>
                </div>

                <div class="report-section">
                    <h2>🍽️ Professional Meal Structure</h2>
                    <p><b>Breakfast:</b> {plan["breakfast"]}</p>
                    <p><b>Lunch:</b> {plan["lunch"]}</p>
                    <p><b>Snack:</b> {plan["snack"]}</p>
                    <p><b>Dinner:</b> {plan["dinner"]}</p>
                </div>

                <div class="warning">
                    <h2>🧠 Problem → Root Cause → Solution Diagnosis</h2>
                    {problems_html}
                </div>

                <div class="report-section">
                    <h2>📈 Monitoring System</h2>
                    <ul>
                        <li>Track weight once per week.</li>
                        <li>Track waist measurement every 2 weeks.</li>
                        <li>Monitor sleep, hunger, cravings, digestion, and energy.</li>
                        <li>If no progress for 2 weeks, adjust calories by 100–150 kcal.</li>
                        <li>If recovery is poor, improve sleep/protein before reducing calories further.</li>
                    </ul>
                </div>

                <div class="warning">
                    <h2>⚠️ Medical Note</h2>
                    <p>This is educational guidance only. For diabetes, thyroid, PCOS, high BP, fatty liver, pregnancy, eating disorders, medication, or symptoms, consult a GP or registered dietitian.</p>
                </div>

                <a class="btn" href="/">⬅ Create Another Assessment</a>
            </div>
        </div>
    </body>
    </html>
    """)

if __name__ == "__main__":
    app.run(port=5050, debug=False, use_reloader=False)
# utils/profile_engine.py

def generate_constraints(user_profile):
    constraints = {
        "calorie_range": (100, 800),
        "avoid_tags": []
    }

    # Goal based calorie range
    if user_profile["goal"] == "weight loss":
        constraints["calorie_range"] = (150, 250)
    elif user_profile["goal"] == "muscle gain":
        constraints["calorie_range"] = (350, 900)

    # Disease filters
    if "diabetic" in user_profile["diseases"]:
        constraints["avoid_tags"].append("high-sugar")
    if "hypertension" in user_profile["diseases"]:
        constraints["avoid_tags"].append("spicy")

    # Allergy filters
    for allergy in user_profile["allergies"]:
        constraints["avoid_tags"].append(allergy)

    return constraints

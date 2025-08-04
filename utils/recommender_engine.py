# utils/recommender_engine.py

def score_dish(dish, constraints):
    score = 0

    # +1 if within calorie range
    cal = dish.get("Calories_clean", 0)
    if constraints["calorie_range"][0] <= cal <= constraints["calorie_range"][1]:
        score += 1

    # -1 if contains avoid_tags
    tags = str(dish.get("Tags", "")).lower().replace(" ", "").split(",")
    for tag in constraints["avoid_tags"]:
        if tag.replace(" ", "") in tags:
            score -= 1

    # +1 for vegetarian tag
    if "vegetarian" in tags:
        score += 1

    return score


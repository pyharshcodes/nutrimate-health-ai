# utils/meal_planner.py

import pandas as pd

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MEALS = ["Breakfast", "Lunch", "Dinner"]

def generate_meal_plan(recommended_df):
    plan = []
    total_slots = len(DAYS) * len(MEALS)  # 7 × 3 = 21

    # Make sure we have at least 21 unique dishes
    dishes_pool = recommended_df.sample(n=min(total_slots, len(recommended_df)), replace=False).reset_index(drop=True)

    index = 0
    for day in DAYS:
        for meal in MEALS:
            if index < len(dishes_pool):
                dish = dishes_pool.iloc[index]
                plan.append({
                    "Day": day,
                    "Meal": meal,
                    "Dish": dish["Dish Name"],
                    "Calories": dish["Calories_clean"],
                    "Tags": dish["Tags"]
                })
                index += 1

    return pd.DataFrame(plan)

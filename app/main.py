import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
import pandas as pd
from utils.data_loader import load_nutrition_data
from app.health_form import health_form
from utils.profile_engine import generate_constraints
from utils.recommender_engine import score_dish
from utils.meal_planner import generate_meal_plan

# App Config
st.set_page_config(page_title="NutriMate", page_icon="🥗", layout="wide")

# --------------------------
# PHASE 5: UI Polish + Emojis + Layout Enhancements
# --------------------------

st.markdown("""
    <style>
        .main-title {color: #2E8B57; font-size: 40px; font-weight: bold;}
        .subtitle {color: #333333; font-size: 24px;}
    </style>
""", unsafe_allow_html=True)

st.markdown("<div class='main-title'>🍽️ NutriMate - AI-powered Health-Based Food Recommender</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Your personalized healthy eating guide 🍛</div>", unsafe_allow_html=True)

# Load nutrition data
df = load_nutrition_data()

# Show full dataset
st.subheader("📊 All Dishes with Nutrition Breakdown")
st.dataframe(df)

# Clean columns for filtering
df['Fat_clean'] = pd.to_numeric(df['Fat'].str.replace('g', '').str.strip(), errors='coerce')
df['Calories_clean'] = pd.to_numeric(df['Calories'], errors='coerce')

# Phase 1 Filter Example: Low Fat
st.subheader("🧹 Filtered: Low Fat Dishes (< 15g)")
low_fat = df[df["Fat_clean"] < 15]
st.dataframe(low_fat)

# Phase 2: User Health Profile System
st.markdown("---")
st.subheader("🧕‍♂️ Customize Your Food Based on Health")

user_profile = health_form()

if user_profile:
    # Generate constraints from profile
    constraints = generate_constraints(user_profile)

    st.subheader("🧠 Your Health Constraints")
    st.json(constraints)

    # Optional: Manual calorie slider
    st.subheader("⚙️ Optional: Adjust Your Calorie Preference")
    min_cal, max_cal = st.slider(
        "Filter by Calories (Manual)", 100, 1000,
        (constraints["calorie_range"][0], constraints["calorie_range"][1])
    )

    # Filter by calories
    filtered_df = df[
        (df["Calories_clean"] >= min_cal) &
        (df["Calories_clean"] <= max_cal)
    ]

    # Tag filtering
    def tag_safe(row):
        tags = str(row["Tags"]).lower().replace(" ", "").split(",")
        for avoid in constraints["avoid_tags"]:
            if avoid.replace(" ", "") in tags:
                return False
        return True

    filtered_df = filtered_df[filtered_df.apply(tag_safe, axis=1)]

    if filtered_df.empty:
        st.warning("⚠️ No dishes match your profile. Try changing preferences.")
    else:
        # Phase 3: Smart Scoring
        filtered_df["Health Score"] = filtered_df.apply(
            lambda row: score_dish(row, constraints), axis=1
        )
        filtered_df = filtered_df.sort_values(by="Health Score", ascending=False)

        # Final Recommendation Output with Dish Cards
        st.subheader("🏆 Smart Recommended Dishes (Sorted by Health Score)")

        for i, row in filtered_df.head(6).iterrows():
            with st.container():
                col1, col2 = st.columns([1, 3])
                with col1:
                    st.image("https://source.unsplash.com/200x200/?food,dish", width=120)
                with col2:
                    st.markdown(f"### 🍽️ {row['Dish Name']}")
                    st.markdown(f"Calories: {row['Calories']} | Tags: {row['Tags']}")
                    st.markdown(f"**Health Score:** {round(row['Health Score'], 2)}")

        # -----------------------------
        # ✅ Feedback with Session State
        # -----------------------------
        st.markdown("---")
        st.subheader("👍 Feedback (Like / Dislike)")

        if "feedback" not in st.session_state:
            st.session_state["feedback"] = {}

        for i, row in filtered_df.head(5).iterrows():
            dish_name = row["Dish Name"]
            st.write(f"🍽️ {dish_name} - Score: {row['Health Score']}")

            col1, col2 = st.columns(2)
            like_key = f"like_{i}"
            dislike_key = f"dislike_{i}"

            if col1.button(f"👍 Like {i}", key=like_key):
                st.session_state["feedback"][dish_name] = "Liked"
            if col2.button(f"👎 Dislike {i}", key=dislike_key):
                st.session_state["feedback"][dish_name] = "Disliked"

        if st.session_state["feedback"]:
            st.success("✅ Your feedback so far:")
            st.json(st.session_state["feedback"])

        # -------------------------
        # ✅ Phase 4: Weekly Meal Plan
        # -------------------------
        st.markdown("---")
        st.subheader("📅 Weekly Meal Plan (Auto Generated)")

        if "meal_plan" not in st.session_state:
            st.session_state["meal_plan"] = None
        if "generate_plan_clicked" not in st.session_state:
            st.session_state["generate_plan_clicked"] = False

        if st.button("🪄 Generate Weekly Plan"):
            st.session_state["generate_plan_clicked"] = True
            st.session_state["meal_plan"] = generate_meal_plan(filtered_df)

        if st.session_state["meal_plan"] is not None:
            # 📅 Calendar View
            st.subheader("📅 Weekly Meal Plan (Calendar View)")
            calendar_df = st.session_state["meal_plan"].pivot(
                index="Day", columns="Meal", values="Dish"
            )
            calendar_df = calendar_df.reindex([
                "Monday", "Tuesday", "Wednesday", "Thursday",
                "Friday", "Saturday", "Sunday"
            ])
            st.dataframe(calendar_df)

            # 📊 Daily Summary
            st.subheader("📊 Daily Nutrition Summary")
            summary = st.session_state["meal_plan"].groupby("Day")[["Calories"]].sum().reset_index()
            st.dataframe(summary)

import streamlit as st

# ---------------------- Session State Init ---------------------
if 'page' not in st.session_state:
    st.session_state.page = 'Home'

if 'liked' not in st.session_state:
    st.session_state.liked = False

def navigate(page_name):
    st.session_state.page = page_name

# ---------------------- Sidebar Navigation ---------------------
with st.sidebar:
    st.title("🍽️ NutriMate")
    st.button("🏠 Home", on_click=navigate, args=("Home",))
    st.button("📝 Health Form", on_click=navigate, args=("Health Form",))
    st.button("📋 Weekly Plan", on_click=navigate, args=("Weekly Plan",))
    st.button("💡 Recommendations", on_click=navigate, args=("Recommendations",))

# ---------------------- Dummy Functions ---------------------
def health_form():
    st.title("📝 Health Details Form")
    age = st.number_input("Enter your age:", min_value=1, max_value=100)
    weight = st.number_input("Enter your weight (kg):")
    height = st.number_input("Enter your height (cm):")
    activity = st.selectbox("Activity Level", ["Low", "Medium", "High"])
    st.success("Form submitted successfully!")

def generate_meal_plan():
    st.title("📋 Weekly Meal Plan")
    st.write("Here's your custom weekly meal plan based on your profile:")
    if st.button("👍 Like this plan"):
        st.session_state.liked = not st.session_state.liked
        st.success("Liked!" if st.session_state.liked else "Unliked!")

def recommendations():
    st.title("💡 Dish Recommendations")
    st.write("Here are some healthy dishes for you:")
    st.markdown("- 🥗 Quinoa Salad")
    st.markdown("- 🍜 Veggie Noodle Bowl")
    st.markdown("- 🍛 Paneer Bhurji with Multigrain Roti")

# ---------------------- Page Routing ---------------------
if st.session_state.page == "Home":
    st.title("🏠 Welcome to NutriMate")
    st.write("Your personalized meal planner and nutrition assistant.")
    if st.button("📝 Fill Health Form"):
        st.session_state.page = "Health Form"
    if st.button("📋 Generate Weekly Plan"):
        st.session_state.page = "Weekly Plan"
    if st.button("💡 View Recommendations"):
        st.session_state.page = "Recommendations"

elif st.session_state.page == "Health Form":
    health_form()

elif st.session_state.page == "Weekly Plan":
    generate_meal_plan()

elif st.session_state.page == "Recommendations":
    recommendations()
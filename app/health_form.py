# app/health_form.py

import streamlit as st

def health_form():
    st.subheader("🧍‍♂️ Enter Your Health Details")

    age = st.number_input("Your Age", min_value=10, max_value=100, step=1)
    goal = st.selectbox("Your Goal", ["Weight Loss", "Muscle Gain", "Maintenance"])
    allergies = st.multiselect("Any Food Allergies?", ["Nuts", "Dairy", "Gluten"])
    diseases = st.multiselect("Health Conditions", ["Diabetic", "Hypertension", "None"])

    if st.button("Submit Profile"):
        user_profile = {
            "age": age,
            "goal": goal.lower(),
            "allergies": [a.lower() for a in allergies],
            "diseases": [d.lower() for d in diseases if d.lower() != "none"]
        }
        st.success("✅ Profile submitted successfully!")
        st.json(user_profile)
        return user_profile

    return None

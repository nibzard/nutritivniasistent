import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from PIL import Image
import io

from config import config
from database import (
    init_database,
    add_meal,
    add_food_item,
    get_meals_by_date_range,
    get_daily_totals,
    get_food_items_for_meal,
    delete_meal
)
from gemini_service import analyze_food_image

st.set_page_config(
    page_title="Nutrition Assistant",
    page_icon="🥗",
    layout="wide"
)

init_database()


def main():
    st.title("🥗 Nutrition Assistant")
    
    tab1, tab2, tab3 = st.tabs(["📸 Add Meal", "📊 Dashboard", "📋 History"])
    
    with tab1:
        render_add_meal_tab()
    
    with tab2:
        render_dashboard_tab()
    
    with tab3:
        render_history_tab()


def render_add_meal_tab():
    st.header("Add a New Meal")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        meal_date = st.date_input("Date", value=datetime.now().date())
        meal_type = st.selectbox("Meal Type", ["Breakfast", "Lunch", "Dinner", "Snack"])
        
        if config.ENABLE_IMAGE_ANALYSIS:
            uploaded_file = st.file_uploader(
                "Upload a photo of your meal",
                type=["jpg", "jpeg", "png"],
                help="Take a photo of your food to automatically detect items"
            )
            
            if uploaded_file:
                image = Image.open(uploaded_file)
                st.image(image, caption="Uploaded meal", use_container_width=True)
        else:
            uploaded_file = None
            st.info("Image analysis is disabled")
    
    with col2:
        if config.ENABLE_IMAGE_ANALYSIS and uploaded_file:
            if st.button("🔍 Analyze Food", type="primary", use_container_width=True):
                with st.spinner("Analyzing your meal..."):
                    try:
                        image_bytes = uploaded_file.getvalue()
                        food_items = analyze_food_image(image_bytes)
                        
                        if food_items:
                            st.session_state.detected_foods = food_items
                            st.success(f"Found {len(food_items)} food item(s)!")
                        else:
                            st.warning("No food items detected. Try a clearer photo.")
                    except Exception as e:
                        st.error(f"Error analyzing image: {str(e)}")
        
        if "detected_foods" in st.session_state and st.session_state.detected_foods:
            st.subheader("Detected Foods")
            
            foods_df = pd.DataFrame(st.session_state.detected_foods)
            display_cols = ["name", "calories", "protein", "carbohydrates", "fat"]
            available_cols = [c for c in display_cols if c in foods_df.columns]
            
            if available_cols:
                st.dataframe(foods_df[available_cols], use_container_width=True)
            
            totals = {
                "Calories": sum(f.get("calories", 0) for f in st.session_state.detected_foods),
                "Protein": sum(f.get("protein", 0) for f in st.session_state.detected_foods),
                "Carbs": sum(f.get("carbohydrates", 0) for f in st.session_state.detected_foods),
                "Fat": sum(f.get("fat", 0) for f in st.session_state.detected_foods)
            }
            
            st.subheader("Meal Totals")
            cols = st.columns(4)
            cols[0].metric("Calories", f"{totals['Calories']:.0f} kcal")
            cols[1].metric("Protein", f"{totals['Protein']:.1f}g")
            cols[2].metric("Carbs", f"{totals['Carbs']:.1f}g")
            cols[3].metric("Fat", f"{totals['Fat']:.1f}g")
            
            if st.button("💾 Save Meal", type="primary", use_container_width=True):
                meal_id = add_meal(
                    date=meal_date.isoformat(),
                    meal_type=meal_type
                )
                
                for food in st.session_state.detected_foods:
                    add_food_item(
                        meal_id=meal_id,
                        name=food.get("name", "Unknown"),
                        calories=food.get("calories", 0),
                        protein=food.get("protein", 0),
                        carbohydrates=food.get("carbohydrates", 0),
                        fat=food.get("fat", 0),
                        fiber=food.get("fiber", 0),
                        position_x=food.get("position_x"),
                        position_y=food.get("position_y")
                    )
                
                st.success("Meal saved successfully!")
                st.session_state.detected_foods = []
                st.rerun()


def render_dashboard_tab():
    st.header("Nutrition Dashboard")
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input(
            "From",
            value=datetime.now().date() - timedelta(days=config.DEFAULT_DATE_RANGE_DAYS),
            key="dash_start"
        )
    with col2:
        end_date = st.date_input(
            "To",
            value=datetime.now().date(),
            key="dash_end"
        )
    
    daily_data = get_daily_totals(start_date.isoformat(), end_date.isoformat())
    
    if not daily_data:
        st.info("No meals recorded in this date range. Start by adding a meal!")
        return
    
    df = pd.DataFrame(daily_data)
    df["date"] = pd.to_datetime(df["date"])
    
    st.subheader("Daily Calorie Intake")
    fig_calories = px.bar(
        df,
        x="date",
        y="total_calories",
        labels={"date": "Date", "total_calories": "Calories (kcal)"},
        color_discrete_sequence=["#FF6B6B"]
    )
    fig_calories.update_layout(showlegend=False)
    st.plotly_chart(fig_calories, use_container_width=True)
    
    st.subheader("Macronutrient Breakdown")
    col1, col2 = st.columns(2)
    
    with col1:
        fig_macros = px.line(
            df,
            x="date",
            y=["total_protein", "total_carbs", "total_fat"],
            labels={"date": "Date", "value": "Grams", "variable": "Nutrient"},
            color_discrete_map={
                "total_protein": "#4ECDC4",
                "total_carbs": "#FFE66D",
                "total_fat": "#FF6B6B"
            }
        )
        fig_macros.update_layout(
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        for i, name in enumerate(["Protein", "Carbs", "Fat"]):
            fig_macros.data[i].name = name
        st.plotly_chart(fig_macros, use_container_width=True)
    
    with col2:
        total_macros = {
            "Protein": df["total_protein"].sum() or 0,
            "Carbs": df["total_carbs"].sum() or 0,
            "Fat": df["total_fat"].sum() or 0
        }
        
        fig_pie = px.pie(
            names=list(total_macros.keys()),
            values=list(total_macros.values()),
            color_discrete_sequence=["#4ECDC4", "#FFE66D", "#FF6B6B"],
            title="Total Macros Distribution"
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    st.subheader("Summary Statistics")
    cols = st.columns(5)
    
    avg_calories = df["total_calories"].mean() or 0
    avg_protein = df["total_protein"].mean() or 0
    avg_carbs = df["total_carbs"].mean() or 0
    avg_fat = df["total_fat"].mean() or 0
    total_meals = df["meal_count"].sum() or 0
    
    cols[0].metric("Avg Daily Calories", f"{avg_calories:.0f} kcal")
    cols[1].metric("Avg Daily Protein", f"{avg_protein:.1f}g")
    cols[2].metric("Avg Daily Carbs", f"{avg_carbs:.1f}g")
    cols[3].metric("Avg Daily Fat", f"{avg_fat:.1f}g")
    cols[4].metric("Total Meals", f"{total_meals:.0f}")


def render_history_tab():
    st.header("Meal History")
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input(
            "From",
            value=datetime.now().date() - timedelta(days=30),
            key="hist_start"
        )
    with col2:
        end_date = st.date_input(
            "To",
            value=datetime.now().date(),
            key="hist_end"
        )
    
    meals = get_meals_by_date_range(start_date.isoformat(), end_date.isoformat())
    
    if not meals:
        st.info("No meals recorded in this date range.")
        return
    
    for meal in meals:
        with st.expander(
            f"📅 {meal['date']} - {meal.get('meal_type', 'Meal')} | "
            f"{meal.get('total_calories', 0):.0f} kcal"
        ):
            food_items = get_food_items_for_meal(meal["id"])
            
            if food_items:
                df = pd.DataFrame(food_items)
                display_cols = ["name", "calories", "protein", "carbohydrates", "fat", "fiber"]
                available_cols = [c for c in display_cols if c in df.columns]
                st.dataframe(df[available_cols], use_container_width=True)
            
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Calories", f"{meal.get('total_calories', 0):.0f}")
            col2.metric("Protein", f"{meal.get('total_protein', 0):.1f}g")
            col3.metric("Carbs", f"{meal.get('total_carbs', 0):.1f}g")
            col4.metric("Fat", f"{meal.get('total_fat', 0):.1f}g")
            
            if config.ENABLE_MEAL_DELETION:
                if st.button("🗑️ Delete", key=f"del_{meal['id']}"):
                    delete_meal(meal["id"])
                    st.rerun()


if __name__ == "__main__":
    main()

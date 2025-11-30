import sqlite3
from datetime import datetime
from typing import Optional
import json

from config import config

DATABASE_PATH = config.DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            meal_type TEXT,
            image_path TEXT,
            created_at TEXT NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS food_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            meal_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            quantity REAL DEFAULT 1,
            unit TEXT DEFAULT 'piece',
            calories REAL DEFAULT 0,
            protein REAL DEFAULT 0,
            carbohydrates REAL DEFAULT 0,
            fat REAL DEFAULT 0,
            fiber REAL DEFAULT 0,
            position_x REAL,
            position_y REAL,
            FOREIGN KEY (meal_id) REFERENCES meals(id) ON DELETE CASCADE
        )
    """)
    
    conn.commit()
    conn.close()


def add_meal(date: str, meal_type: Optional[str] = None, image_path: Optional[str] = None) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO meals (date, meal_type, image_path, created_at) VALUES (?, ?, ?, ?)",
        (date, meal_type, image_path, datetime.now().isoformat())
    )
    
    meal_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return meal_id


def add_food_item(
    meal_id: int,
    name: str,
    quantity: float = 1,
    unit: str = "piece",
    calories: float = 0,
    protein: float = 0,
    carbohydrates: float = 0,
    fat: float = 0,
    fiber: float = 0,
    position_x: Optional[float] = None,
    position_y: Optional[float] = None
) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        """INSERT INTO food_items 
           (meal_id, name, quantity, unit, calories, protein, carbohydrates, fat, fiber, position_x, position_y) 
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (meal_id, name, quantity, unit, calories, protein, carbohydrates, fat, fiber, position_x, position_y)
    )
    
    item_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return item_id


def get_meals_by_date_range(start_date: str, end_date: str) -> list[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        """SELECT m.*, 
                  SUM(f.calories) as total_calories,
                  SUM(f.protein) as total_protein,
                  SUM(f.carbohydrates) as total_carbs,
                  SUM(f.fat) as total_fat,
                  SUM(f.fiber) as total_fiber
           FROM meals m
           LEFT JOIN food_items f ON m.id = f.meal_id
           WHERE m.date BETWEEN ? AND ?
           GROUP BY m.id
           ORDER BY m.date DESC, m.created_at DESC""",
        (start_date, end_date)
    )
    
    meals = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return meals


def get_daily_totals(start_date: str, end_date: str) -> list[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        """SELECT m.date,
                  SUM(f.calories) as total_calories,
                  SUM(f.protein) as total_protein,
                  SUM(f.carbohydrates) as total_carbs,
                  SUM(f.fat) as total_fat,
                  SUM(f.fiber) as total_fiber,
                  COUNT(DISTINCT m.id) as meal_count
           FROM meals m
           LEFT JOIN food_items f ON m.id = f.meal_id
           WHERE m.date BETWEEN ? AND ?
           GROUP BY m.date
           ORDER BY m.date""",
        (start_date, end_date)
    )
    
    totals = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return totals


def get_food_items_for_meal(meal_id: int) -> list[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT * FROM food_items WHERE meal_id = ?",
        (meal_id,)
    )
    
    items = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return items


def delete_meal(meal_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM food_items WHERE meal_id = ?", (meal_id,))
    cursor.execute("DELETE FROM meals WHERE id = ?", (meal_id,))
    conn.commit()
    conn.close()

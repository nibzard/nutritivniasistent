import json
from typing import Optional
from google import genai
from google.genai import types

from config import config


def get_client() -> genai.Client:
    if not config.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY environment variable is not set")
    return genai.Client(api_key=config.GEMINI_API_KEY)


def detect_food_objects(image_bytes: bytes) -> list[dict]:
    """
    Use Gemini Robotics ER 1.5 preview to detect food objects in an image.
    Returns a list of detected objects with names and positions.
    """
    client = get_client()
    
    image_part = types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg")
    
    prompt = """Analyze this image and identify all food items visible.
    Return a JSON array where each object has:
    - "name": the name of the food item (e.g., "banana", "avocado", "egg")
    - "position_x": approximate horizontal position (0-1 scale, left to right)
    - "position_y": approximate vertical position (0-1 scale, top to bottom)
    - "confidence": confidence score (0-1)
    
    Only return the JSON array, no other text. Example:
    [{"name": "banana", "position_x": 0.3, "position_y": 0.5, "confidence": 0.95}]
    
    If no food items are detected, return an empty array: []
    """
    
    response = client.models.generate_content(
        model=config.DETECTION_MODEL,
        contents=[prompt, image_part]
    )
    
    try:
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        detected_objects = json.loads(text)
        return detected_objects if isinstance(detected_objects, list) else []
    except (json.JSONDecodeError, AttributeError):
        return []


def get_nutrition_data(food_items: list[dict]) -> list[dict]:
    """
    Use Gemini 2.5 Pro with structured output to get nutritional values.
    Takes detected food items and returns nutritional information.
    """
    if not food_items:
        return []
    
    client = get_client()
    
    food_names = [item.get("name", "") for item in food_items if item.get("name")]
    
    if not food_names:
        return []
    
    prompt = f"""For each of the following food items, provide nutritional information per typical serving.
    Food items: {json.dumps(food_names)}
    
    Return a JSON array where each object has:
    - "name": the food item name (exactly as provided)
    - "serving_size": typical serving description (e.g., "1 medium", "100g")
    - "calories": calories in kcal (number)
    - "protein": protein in grams (number)
    - "carbohydrates": carbohydrates in grams (number)
    - "fat": fat in grams (number)  
    - "fiber": fiber in grams (number)
    
    Only return the JSON array, no other text.
    """
    
    response = client.models.generate_content(
        model=config.NUTRITION_MODEL,
        contents=prompt
    )
    
    try:
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        nutrition_data = json.loads(text)
        
        result = []
        for item in food_items:
            item_name = item.get("name", "").lower()
            nutrition = next(
                (n for n in nutrition_data if n.get("name", "").lower() == item_name),
                None
            )
            
            if nutrition:
                result.append({
                    "name": item.get("name"),
                    "position_x": item.get("position_x"),
                    "position_y": item.get("position_y"),
                    "serving_size": nutrition.get("serving_size", "1 serving"),
                    "calories": nutrition.get("calories", 0),
                    "protein": nutrition.get("protein", 0),
                    "carbohydrates": nutrition.get("carbohydrates", 0),
                    "fat": nutrition.get("fat", 0),
                    "fiber": nutrition.get("fiber", 0)
                })
            else:
                result.append({
                    "name": item.get("name"),
                    "position_x": item.get("position_x"),
                    "position_y": item.get("position_y"),
                    "serving_size": "unknown",
                    "calories": 0,
                    "protein": 0,
                    "carbohydrates": 0,
                    "fat": 0,
                    "fiber": 0
                })
        
        return result
    except (json.JSONDecodeError, AttributeError):
        return []


def analyze_food_image(image_bytes: bytes) -> list[dict]:
    """
    Complete pipeline: detect food objects and get their nutritional values.
    """
    detected_objects = detect_food_objects(image_bytes)
    
    if not detected_objects:
        return []
    
    nutrition_data = get_nutrition_data(detected_objects)
    return nutrition_data

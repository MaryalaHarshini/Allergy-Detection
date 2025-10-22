# utils/ocr_utils.py
from PIL import Image, ImageEnhance
import pytesseract

def extract_text_from_image(image_path):
    """
    Extract all text from an image using OCR
    Applies grayscale, contrast enhancement, and resizing for better accuracy
    """
    image = Image.open(image_path).convert("L")  # convert to grayscale
    enhancer = ImageEnhance.Contrast(image)
    image = enhancer.enhance(2)  # increase contrast
    
    # Optional: resize small images to improve OCR
    image = image.resize((image.width * 2, image.height * 2))
    
    # Perform OCR
    text = pytesseract.image_to_string(image)
    return text

def extract_ingredients(text):
    """
    Extract ingredients from OCR text
    Looks for keywords: ingredients, contains, allergens
    Returns a list of ingredients
    """
    # Normalize text
    text = text.lower().replace("\n", " ").replace("\r", " ")
    ingredients_list = []
    
    keywords = ["ingredients:", "contains:", "allergens:"]
    for kw in keywords:
        if kw in text:
            try:
                ingredients_text = text.split(kw)[1]
                # Split by comma or semicolon
                ingredients_list = [i.strip() for i in ingredients_text.replace(";", ",").split(",") if i.strip()]
                break
            except:
                continue
    return ingredients_list

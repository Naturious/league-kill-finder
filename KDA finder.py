import cv2
import pytesseract
import numpy as np


# Set Tesseract path if needed
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

import cv2
import pytesseract
import re


def extract_kda(image_path):
    # Load the image
    image = cv2.imread(image_path)
    image = cv2.rotate(image, cv2.ROTATE_90_COUNTERCLOCKWISE)

    # Convert image to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Use Tesseract to extract text
    extracted_text = pytesseract.image_to_string(gray)

    # Define a regex pattern to find the KDA (Kills/Deaths/Assists) format
    kda_pattern = r'\b(\d+)/(\d+)/(\d+)\b'

    # Search for the pattern in the extracted text
    match = re.search(kda_pattern, extracted_text)

    if match:
        kills, deaths, assists = match.groups()
        return {"Kills": int(kills), "Deaths": int(deaths), "Assists": int(assists)}
    else:
        return "KDA not found in image."


# Example usage
image_path = "screenshot.png"  # Change to your image path
kda_result = extract_kda(image_path)
print(kda_result)


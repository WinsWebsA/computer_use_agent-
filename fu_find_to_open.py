import os
from google import genai
from google.genai import types
import json
from fun_open_info_bounding_box import open_info_bounding_box
import pyautogui
import time
from io import BytesIO
from PIL import Image
import tkinter as tk

from dotenv import load_dotenv
load_dotenv()

GEMINI_APL_KEY = os.getenv('GEMINI_APL_KEY')


def fine_and_open(item_to_find):
 

    
    client = genai.Client(api_key=GEMINI_APL_KEY)
    # model_name = "gemini-2.0-flash"
    model_name = "gemini-2.0-flash-exp"


    safety_settings = [
        types.SafetySetting(
            category="HARM_CATEGORY_DANGEROUS_CONTENT",
            threshold="BLOCK_ONLY_HIGH",
        ),
    ]
   

    bounding_box_system_instructions = """
        Return bounding boxes as a JSON array with labels. Never return masks or code fencing. Limit to 25 objects.
        If an object is present multiple times, name them according to their unique characteristic (colors, size, position, unique characteristics, etc..).
        """

    image = "screenshot.png" 
    prompt = f"you have been given an image draw one bounding box around logo, text, image of {item_to_find} on the screen, and it is more accurate, also read the information on the image to select the right position"  # @param ["Show me where my coffee was spilled.", "Tell me how to clean my table with an explanation as label. Do not just label the items","Draw a square around the fox' shadow"] {"allow-input":true}
    # Don't make assumptions on
    # Load and resize image
    im = Image.open(BytesIO(open(image, "rb").read()))
    # im.thumbnail([1024,1024], Image.Resampling.LANCZOS)

    # Run model to find bounding boxes
    response = client.models.generate_content(
        model=model_name,
        contents=[prompt, im],
        config = types.GenerateContentConfig(
            system_instruction=bounding_box_system_instructions,
            temperature=0.5,
            safety_settings=safety_settings,
        )
    )

    open_info_bounding_box(im,response.text)
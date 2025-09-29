import os
from google import genai
from google.genai import types
import json
from fun_search_bounding_boxes import search_bounding_boxes, parse_json
import pyautogui
import time
from io import BytesIO
from PIL import Image


from fun_search_bounding_boxes import search_bounding_boxes

from dotenv import load_dotenv
load_dotenv()

GEMINI_APL_KEY = os.getenv('GEMINI_APL_KEY')


def search_for_info(item_to_find,search_query):

    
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
 

    # time.sleep(3)

    image = "screenshot.png" 

    # prompt = """draw one bounding box around  Search Google or type a URL 
    #     on the screen, and make sure it is more accurate,"""
    prompt = f"you have given an image of an application draw a bounding box around {item_to_find} of the application. most of the time look closely to the top "
    # prompt = f"""draw one bounding box around {item_to_find} on the screen, and make it is more accurate, 
    # so that it will be easy to find the center of the bounding box , also read the information on the image to select the right position"""
    # Don't make assumptions on     Top Search Bar
    # Load and resize image
    im = Image.open(BytesIO(open(image, "rb").read()))
    # im.thumbnail([screen_width,screen_height], Image.Resampling.LANCZOS)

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

    search_bounding_boxes(im,response.text, search_query)

    
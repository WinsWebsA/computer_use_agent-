import os
from google import genai
from google.genai import types
import json
import pyautogui
import time
from io import BytesIO
from PIL import Image
from dotenv import load_dotenv


from fun_search_bounding_boxes import parse_json

load_dotenv()

GEMINI_APL_KEY = os.getenv('GEMINI_APL_KEY')

def web_search(item_to_find, search_query):


    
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
    prompt = f"you have given an image draw a bounding box around {item_to_find} application  "
    # prompt = f"""draw one bounding box around {item_to_find} on the screen, and make it is more accurate, 
    # so that it will be easy to find the center of the bounding box , also read the information on the image to select the right position"""
    # Don't make assumptions on     Top Search Bar
    # Load and resize image
    im = Image.open(BytesIO(open(image, "rb").read()))
    # im.thumbnail([640,640], Image.Resampling.LANCZOS)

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


    bounding_boxes_data = parse_json(response.text)
    bounding_boxes = json.loads(bounding_boxes_data) 

    for bounding_box in bounding_boxes:
        box_coordinates = bounding_box["box_2d"]  
        y1, x1, y2, x2 = box_coordinates 
    


    center_x = (x1 + x2) / 2
    center_y = (y1 + y2) / 2
    
    def move_and_click(x, y, click_offset=(0, 0)):
        
        click_x, click_y = x + click_offset[0], y + click_offset[1]
        pyautogui.moveTo(x, y)
        print('moving......')
        time.sleep(0.5) 
        pyautogui.click(click_x, click_y)
        print('clicking......')

    move_and_click(center_x, center_y)

    time.sleep(1)
    def type_query(type_it):
        pyautogui.typewrite(type_it)
        print('typing_...........')
        time.sleep(3)
        pyautogui.press('enter')

    type_query(search_query)

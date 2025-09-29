import json
import random
import io
from PIL import Image, ImageDraw, ImageFont
from PIL import ImageColor

import pyautogui
import time



# @title Parsing JSON output
def parse_json(json_output):
    # Parsing out the markdown fencing
    text_content = str(json_output)
    lines = text_content.splitlines()
    for i, line in enumerate(lines):
        if line == "```json":
            text_content = "\n".join(lines[i+1:])  # Remove everything before "```json"
            text_content = text_content.split("```")[0]  # Remove everything after the closing "```"
            break  # Exit the loop once "```json" is found
    return text_content

def search_bounding_boxes(im, bounding_boxes, search_query):
    """
    Plots bounding boxes on an image with markers for each a name, using PIL, normalized coordinates, and different colors.

    Args:
    img_path: The path to the image file.
    bounding_boxes: A list of bounding boxes containing the name of the object
      and their positions in normalized [y1 x1 y2 x2] format.
    """

    # Load the image
    img = im
    width, height = img.size
    print(img.size)
    # Create a drawing object
    draw = ImageDraw.Draw(img)

    # Define a list of colors
    colors = [
    'red',
    'green',
    'blue',
    ] 

    # Parsing out the markdown fencing
    bounding_boxes = parse_json(bounding_boxes)

    font = ImageFont.truetype("arial.ttf", size=14)

    # Iterate over the bounding boxes
    for i, bounding_box in enumerate(json.loads(bounding_boxes)):
      # Select a color from the list
      color = colors[i % len(colors)]

    # Convert normalized coordinates to absolute coordinates
    abs_y1 = int(bounding_box["box_2d"][0]/1000 * height)
    abs_x1 = int(bounding_box["box_2d"][1]/1000 * width)
    abs_y2 = int(bounding_box["box_2d"][2]/1000 * height)
    abs_x2 = int(bounding_box["box_2d"][3]/1000 * width)

    if abs_x1 > abs_x2:
      abs_x1, abs_x2 = abs_x2, abs_x1

    if abs_y1 > abs_y2:
      abs_y1, abs_y2 = abs_y2, abs_y1

    # Draw the bounding box
    draw.rectangle(
      ((abs_x1, abs_y1), (abs_x2, abs_y2)), outline=color, width=4
    )

    # Draw the text
    if "label" in bounding_box:
      draw.text((abs_x1 + 8, abs_y1 + 6), bounding_box["label"], fill=color, font=font)



    center_x = (abs_x1 + abs_x2) / 2
    center_y = (abs_y1 + abs_y2) / 2


    def move_and_click(x, y, click_offset=(0, 0)):

      click_x, click_y = x + click_offset[0], y + click_offset[1]
      pyautogui.moveTo(x, y)
      print('moving......')
      time.sleep(0.5) 
      pyautogui.click(click_x, click_y)
      print('clicking......')

    move_and_click(center_x, center_y,)

    time.sleep(1)
    def type_query(type_it):
      pyautogui.typewrite(type_it)
      print('typing_...........')
      time.sleep(3)
      pyautogui.press('enter')

    type_query(search_query)

    # Display the image
    # img.show()
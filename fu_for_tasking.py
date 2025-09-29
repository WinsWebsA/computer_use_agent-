import os
from google import genai
from google.genai import types
import json
import pyautogui
import time
from io import BytesIO
from PIL import Image


def write_code(writing_codes):

    time.sleep(1)
    def type_query(type_codes):
        pyautogui.typewrite(type_codes)
        print('typing_...........')
        

    type_query(writing_codes)

def send_message(writing_message):
    def type_query(type_it):
        pyautogui.typewrite(type_it)
        print('typing_...........')
        time.sleep(3)
        pyautogui.press('enter')

    type_query(writing_message)

def write_summary(write_summary_text):
    def type_query(type_it):
        pyautogui.typewrite(type_it)
        print('typing_...........')
        time.sleep(3)
        pyautogui.press('enter')

    type_query(write_summary_text)

import asyncio
import base64
import io
import os
import sys
import traceback

import cv2
import pyaudio
import PIL.Image
import mss
from google.genai import types
import argparse

from google import genai


import pyautogui
import time


from dotenv import load_dotenv
load_dotenv()

GEMINI_APL_KEY = os.getenv('GEMINI_APL_KEY')







# from utils.fu_find_to_open import fine_and_open
# # from fu_find_to_click import web_search
# from utils.fu_make_search import search_for_info
# from utils.fu_for_tasking import write_code, send_message,write_summary
# from utils.tool_functions import find_and_code, find_and_summarize, find_item_for_me, find_scroll, find_search, find_send_message


from fu_find_to_open import fine_and_open
# from fu_find_to_click import web_search
from fu_make_search import search_for_info
from fu_for_tasking import write_code, send_message,write_summary
from tool_functions import find_and_code, find_and_summarize, find_item_for_me, find_scroll, find_search, find_send_message






tools = [{"function_declarations": [find_item_for_me, find_search, find_send_message ,find_scroll, find_and_summarize,find_and_code]}]



if sys.version_info < (3, 11, 0):
    import taskgroup, exceptiongroup

    asyncio.TaskGroup = taskgroup.TaskGroup
    asyncio.ExceptionGroup = exceptiongroup.ExceptionGroup

FORMAT = pyaudio.paInt16
CHANNELS = 1
SEND_SAMPLE_RATE = 16000
RECEIVE_SAMPLE_RATE = 24000
CHUNK_SIZE = 1024

MODEL = "models/gemini-2.0-flash-exp"

DEFAULT_MODE = "camera"

client = genai.Client(api_key=GEMINI_APL_KEY , http_options={"api_version": "v1alpha"})

# While Gemini 2.0 Flash is in experimental preview mode, only one of AUDIO or
# TEXT may be passed here.
# CONFIG = {"response_modalities": ["AUDIO"],}
CONFIG = {"response_modalities": ["AUDIO"], 'tools': tools}

pya = pyaudio.PyAudio()


class AudioLoop:
    def __init__(self, video_mode=DEFAULT_MODE):
        self.video_mode = video_mode

        self.audio_in_queue = None
        self.out_queue = None

        self.session = None

        self.send_text_task = None
        self.receive_audio_task = None
        self.play_audio_task = None

    async def send_text(self):
        while True:
            text = await asyncio.to_thread(
                input,
                "message > ",
            )
            if text.lower() == "q":
                break
            await self.session.send(input=text or ".", end_of_turn=True)

    def _get_frame(self, cap):
        # Read the frameq
        ret, frame = cap.read()
        # Check if the frame was read successfully
        if not ret:
            return None
         
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = PIL.Image.fromarray(frame_rgb)  # Now using RGB frame
        # img.thumbnail([screen_w_width, screen_h_height])
        img.thumbnail([1024, 1024])

        image_io = io.BytesIO()
        img.save(image_io, format="jpeg")
        image_io.seek(0)

        mime_type = "image/jpeg"
        image_bytes = image_io.read()
        return {"mime_type": mime_type, "data": base64.b64encode(image_bytes).decode()}

    async def get_frames(self):
        # This takes about a second, and will block the whole program
        # causing the audio pipeline to overflow if you don't to_thread it.
        cap = await asyncio.to_thread(
            cv2.VideoCapture, 0
        )  # 0 represents the default camera

        while True:
            frame = await asyncio.to_thread(self._get_frame, cap)
            if frame is None:
                break

            await asyncio.sleep(1.0)

            await self.out_queue.put(frame)

        # Release the VideoCapture object
        cap.release()

    def _get_screen(self):
        sct = mss.mss()
        monitor = sct.monitors[0]

        i = sct.grab(monitor)

        mime_type = "image/jpeg"
        image_bytes = mss.tools.to_png(i.rgb, i.size)
        img = PIL.Image.open(io.BytesIO(image_bytes))

        image_io = io.BytesIO()
        img.save(image_io, format="jpeg")
        image_io.seek(0)

        image_bytes = image_io.read()
        return {"mime_type": mime_type, "data": base64.b64encode(image_bytes).decode()}

    async def get_screen(self):

        while True:
            frame = await asyncio.to_thread(self._get_screen)
            if frame is None:
                break

            await asyncio.sleep(1.0)

            await self.out_queue.put(frame)

    async def send_realtime(self):
        while True:
            msg = await self.out_queue.get()
            await self.session.send(input=msg)

    async def listen_audio(self):
        mic_info = pya.get_default_input_device_info()
        self.audio_stream = await asyncio.to_thread(
            pya.open,
            format=FORMAT,
            channels=CHANNELS,
            rate=SEND_SAMPLE_RATE,
            input=True,
            input_device_index=mic_info["index"],
            frames_per_buffer=CHUNK_SIZE,
        )
        if __debug__:
            kwargs = {"exception_on_overflow": False}
        else:
            kwargs = {}
        while True:
            data = await asyncio.to_thread(self.audio_stream.read, CHUNK_SIZE, **kwargs)
            await self.out_queue.put({"data": data, "mime_type": "audio/pcm"})

    async def receive_audio(self):
        "Background task to reads from the websocket and write pcm chunks to the output queue"
        while True:
            turn = self.session.receive()
            async for response in turn:
                if data := response.data:
                    self.audio_in_queue.put_nowait(data)
                    continue
                elif text := response.text:
                    print(f"<<<<<{text}>>>>", end="")
                    
                elif response.tool_call:
                    function_responses = []
                    for fc in response.tool_call.function_calls:
                        function_response = types.FunctionResponse(
                            id=fc.id,
                            name=fc.name,
                            response={ "result": "ok" } # simple, hard-coded function response
                        )
                        function_responses.append(function_response)
                    data_tools = function_responses
                    tools_response={key: value for key, value in response.tool_call.function_calls[0].args.items()}
                    for fn in data_tools:
                        
                        if fn.name == 'find_item_for_me':
                            print(f'############# {fn.name} is query #############')
                            screenshot = pyautogui.screenshot()
                            screenshot.save('screenshot.png')
                            

                            time.sleep(3)
                            fine_and_open(tools_response['query'])
                            print(">>>>>>YES<<<<<<",tools_response['query'] )
                            break

                        if fn.name == 'find_search_bar':
                            screenshot = pyautogui.screenshot()
                            screenshot.save('screenshot.png')
                            

                            time.sleep(3)
                            search_for_info(tools_response['query_text_box'], tools_response['search_query'])
                            print(">>>>>>YES<<<<<<",tools_response['search_query'] )
                            break

                        if fn.name == 'find_message_box':
                            # screenshot = pyautogui.screenshot()
                            # screenshot.save('screenshot.png')
                            

                            # time.sleep(3)
                            send_message(tools_response['message_query'])
                            print(">>>>>>YES<<<<<<",tools_response['search_query'] )
                            break


                        if fn.name == 'write_summary':
                            print('write summary')
                            write_summary(tools_response['docs_summarize'])
                            break
                        if fn.name == 'write_codes':
                            print('Code Writing')
                            write_code(tools_response['the_codes'])
                            break
                        
                        if fn.name == 'scroll_page':
                            # print(">>>>>>YES<<<<<< scroll_page")
                            if tools_response['scroll_vertical']== 'scroll up':
                                int_i = 0
                                while int_i < 50: 
                                    pyautogui.scroll(10)
                                    int_i += 1
                            elif tools_response['scroll_vertical'] == 'scroll down':
                                print(f"<<<<>>>>>> {tools_response['scroll_vertical']}")
                                int_i = 0
                                while int_i < 50: 
                                    pyautogui.scroll(-10)
                                    int_i += 1
                            elif tools_response['scroll_horizontal'] == 'scroll right':
                                int_i = 0
                                while int_i < 50: 
                                    pyautogui.hscroll(10)
                                    int_i += 1
                            elif tools_response['scroll_horizontal'] == 'scroll left':
                                int_i = 0
                                while int_i < 50: 
                                    pyautogui.hscroll(-10)
                                    int_i += 1

                        
                    continue

            
            while not self.audio_in_queue.empty():
                self.audio_in_queue.get_nowait()

    async def play_audio(self):
        stream = await asyncio.to_thread(
            pya.open,
            format=FORMAT,
            channels=CHANNELS,
            rate=RECEIVE_SAMPLE_RATE,
            output=True,
        )
        while True:
            bytestream = await self.audio_in_queue.get()
            await asyncio.to_thread(stream.write, bytestream)

    async def run(self):
        try:
            async with (
                client.aio.live.connect(model=MODEL, config= CONFIG) as session,
                asyncio.TaskGroup() as tg,
            ):
                self.session = session

                self.audio_in_queue = asyncio.Queue()
                self.out_queue = asyncio.Queue(maxsize=5)

                send_text_task = tg.create_task(self.send_text())
                tg.create_task(self.send_realtime())
                tg.create_task(self.listen_audio())
                if self.video_mode == "camera":
                    tg.create_task(self.get_frames())
                if self.video_mode == "screen":
                    tg.create_task(self.get_screen())

                tg.create_task(self.receive_audio())
                tg.create_task(self.play_audio())

                await send_text_task
                raise asyncio.CancelledError("User requested exit")

        except asyncio.CancelledError:
            pass
        # except ExceptionGroup as EG:
        #     self.audio_stream.close()
        #     traceback.print_exception(EG)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        type=str,
        default=DEFAULT_MODE,
        help="pixels to stream from",
        # choices=["camera", "screen", "none"],
        choices=["screen", "none"],
    )
    args = parser.parse_args()
    # main = AudioLoop(video_mode=args.mode)
    main = AudioLoop(video_mode='screen')
    asyncio.run(main.run())
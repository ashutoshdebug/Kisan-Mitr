import base64
import json
import itertools
import os
import mimetypes
from google import genai
from flask import session
from engine.dataAcquisition import dataAcquision
from utils.filenFolderPath import fileFolderPath
from dotenv import load_dotenv

load_dotenv()

dataAcquire = dataAcquision()
fileFolderHandler = fileFolderPath()

keys = [os.getenv('GEMINI_API_KEY_1'), os.getenv('GEMINI_API_KEY_2'), os.getenv('GEMINI_API_KEY_3')]

key_cycle = itertools.cycle(keys)

class visionModel:

    def __init__(self):
        self.result_generated = False
        self.result = None

    def engine(self, image, prompt):

        if not image or not prompt:
            return False

        self.result_generated = False
        self.result = None

        try:
            api_key = next(key_cycle)

            client = genai.Client(api_key=api_key)

            with open(image, "rb") as f:
                image_bytes = f.read()

            image_b64 = base64.b64encode(
                image_bytes
            ).decode("utf-8")

            mime_type, _ = mimetypes.guess_type(image)

            if not mime_type:
                mime_type = "image/jpeg"

            interaction = client.interactions.create(
                model="gemini-3.6-flash",
                input=[
                    {
                        "type": "text",
                        "text": prompt
                    },
                    {
                        "type": "image",
                        "data": image_b64,
                        "mime_type": mime_type
                    }
                ]
            )

            response_text = interaction.output_text


            if not response_text:
                session["allow_error_page"] = True
                return None

            self.result = json.loads(response_text)
            self.result_generated = True

            return self.result

        except json.JSONDecodeError:
            # print("Invalid JSON returned by Gemini.")

            session["allow_error_page"] = True
            return None

        except Exception as e:
            # print(f"Gemini/API processing error: {e}")

            session["allow_error_page"] = True
            return None

from groq import Groq
from dotenv import load_dotenv
from pdf2image import convert_from_path
from models import PDFResponse
import os
import base64
import json
from io import BytesIO
from pathlib import Path

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(api_key=API_KEY)


def pdf_to_image(pdf_file_path, pdf_filename):

    base_directory = Path("images")

    base_directory.mkdir(parents=True, exist_ok=True)

    img = convert_from_path(pdf_file_path)

    for count, page in enumerate(img):
        if count == 0:
            filepath = f"images\{pdf_filename}{count}.jpg"
            page.save(filepath, "JPEG")
        file_path = f"images\{pdf_filename}{count}.jpg"
        page.save(file_path, "JPEG")

    buffered = BytesIO()
    img[0].save(buffered, format="JPEG")
    img_bytes = buffered.getvalue()
    img_b64 = base64.b64encode(img_bytes).decode("utf-8")

    return img_b64, filepath


def llm_response(img_b64):

    user_msg = """Extract the all details which mentioned in pydantic model. And give that details in order like pydantic model. Give only that data which asking, if that data is not present 
                then return null. If there are digits and letters both together in detils then it gives as it is. And don't confuse between any alphabetic letters and numeric digits. Like 
                alphabetic letter "O" and numeric digit '0' looks like same but it is not. There are some letters and digits which looks like same, but it is not same.

                - Bank account number is important detail. Properly check the bank account number's each digits. Don't remove any of the digits from account number. 

                - Acknowledgement number must be exactly 15 digits. Don't skip any digits in the acknowledgment number.
                
                - Instead of "Not Applicable" or "NA" return null.
                
                - Here HIIB stands for "Hyundai India Insurance Broking" and HIIB is buyer or "Billed to". If asking HIIB GSTIN number means "Buyer's GSTIN" or "Billed to's GSTIN" number. That
                HIIB GSTIN number is same for all HIIB GSTIN number.
                
                - Service Provider is consigner and dealer. So give GSTIN number according to that.

                - GSTIN number must be 15 characters and must be in UPPER CASE.

                - Consigner and buyer details means that organization name, not give full address.

                - If '-'(Hyphen) character present in IRN number then remove that character only, from rest of characters don't add or remove any characters from IRN number. IRN number size must
                be exactly 64 characters.
                
                - Give dates in formate - DD/MM/YYYY, example:15/01/2029. 
                
                - Find pincode from address. 
                
                - Find bank "MICR code" in bank details if there is not MICR code then return null but not give SWIFT code or any other details instead of MICR code. 
                
                - If there is present quantity then give otherwise return null, Don't give quantity on your basis. 
                
                - If there is written "A/c holder's name" in an image, then gives that account holder name. If there is not written "A/c holder's name",then gives null.
                """

    response = client.chat.completions.create(
        model="meta-llama/llama-4-maverick-17b-128e-instruct",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_msg},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"},
                    },
                ],
            },
        ],
        temperature=0.8,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "pdf_details",
                "strict": False,
                "schema": PDFResponse.model_json_schema(),
            },
        },
    )

    details = json.loads(response.choices[0].message.content)

    return details

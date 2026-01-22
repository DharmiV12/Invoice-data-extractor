from fastapi import FastAPI, File, UploadFile, HTTPException
from pathlib import Path
from utils import pdf_to_image, llm_response
from test import detect_qrcode
from lev_distance import lev_distance

app = FastAPI()


@app.post("/extract-data/")
def data_extraction(pdf_file: UploadFile = File(...)):

    base_directory = Path("Uploads")

    upload_dir = base_directory / "PDFS"

    upload_dir.mkdir(parents=True, exist_ok=True)

    if pdf_file.filename == "":
        raise HTTPException(status_code=404, detail="File not selected")

    file_path = upload_dir / pdf_file.filename

    with open(file_path, "wb") as f:
        f.write(pdf_file.file.read())

    image_base64, image_file_path = pdf_to_image(file_path, pdf_file.filename)

    response = llm_response(image_base64)

    encoded_text = detect_qrcode(image_file_path)

    if encoded_text != None:

        distance = lev_distance(response, encoded_text)

        return distance

    return response

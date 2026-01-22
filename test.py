from qreader import QReader
import cv2
import jwt


def detect_qrcode(file_path):

    qreader = QReader()

    img = cv2.imread(file_path)

    image = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    qreader_out = qreader.detect_and_decode(image=image)

    if None in qreader_out:
        qreader_out = list(qreader_out)
        qreader_out.remove(None)
        qreader_out = tuple(qreader_out)

    if len(qreader_out) == 0:
        return None

    qreader_out = " ".join(qreader_out)

    text = jwt.decode(qreader_out, key=None, options={"verify_signature": False})

    return text

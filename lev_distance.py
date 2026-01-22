import Levenshtein
import json


def lev_distance(response, encoded_text):

    data = encoded_text.get("data", {})
    json_fmt = json.loads(data)

    QR_DEALER_GSTIN = json_fmt["SellerGstin"]
    QR_HIIB_GSTIN = json_fmt["BuyerGstin"]
    QR_IRN_NO = json_fmt["Irn"]

    response_Dealer_GSTIN = response["dealer_GSTIN"]
    response_HIIB_GSTIN = response["HIIB_GSTIN"]
    response_IRN_NO = response["IRN"]

    if QR_DEALER_GSTIN is None:
        QR_DEALER_GSTIN = response_Dealer_GSTIN

    if response_Dealer_GSTIN is None:
        response_Dealer_GSTIN = ""

    Seller_Dealer_GSTIN = Levenshtein.distance(QR_DEALER_GSTIN, response_Dealer_GSTIN)

    if Seller_Dealer_GSTIN in range(1, 3):
        response["dealer_GSTIN"] = QR_DEALER_GSTIN

        response = {
            key if key != "dealer_GSTIN" else "QR_Dealer_GSTIN": value
            for key, value in response.items()
        }

    if QR_HIIB_GSTIN is None:
        QR_HIIB_GSTIN = response_HIIB_GSTIN

    if response_HIIB_GSTIN is None:
        response_HIIB_GSTIN = ""

    Buyer_HIIB_GSTIN = Levenshtein.distance(QR_HIIB_GSTIN, response_HIIB_GSTIN)

    if Buyer_HIIB_GSTIN in range(1, 3):
        response["HIIB_GSTIN"] = QR_HIIB_GSTIN

        response = {
            key if key != "HIIB_GSTIN" else "QR_HIIB_GSTIN": value
            for key, value in response.items()
        }

    if QR_IRN_NO is None:
        QR_IRN_NO = response_IRN_NO

    if response_IRN_NO is None:
        response_IRN_NO = ""

    IRN = Levenshtein.distance(QR_IRN_NO, response_IRN_NO)

    if IRN in range(1, 3):
        response["IRN"] = QR_IRN_NO

        response = {
            key if key != "IRN" else "QR_IRN_number": value
            for key, value in response.items()
        }

    distance = {
        "Seller Dealer GSTIN distance": Seller_Dealer_GSTIN,
        "Buyer HIIB GSTIN distance": Buyer_HIIB_GSTIN,
        "irn no distance": IRN,
    }

    return response, distance

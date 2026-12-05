import qrcode

def generate_qr(data, output_path):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4
    )

    qr.add_data(data)
    qr.make(fit=True)

    image = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    image.save(output_path)



import cv2

def read_qr(image_path):
    detector = cv2.QRCodeDetector()

    image = cv2.imread(image_path)

    if image is None:
        raise FileNotFoundError("Could not read the image.")

    data, points, _ = detector.detectAndDecode(image)

    if data:
        return data

    return None
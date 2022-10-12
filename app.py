# general imports
import os

# to delet full folder after download pdf successfully
import shutil

# importing flasks
from flask import Flask, render_template, request

# OpenCV for computer vision (vision related tasks)
import cv2

# to check and secure filename entered by user , "NEVER TRUST USER ENTERED DATA"
from werkzeug.utils import secure_filename

# module for converting pdf to image and make changes
from pdf2image import convert_from_path

# pillow for image processing
from PIL import Image, ImageFilter

# to convert multiple images into single pdf file
from fpdf import FPDF

# pytesseract for text detection in image
import pytesseract

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(app.root_path, 'static')

#storing name of images that we have processed
image_list = []

def blur_image(*cord_list, main_image, jpeg_file_name):
    for cords in cord_list:
        for cord in cords:
            for i in range(len(cords)):
                cropped_image = main_image.crop((cord[0], cord[1], int(cord[2]) + 1275, cord[3]))
                blurred_image = cropped_image.filter(ImageFilter.GaussianBlur(radius=8))
                main_image.paste(blurred_image, (cord[0], cord[1], int(cord[2]) + 1275, cord[3]))
                main_image.save(os.path.join(app.root_path, UPLOAD_FOLDER, 'pages', jpeg_file_name))
                main_image.convert('RGB')
                image_list.append(jpeg_file_name)
                return image_list

@app.route('/')
def index():
    if os.path.exists(os.path.join(app.root_path, UPLOAD_FOLDER, 'pages')):
        shutil.rmtree(os.path.join(app.root_path, UPLOAD_FOLDER, 'pages'))
        print('pages removed')
    os.mkdir(os.path.join(app.root_path, UPLOAD_FOLDER, 'pages'))
    print("home page reloaded")
    return render_template('index.html')


@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':

        # making new directory every time user upload pdf...this directory will be deleted after user download the pdf for user's privacy reason
        file = request.files['file']
        file_name = secure_filename(file.filename)
        file.save(file_name)
        fname = file.filename
        path = f'{fname}'
        img_file = path.replace(".pdf", "")
        images = convert_from_path(path, poppler_path="poppler-0.68.0/bin")
        count = 1
        for page in range(len(images)):
            jpeg_file = img_file + str(count) + ".jpeg"
            images[page].save(os.path.join(app.root_path, UPLOAD_FOLDER, 'pages', jpeg_file))

            path_to_tesseract = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
            image_path = os.path.join(UPLOAD_FOLDER + '\pages', img_file + str(count) + ".jpeg")

            main_image = Image.open(image_path)
            pytesseract.pytesseract.tesseract_cmd = path_to_tesseract

            x1, y1, x2, y2 = 0, 0, 0, 0
            cordinate = (x1, y1, x2, y2)
            collected_cordinates = []

            img = cv2.imread(image_path)
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

            ## Detecting Words
            boxes = pytesseract.image_to_data(img, lang="eng+guj")
    
            # code to make boxes around every workds
            for i, b in enumerate(boxes.splitlines()):
                if i != 0:
                    b = b.split()

                    if len(b) == 12:
                        x, y = int(b[6]), int(b[7])
                        # print(b[11])   #printing full data

                        if "Survey/" in b[11] and count == 1:
                            x1, y1 = int(b[6]), int(b[7])
                            x2, y2 = x1 + 1275, y1 + 980
                            cordinates = int(x1), int(y1), int(x2), int(y2)
                            collected_cordinates.append(cordinates)
                            blur_image(collected_cordinates, main_image=main_image, jpeg_file_name=jpeg_file)
                            collected_cordinates.clear()

                        elif "(રીમાર્ક્સ)" in b[11] and count == 1:
                            x2, y2 = int(b[6]), int(b[7])
                            cordinates = int(x1), int(y1), int(x2) + 1275, int(y2)
                            collected_cordinates.append(cordinates)
                            blur_image(collected_cordinates, main_image=main_image, jpeg_file_name=jpeg_file)
                            collected_cordinates.clear()

                        elif "(રીમાર્ક્સ)" in b[11] and count == 2:
                            x1, y1 = 100, 171
                            x2, y2 = int(b[6]), int(b[7])
                            cordinates = int(x1), int(y1), int(x2) + 1275, int(y2)
                            collected_cordinates.append(cordinates)
                            blur_image(collected_cordinates, main_image=main_image, jpeg_file_name=jpeg_file)
                            collected_cordinates.clear()

                        elif "Ownership" in b[11] and count == 2:
                            # print(b[11] , "    " , count)  # printing full data
                            x1, y1 = int(b[6]), int(b[7]) + 30
                            x2 = 1540 - x1
                            y2 = y1 + 1150
                            cordinates = int(x1), int(y1), int(x2), int(y2)
                            collected_cordinates.append(cordinates)
                            blur_image(collected_cordinates, main_image=main_image, jpeg_file_name=jpeg_file)
                            collected_cordinates.clear()

                        if "અહીં" in b[11] and count == 3:
                            x1, y1 = 100, 171
                            x2, y2 = int(b[6]), int(b[7]) - 190
                            cordinates = int(x1), int(y1), int(x2) + 1275, int(y2)
                            collected_cordinates.append(cordinates)
                            blur_image(collected_cordinates, main_image=main_image, jpeg_file_name=jpeg_file)
                            collected_cordinates.clear()
            count += 1

        pdf = FPDF()
        pdf.set_auto_page_break(0)
        pdf_file_name = img_file + ".pdf"

        # removing duplicate photos from pdf and making list of images out of them.
        images = []
        [images.append(x) for x in image_list if x not in images]
        for image in images:
            pdf.add_page()
            pdf.image(os.path.join(app.root_path, UPLOAD_FOLDER, "pages", image), w=200, h=260)
        pdf.output(os.path.join(app.root_path, UPLOAD_FOLDER, 'pages', pdf_file_name), "F")
        images.clear()
        image_list.clear()
        submit = True

        return render_template("index.html", submit=submit, path=f"static/pages/{pdf_file_name}")

if __name__ == '__main__':
    app.run(debug=True)

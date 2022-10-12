import cv2
import pytesseract

path_to_tesseract = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
pytesseract.pytesseract.tesseract_cmd = path_to_tesseract

img = cv2.imread("1022.jpeg")
img = cv2.cvtColor(img , cv2.COLOR_BGR2RGB)

## Detecting Words
hImg , wImg,_ = img.shape
boxes = pytesseract.image_to_data(img , lang="eng+guj")

for x,b in enumerate(boxes.splitlines()):
    if x!=0:
        b = b.split()
        # print(b)
        if len(b)==12:
            x,y,w,h = int(b[6]) , int(b[7]) , int(b[8]) , int(b[9])
            # cv2.rectangle(img , (x,y) , (w+x ,h+y) ,(0,0,255) , 1)

            if "Ownership" in b[11]:
                print("Survey COordinate : ",b[6] , b[7])
                break

            # elif "(રીમાર્ક્સ)" in b[11]:
            #     print("Remarks Coordinates : ", b[6] ,  b[7])
            #     break




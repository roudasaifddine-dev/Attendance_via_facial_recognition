import cv2

image = cv2.imread('photo.jpg')

gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

print(f'BGR  : {image.shape}  (OpenCV par défaut)')
print(f'Gris : {gris.shape}   (1 canal)')
print(f'RGB  : {rgb.shape}   (pour face_recognition)')

import cv2

image = cv2.imread('photo.jpg')

petite = cv2.resize(image, (0, 0), fx=0.35, fy=0.35)
moitie = cv2.resize(image, (0, 0), fx=0.5, fy=0.5)
large = cv2.resize(image, (1280, 720))

print(f'Original  : {image.shape}')
print(f'35%       : {petite.shape}')
print(f'50%       : {moitie.shape}')
print(f'1280x720  : {large.shape}')

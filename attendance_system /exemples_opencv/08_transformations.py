import cv2

image = cv2.imread('photo.jpg')

flou = cv2.GaussianBlur(image, (15, 15), 0)
contours = cv2.Canny(image, 100, 200)
miroir = cv2.flip(image, 0)
rotation = cv2.rotate(image, cv2.ROTATE_90_CLOCKWISE)

cv2.imwrite('flou.jpg', flou)
cv2.imwrite('contours.jpg', contours)
cv2.imwrite('miroir.jpg', miroir)
cv2.imwrite('rotation.jpg', rotation)
print('4 transformations sauvegardées : flou, contours, miroir, rotation')

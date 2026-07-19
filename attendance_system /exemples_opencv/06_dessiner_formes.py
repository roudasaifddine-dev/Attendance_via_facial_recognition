import cv2

image = cv2.imread('photo.jpg')
h, w = image.shape[:2]

cv2.rectangle(image, (50, 50), (200, 200), (0, 255, 0), 3)
cv2.line(image, (0, 0), (w, h), (0, 0, 255), 2)
cv2.putText(image, 'OpenCV', (20, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)

cv2.imwrite('photo_formes.jpg', image)
print('Rectangle vert, cercle bleu, ligne rouge, texte blanc')
print('Sauvegardé : photo_formes.jpg')

import cv2

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
success, frame = camera.read()
camera.release()

if success:
    cv2.imwrite('photo.jpg', frame)
    print('Image sauvegardée : photo.jpg')
    print(f'Dimensions : {frame.shape}')

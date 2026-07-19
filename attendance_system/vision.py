"""Tout ce qui touche à la caméra et à la détection/reconnaissance de visages."""

import sys
import numpy as np
import cv2
import face_recognition

PREVIEW_SCALE = 0.35
MATCH_THRESHOLD = 0.6


def open_camera(source):
    """Ouvre une caméra locale (index) ou un flux réseau (URL).

    Le backend DirectShow (cv2.CAP_DSHOW) n'existe que sous Windows ; on ne
    l'utilise donc que sur cette plateforme et on laisse OpenCV choisir le
    backend par défaut ailleurs (macOS/Linux), sinon l'ouverture échoue
    silencieusement sur Mac.
    """
    is_local_index = isinstance(source, int) or (isinstance(source, str) and source.isdigit())
    if is_local_index:
        index = int(source)
        if sys.platform.startswith('win'):
            cam = cv2.VideoCapture(index, cv2.CAP_DSHOW)
        else:
            cam = cv2.VideoCapture(index)
    else:
        cam = cv2.VideoCapture(source)

    if not cam.isOpened():
        return None
    return cam


def grab_preview_frame(cam):
    """Lit une image et la renvoie réduite (pour accélérer la détection)."""
    ok, frame = cam.read()
    if not ok:
        return None
    return cv2.resize(frame, (0, 0), fx=PREVIEW_SCALE, fy=PREVIEW_SCALE)


def _boost_if_dark(rgb_image):
    if rgb_image.mean() >= 80:
        return rgb_image
    gamma = 1.6
    inv_gamma = 1.0 / gamma
    lookup = np.array([(v / 255.0) ** inv_gamma * 255 for v in range(256)]).astype('uint8')
    return cv2.LUT(rgb_image, lookup)


def locate_faces(bgr_frame):
    """Cherche des visages, en testant l'éclairage puis plusieurs rotations si besoin."""
    rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
    rgb = _boost_if_dark(rgb)

    boxes = face_recognition.face_locations(rgb, model='hog')
    used_image = rgb
    if not boxes:
        boxes = face_recognition.face_locations(rgb, model='cnn', number_of_times_to_upsample=0)

    if not boxes:
        for turns in (1, 2, 3):
            rotated = np.ascontiguousarray(np.rot90(rgb, k=turns))
            boxes = face_recognition.face_locations(rotated, model='hog')
            if not boxes:
                boxes = face_recognition.face_locations(rotated, model='cnn', number_of_times_to_upsample=0)
            if boxes:
                used_image = rotated
                break

    return boxes, used_image


def encode_faces(rgb_image, boxes):
    return face_recognition.face_encodings(rgb_image, boxes)


def match_against_db(known_encodings, known_names, live_encodings):
    """Associe chaque encodage détecté au nom connu le plus proche (ou 'Unknown')."""
    matches = []
    for live_vector in live_encodings:
        gaps = face_recognition.face_distance(known_encodings, live_vector)
        closest = int(gaps.argmin())
        if gaps[closest] < MATCH_THRESHOLD:
            matches.append(known_names[closest])
        else:
            matches.append('Unknown')
    return matches


def paint_boxes(frame, boxes, labels, scale=1.0):
    """Dessine les rectangles + noms sur l'image (utilisé par le mode CLI)."""
    for (top, right, bottom, left), label in zip(boxes, labels):
        top, right, bottom, left = (int(top * scale), int(right * scale), int(bottom * scale), int(left * scale))
        color = (0, 0, 255) if label == 'Unknown' else (0, 255, 0)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        cv2.putText(frame, label, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    return frame


def close_camera(cam):
    cam.release()

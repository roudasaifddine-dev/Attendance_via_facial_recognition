"""Construction et persistance de la base des visages connus (encodages)."""

import os
import pickle
import numpy as np
import face_recognition

DB_FILE = 'encodings.pkl'


def _encode_any_orientation(image):
    """Essaie d'encoder un visage en testant l'image à 0/90/180/270 degrés."""
    for turns in range(4):
        candidate = image if turns == 0 else np.ascontiguousarray(np.rot90(image, k=turns))
        found = face_recognition.face_encodings(candidate)
        if found:
            return found[0]
    return None


def build_database(photos_root='raw_photos'):
    """Parcourt raw_photos/<nom>/*.jpg et construit {encodings: [...], names: [...]}."""
    encodings = []
    names = []
    if not os.path.isdir(photos_root):
        return {'encodings': encodings, 'names': names}

    for person in sorted(os.listdir(photos_root)):
        person_dir = os.path.join(photos_root, person)
        if not os.path.isdir(person_dir):
            continue
        for filename in sorted(os.listdir(person_dir)):
            if not filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue
            path = os.path.join(person_dir, filename)
            image = face_recognition.load_image_file(path)
            vector = _encode_any_orientation(image)
            if vector is not None:
                encodings.append(vector)
                names.append(person)
                break  # une seule photo suffit par étudiant
    return {'encodings': encodings, 'names': names}


def persist(data, path=DB_FILE):
    with open(path, 'wb') as fh:
        pickle.dump(data, fh)


def fetch(path=DB_FILE):
    if not os.path.isfile(path):
        return None
    with open(path, 'rb') as fh:
        return pickle.load(fh)


def ensure_loaded(photos_root='raw_photos'):
    """Charge la base si elle existe déjà, sinon la construit une première fois."""
    data = fetch()
    if data is None:
        data = build_database(photos_root)
        persist(data)
    return data

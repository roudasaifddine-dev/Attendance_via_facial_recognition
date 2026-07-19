"""Petit script en ligne de commande pour tester la reconnaissance sans passer
par l'interface graphique : charge la base, ouvre la caméra, essaie de
reconnaître un visage pendant quelques secondes, et marque la présence."""

import sys
import time

import face_db
import storage
import vision

STEPS_TOTAL = 5
MAX_ATTEMPTS = 20
CAMERA_SOURCE = '0'


def banner(text):
    line = '=' * 50
    print(line)
    print(f'  {text}')
    print(line)


def step(n, text):
    print(f'[{n}/{STEPS_TOTAL}] {text}')


def load_known_faces():
    step(1, 'Chargement des encodages...')
    data = face_db.fetch()
    if data is None or len(data['encodings']) == 0:
        print('  ERREUR : aucun encodage trouvé !')
        print("  Lancez : python3 -c 'import face_db; face_db.ensure_loaded()'")
        sys.exit(1)
    print(f"  OK - {len(data['names'])} étudiant(s) : {data['names']}")
    print()
    return data


def open_test_camera():
    step(2, 'Connexion à la caméra...')
    cam = vision.open_camera(CAMERA_SOURCE)
    if cam is None:
        print('  ERREUR : connexion impossible !')
        print(f'  Source : {CAMERA_SOURCE}')
        sys.exit(1)
    print('  OK - Caméra connectée')
    print()
    return cam


def search_for_a_face(cam, known):
    step(3, 'Recherche de votre visage... (jusqu\'à ~15 secondes)')
    print('  Assurez-vous que votre visage est bien visible face à la caméra !')
    print()

    for attempt in range(1, MAX_ATTEMPTS + 1):
        frame = vision.grab_preview_frame(cam)
        if frame is None:
            continue
        boxes, rgb = vision.locate_faces(frame)
        if not boxes:
            if attempt == 1 or attempt % 4 == 0:
                print(f'  Essai {attempt} : aucun visage détecté...')
            continue

        encodings = vision.encode_faces(rgb, boxes)
        labels = vision.match_against_db(known['encodings'], known['names'], encodings)
        if labels[0] != 'Unknown':
            print(f'  Essai {attempt} : TROUVÉ -> {labels[0]}')
            return labels[0]

        import face_recognition
        gaps = face_recognition.face_distance(known['encodings'], encodings[0])
        closest = min(gaps) if len(gaps) > 0 else 999
        print(f'  Essai {attempt} : visage inconnu (distance minimale : {closest:.3f}, il faut < 0.6)')

    return None


def report_and_save(name):
    step(4, 'Résultat :')
    if not name:
        print("  ÉCHEC - Aucun visage reconnu après plusieurs essais.")
        print()
        print('PISTES DE DÉPANNAGE :')
        print('  1. Vérifiez que votre visage est bien éclairé et face à la caméra')
        print("  2. Votre visage doit occuper au moins 1/4 de l'image")
        print('  3. Vérifiez que la caméra affiche bien votre visage')
        print('  4. Les photos utilisées pour les encodages doivent être nettes')
        return

    print(f'  RECONNU comme : {name}')
    print()
    step(5, 'Enregistrement de la présence...')
    log_path = storage.todays_log_path()
    if name in storage.already_marked(log_path):
        print(f'  {name} était déjà marqué présent aujourd\'hui.')
        print(f'  Fichier : {log_path}')
    else:
        storage.append_presence(name, log_path)
        print(f'  Marqué PRÉSENT : {name}')
        print(f'  Sauvegardé dans : {log_path}')


def main():
    banner('TEST DU SYSTÈME DE PRÉSENCE')
    print()
    known = load_known_faces()
    cam = open_test_camera()
    try:
        found = search_for_a_face(cam, known)
    finally:
        vision.close_camera(cam)
    print()
    report_and_save(found)
    print()
    banner('TEST TERMINÉ')


if __name__ == '__main__':
    main()

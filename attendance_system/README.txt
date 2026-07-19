=======================================================
  SYSTEME DE PRESENCE PAR RECONNAISSANCE FACIALE
=======================================================

Marque les presences des etudiants avec la camera
et la reconnaissance faciale.


COMMENT INSTALLER (macOS / Apple Silicon)
------------------------------------------

1. Installer Python 3.11 via Homebrew:
   brew install python@3.11

2. Ouvrir le dossier dans VSCode
   File > Open Folder > selectionner ce dossier

3. Ouvrir un terminal dans VSCode
   Terminal > New Terminal

4. Creer l'environnement virtuel avec Python 3.11:
   /opt/homebrew/bin/python3.11 -m venv venv

5. Activer l'environnement:
   source venv/bin/activate

6. Installer les dependances:
   pip install -r requirements.txt

   Cette etape peut prendre 5-10 minutes (compilation de dlib).

7. Autoriser l'acces camera:
   Reglages Systeme > Confidentialite et securite > Camera
   Activer l'acces pour Terminal (ou VS Code).


COMMENT INSTALLER (Windows)
---------------------------

1. Installer Python 3.11
   https://www.python.org/downloads/
   Pendant l'install, cocher "Add Python to PATH"

2. Ouvrir le dossier dans VSCode
   File > Open Folder > selectionner ce dossier

3. Ouvrir un terminal dans VSCode
   Terminal > New Terminal

4. Creer l'environnement virtuel:
   python -m venv venv

5. Activer l'environnement:
   venv\Scripts\activate

6. Installer les dependances:
   pip install -r requirements.txt


COMMENT UTILISER
----------------

1. Lancer le programme:
   python main.py

2. Ajouter des etudiants:
   - Entrer le nom de l'etudiant
   - Cliquer "Selectionner Images" et choisir 3 a 5 photos
   - Les photos doivent montrer le visage de face, bien eclaire
   - Cliquer "Enregistrer"

3. Mettre a jour les encodages:
   - Cliquer "Mettre a Jour" dans la section 2
   - Ce bouton genere les signatures des visages

4. Prendre les presences:
   - Verifier que la camera est bien "0" (webcam de l'ordinateur)
   - Cliquer "Demarrer"
   - Les visages reconnus sont marques presents automatiquement

5. Les fiches de presence sont dans:
   attendance_records/


STRUCTURE DES DOSSIERS
----------------------

raw_photos/          -> Mettez vos photos ici
  nom_etudiant/      -> Un dossier par etudiant
    photo1.jpg       -> 3 a 5 photos par etudiant
    photo2.jpg
    ...

attendance_records/  -> Fiches de presence generees (CSV)

exemples_opencv/     -> Scripts d'exemple OpenCV (optionnel)


SI CA NE MARCHE PAS
-------------------

- Verifier que la camera est branchee et autorisee (macOS: voir etape 7)

- Si le visage n'est pas reconnu:
  Meilleures photos : face bien eclairee, sans lunettes

- Si erreur "dlib" ou "face_recognition":
  pip uninstall dlib dlib-bin face-recognition -y
  pip install face-recognition dlib-bin

- Si erreur "pkg_resources":
  pip install "setuptools<81"

- Pour utiliser le telephone comme camera:
  Installer "IP Webcam" sur le telephone
  Entrer l'URL affichee dans le champ camera


FICHIERS
--------

main.py           -> Lance l'interface
gui.py            -> Interface graphique (FaceAttendanceWindow)
vision.py         -> Camera, detection et reconnaissance
face_db.py        -> Construction/sauvegarde des signatures faciales
storage.py        -> Dossiers d'etudiants + CSV des presences
quick_check.py    -> Test rapide en ligne de commande

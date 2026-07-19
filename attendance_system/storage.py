"""Fonctions d'accès disque : dossiers d'étudiants, fichiers CSV de présence."""

import os
import csv
from datetime import datetime

PHOTOS_ROOT = 'raw_photos'
RECORDS_ROOT = 'attendance_records'
VALID_EXT = ('.jpg', '.jpeg', '.png')


def list_person_folders(root=PHOTOS_ROOT):
    """Retourne la liste des noms de dossiers (= noms d'étudiants) sous root."""
    people = []
    if not os.path.isdir(root):
        return people
    for entry in sorted(os.listdir(root)):
        full = os.path.join(root, entry)
        if os.path.isdir(full):
            people.append(entry)
    return people


def list_photos(folder):
    """Retourne les chemins des images valides dans un dossier."""
    found = []
    for entry in sorted(os.listdir(folder)):
        if entry.lower().endswith(VALID_EXT):
            found.append(os.path.join(folder, entry))
    return found


def todays_log_path(root=RECORDS_ROOT):
    stamp = datetime.now().strftime('%Y-%m-%d')
    return os.path.join(root, f'attendance_{stamp}.csv')


def append_presence(name, csv_path):
    """Ajoute une ligne (nom, date, heure) au CSV du jour, en créant l'en-tête si besoin."""
    day = datetime.now().strftime('%Y-%m-%d')
    hour = datetime.now().strftime('%H:%M:%S')
    needs_header = not os.path.isfile(csv_path)
    os.makedirs(os.path.dirname(csv_path) or '.', exist_ok=True)
    with open(csv_path, mode='a', newline='') as fh:
        writer = csv.writer(fh)
        if needs_header:
            writer.writerow(['Name', 'Date', 'Time'])
        writer.writerow([name, day, hour])


def already_marked(csv_path):
    """Renvoie la liste des noms déjà présents dans le CSV donné."""
    names = []
    if not os.path.isfile(csv_path):
        return names
    with open(csv_path, mode='r') as fh:
        reader = csv.reader(fh)
        next(reader, None)  # en-tête
        for row in reader:
            if row:
                names.append(row[0])
    return names

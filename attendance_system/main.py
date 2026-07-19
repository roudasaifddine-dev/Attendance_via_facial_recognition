"""Point d'entrée : lance l'interface graphique du système de présence."""

from gui import FaceAttendanceWindow


def main():
    window = FaceAttendanceWindow()
    window.run()


if __name__ == '__main__':
    main()

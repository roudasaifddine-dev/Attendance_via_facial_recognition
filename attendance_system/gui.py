"""Interface graphique Tkinter du système de présence par reconnaissance faciale."""

import os
import shutil
import time
import tkinter as tk
from tkinter import filedialog, messagebox

import cv2
from PIL import Image, ImageTk

import storage
import face_db
import vision

WINDOW_TITLE = 'Présences — Reconnaissance Faciale'
WINDOW_SIZE = '1040x700'
WINDOW_MIN_SIZE = (940, 620)

# Palette
BG_APP = '#0F172A'
BG_CARD = '#273548'
BG_HEADER = '#111827'
TEXT_MAIN = '#E2E8F0'
TEXT_MUTED = '#94A3B8'
ACCENT = '#38BDF8'
COLOR_SUCCESS = '#34D399'
COLOR_DANGER = '#F87171'
COLOR_WARNING = '#FBBF24'

FONT_TITLE = ('Helvetica Neue', 18, 'bold')
FONT_SECTION = ('Helvetica Neue', 12, 'bold')
FONT_BODY = ('Helvetica Neue', 10)
FONT_MONO = ('Menlo', 10)

MIN_PHOTOS = 3
MAX_PHOTOS = 5
PREVIEW_W, PREVIEW_H = 340, 255


def _pill_button(parent, text, command, color, width=16, state='normal'):
    """Bouton plat avec padding généreux (style 'pill')."""
    return tk.Button(
        parent, text=text, command=command, state=state,
        bg=color, fg='#0B1220', activebackground=color, activeforeground='#0B1220',
        font=('Helvetica Neue', 10, 'bold'), relief='flat', bd=0,
        width=width, pady=8, cursor='hand2',
    )


class FaceAttendanceWindow:
    """Fenêtre principale : sidebar (inscription + base) + zone de session à droite."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title(WINDOW_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.minsize(*WINDOW_MIN_SIZE)
        self.root.configure(bg=BG_APP)

        self.pending_photos = []
        self.cam_handle = None
        self.today_names = []
        self.tick_count = 0

        self.face_data = face_db.ensure_loaded()

        self._draw_header()

        body = tk.Frame(self.root, bg=BG_APP)
        body.pack(fill='both', expand=True, padx=18, pady=(0, 18))
        body.columnconfigure(0, weight=0, minsize=300)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        sidebar = tk.Frame(body, bg=BG_APP)
        sidebar.grid(row=0, column=0, sticky='nsew', padx=(0, 16))

        main_area = tk.Frame(body, bg=BG_APP)
        main_area.grid(row=0, column=1, sticky='nsew')

        self._draw_enroll_panel(sidebar)
        self._draw_database_panel(sidebar)
        self._draw_session_panel(main_area)

    # ------------------------------------------------------------------
    # En-tête
    # ------------------------------------------------------------------
    def _draw_header(self):
        header = tk.Frame(self.root, bg=BG_HEADER, height=64)
        header.pack(fill='x', side='top')
        header.pack_propagate(False)

        tk.Label(header, text='◈  Présences par Reconnaissance Faciale',
                 bg=BG_HEADER, fg=TEXT_MAIN, font=FONT_TITLE, padx=20).pack(side='left')
        tk.Label(header, text='Étudiants · Encodages · Session live',
                 bg=BG_HEADER, fg=TEXT_MUTED, font=FONT_BODY, padx=20).pack(side='right')

    @staticmethod
    def _card(parent, title):
        outer = tk.Frame(parent, bg=BG_CARD, highlightbackground='#334155',
                          highlightthickness=1, bd=0)
        outer.pack(fill='x', pady=(0, 16))
        tk.Label(outer, text=title, bg=BG_CARD, fg=ACCENT, font=FONT_SECTION,
                 anchor='w', padx=16).pack(fill='x', pady=(12, 4))
        inner = tk.Frame(outer, bg=BG_CARD, padx=16)
        inner.pack(fill='x', pady=(0, 16))
        return inner

    # ------------------------------------------------------------------
    # Panneau : inscription
    # ------------------------------------------------------------------
    def _draw_enroll_panel(self, parent):
        inner = self._card(parent, '① Enregistrer un Étudiant')

        tk.Label(inner, text='Nom', bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY,
                 anchor='w').pack(fill='x')
        self.entry_name = tk.Entry(inner, font=FONT_BODY, bg='#0F172A', fg=TEXT_MAIN,
                                    insertbackground=TEXT_MAIN, relief='flat')
        self.entry_name.pack(fill='x', ipady=6, pady=(4, 12))

        _pill_button(inner, 'Sélectionner Images (3–5)', self._pick_photos,
                     '#334155', width=22).pack(anchor='w')
        self.lbl_photo_count = tk.Label(inner, text='Aucune image sélectionnée',
                                         bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY, anchor='w')
        self.lbl_photo_count.pack(fill='x', pady=(8, 12))

        _pill_button(inner, "Enregistrer l'étudiant", self._save_student,
                     COLOR_SUCCESS, width=22).pack(fill='x')

    # ------------------------------------------------------------------
    # Panneau : base des visages
    # ------------------------------------------------------------------
    def _draw_database_panel(self, parent):
        inner = self._card(parent, '② Encodages Faciaux')

        total = len(self.face_data['names']) if self.face_data else 0
        self.lbl_known_count = tk.Label(inner, text=f'{total} étudiant(s) connus',
                                         bg=BG_CARD, fg=TEXT_MAIN, font=('Helvetica Neue', 14, 'bold'),
                                         anchor='w')
        self.lbl_known_count.pack(fill='x', pady=(4, 12))

        _pill_button(inner, 'Mettre à jour la base', self._rebuild_database,
                     ACCENT, width=22).pack(fill='x')

    # ------------------------------------------------------------------
    # Panneau : session de présence
    # ------------------------------------------------------------------
    def _draw_session_panel(self, parent):
        outer = tk.Frame(parent, bg=BG_CARD, highlightbackground='#334155',
                          highlightthickness=1)
        outer.pack(fill='both', expand=True)
        tk.Label(outer, text='③ Prendre les Présences', bg=BG_CARD, fg=ACCENT,
                 font=FONT_SECTION, anchor='w', padx=16).pack(fill='x', pady=(12, 4))

        box = tk.Frame(outer, bg=BG_CARD, padx=16)
        box.pack(fill='both', expand=True, pady=(0, 16))

        top_row = tk.Frame(box, bg=BG_CARD)
        top_row.pack(fill='x', pady=(0, 10))
        tk.Label(top_row, text='Caméra', bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY).pack(side='left')
        self.entry_camera = tk.Entry(top_row, width=18, font=FONT_BODY, bg='#0F172A',
                                      fg=TEXT_MAIN, insertbackground=TEXT_MAIN, relief='flat')
        self.entry_camera.insert(0, '0')
        self.entry_camera.pack(side='left', padx=10, ipady=4)

        self.btn_start = _pill_button(top_row, 'Démarrer', self._begin_session, COLOR_SUCCESS, width=12)
        self.btn_start.pack(side='left', padx=4)
        self.btn_stop = _pill_button(top_row, 'Arrêter', self._end_session, COLOR_DANGER, width=12,
                                      state='disabled')
        self.btn_stop.pack(side='left', padx=4)
        _pill_button(top_row, "Réinit. jour", self._wipe_today, COLOR_WARNING, width=12).pack(side='left', padx=4)

        self.lbl_status = tk.Label(box, text='Prêt', bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY, anchor='w')
        self.lbl_status.pack(fill='x', pady=(0, 10))

        content = tk.Frame(box, bg=BG_CARD)
        content.pack(fill='both', expand=True)
        content.columnconfigure(0, weight=0)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        preview_wrap = tk.Frame(content, bg='#000000', width=PREVIEW_W, height=PREVIEW_H)
        preview_wrap.grid(row=0, column=0, sticky='n', padx=(0, 12))
        preview_wrap.pack_propagate(False)
        self.lbl_preview = tk.Label(preview_wrap, bg='#000000')
        self.lbl_preview.pack(fill='both', expand=True)

        log_wrap = tk.Frame(content, bg='#0F172A')
        log_wrap.grid(row=0, column=1, sticky='nsew')
        self.txt_log = tk.Text(log_wrap, state='disabled', bg='#0F172A', fg=TEXT_MAIN,
                                font=FONT_MONO, relief='flat', padx=10, pady=8, wrap='word')
        self.txt_log.pack(side='left', fill='both', expand=True)
        scroll = tk.Scrollbar(log_wrap, command=self.txt_log.yview)
        scroll.pack(side='right', fill='y')
        self.txt_log.config(yscrollcommand=scroll.set)

        self.lbl_frame_counter = tk.Label(box, text='Images : 0', bg=BG_CARD, fg=TEXT_MUTED,
                                           font=FONT_BODY, anchor='w')
        self.lbl_frame_counter.pack(fill='x', pady=(10, 0))

    # ------------------------------------------------------------------
    # Panneau 1 : inscription
    # ------------------------------------------------------------------
    def _pick_photos(self):
        chosen = filedialog.askopenfilenames(
            title='Sélectionnez 3-5 images',
            filetypes=[('Images', ('*.jpg', '*.jpeg', '*.png'))],
        )
        if not chosen:
            return
        for path in chosen:
            if path not in self.pending_photos:
                self.pending_photos.append(path)
        if len(self.pending_photos) > MAX_PHOTOS:
            self.pending_photos = self.pending_photos[:MAX_PHOTOS]
            messagebox.showwarning('Limite', f'Maximum {MAX_PHOTOS} images. Les {MAX_PHOTOS} premières ont été gardées.')
        self.lbl_photo_count.config(text=f'{len(self.pending_photos)} image(s) sélectionnée(s)', fg=COLOR_SUCCESS)

    def _save_student(self):
        name = self.entry_name.get().strip()
        if not name:
            messagebox.showerror('Erreur', 'Veuillez entrer un nom.')
            return
        if len(self.pending_photos) < MIN_PHOTOS:
            messagebox.showerror('Erreur', f'Sélectionnez au moins {MIN_PHOTOS} images.')
            return
        if len(self.pending_photos) > MAX_PHOTOS:
            messagebox.showerror('Erreur', f'Sélectionnez au maximum {MAX_PHOTOS} images.')
            return

        dest_dir = os.path.join(storage.PHOTOS_ROOT, name)
        os.makedirs(dest_dir, exist_ok=True)
        for src in self.pending_photos:
            shutil.copy(src, os.path.join(dest_dir, os.path.basename(src)))

        messagebox.showinfo('Succès', f"Étudiant '{name}' enregistré avec {len(self.pending_photos)} images !")
        self.entry_name.delete(0, tk.END)
        self.pending_photos = []
        self.lbl_photo_count.config(text='Aucune image sélectionnée', fg=TEXT_MUTED)
        self._rebuild_database()

    # ------------------------------------------------------------------
    # Panneau 2 : base des visages
    # ------------------------------------------------------------------
    def _rebuild_database(self):
        self.face_data = face_db.build_database()
        face_db.persist(self.face_data)
        total = len(self.face_data['names'])
        self.lbl_known_count.config(text=f'{total} étudiant(s) connus')
        messagebox.showinfo('Mis à jour', f'Encodages mis à jour. {total} étudiant(s) trouvé(s).')

    # ------------------------------------------------------------------
    # Panneau 3 : session de présence
    # ------------------------------------------------------------------
    def _begin_session(self):
        source = self.entry_camera.get().strip()
        if not source:
            messagebox.showerror('Erreur', 'Veuillez entrer une caméra.')
            return
        if not self.face_data or not self.face_data['encodings']:
            messagebox.showerror('Erreur', "Aucun encodage trouvé. Enregistrez d'abord un étudiant.")
            return

        self.cam_handle = vision.open_camera(source)
        if self.cam_handle is None:
            messagebox.showerror('Erreur', "Connexion à la caméra impossible.\nVérifiez l'URL et l'alimentation.")
            return

        log_path = storage.todays_log_path()
        self.today_names = storage.already_marked(log_path)
        self.btn_start.config(state='disabled')
        self.btn_stop.config(state='normal')
        self._append_log('Présence démarrée. Recherche de visages...')
        self._tick()

    def _tick(self):
        if self.cam_handle is None:
            return

        self.tick_count += 1
        self.lbl_status.config(text=f'Analyse image {self.tick_count}...', fg=ACCENT)
        self.lbl_frame_counter.config(text=f'Images : {self.tick_count}')
        self.root.update()

        started_at = time.time()
        frame = vision.grab_preview_frame(self.cam_handle)
        if frame is None:
            self._append_log('Image illisible. Vérifiez la caméra.')
            self._end_session()
            return

        boxes, rgb_frame = vision.locate_faces(frame)
        elapsed = time.time() - started_at

        labels = []
        if boxes:
            live_encodings = vision.encode_faces(rgb_frame, boxes)
            labels = vision.match_against_db(self.face_data['encodings'], self.face_data['names'], live_encodings)
            for label in labels:
                self._handle_detected_name(label)
        elif self.tick_count <= 1 or self.tick_count % 5 == 0:
            self.lbl_status.config(text=f'Aucun visage (image {self.tick_count}, {elapsed:.1f}s)', fg=TEXT_MUTED)

        self._render_preview(frame, boxes, labels)

        delay_ms = max(100, int(800 - elapsed * 1000))
        self.root.after(delay_ms, self._tick)

    def _handle_detected_name(self, label):
        if label == 'Unknown':
            self.lbl_status.config(text='Visage inconnu détecté', fg=COLOR_WARNING)
            return
        if label in self.today_names:
            self.lbl_status.config(text=f'Trouvé : {label} (déjà marqué)', fg=COLOR_SUCCESS)
            return
        log_path = storage.todays_log_path()
        storage.append_presence(label, log_path)
        self.today_names.append(label)
        self._append_log(f'Présent : {label}')
        self.lbl_status.config(text=f'Trouvé : {label} - Présent !', fg=COLOR_SUCCESS)

    def _render_preview(self, frame, boxes, labels):
        small = cv2.resize(frame, (PREVIEW_W, PREVIEW_H))
        y_ratio = PREVIEW_H / frame.shape[0]
        x_ratio = PREVIEW_W / frame.shape[1]
        for (top, right, bottom, left), label in zip(boxes, labels):
            top, right = int(top * y_ratio), int(right * x_ratio)
            bottom, left = int(bottom * y_ratio), int(left * x_ratio)
            color = (129, 230, 217) if label != 'Unknown' else (113, 130, 248)
            cv2.rectangle(small, (left, top), (right, bottom), color, 2)
            cv2.putText(small, label, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        preview_img = ImageTk.PhotoImage(image=Image.fromarray(rgb))
        self.lbl_preview.imgtk = preview_img  # référence gardée pour éviter le garbage collection
        self.lbl_preview.config(image=preview_img)

    def _end_session(self):
        if self.cam_handle is not None:
            vision.close_camera(self.cam_handle)
            self.cam_handle = None

        self.btn_start.config(state='normal')
        self.btn_stop.config(state='disabled')
        self.tick_count = 0
        self.lbl_status.config(text='Prêt', fg=TEXT_MUTED)
        self.lbl_frame_counter.config(text='Images : 0')
        self.lbl_preview.config(image='', bg='#000000')
        self._append_log('--- Arrêt ---')

        log_path = storage.todays_log_path()
        self.today_names = storage.already_marked(log_path)

        everyone = self.face_data['names'] if self.face_data else []
        present = [n for n in everyone if n in self.today_names]
        absent = [n for n in everyone if n not in self.today_names]

        self._append_log(f'Présent(s) : {len(present)}/{len(everyone)}')
        for n in present:
            self._append_log(f'  + {n}')
        for n in absent:
            self._append_log(f'  - {n}')

    def _wipe_today(self):
        log_path = storage.todays_log_path()
        if os.path.isfile(log_path):
            os.remove(log_path)
            self._append_log(f'Supprimé : {log_path}')
        self.today_names = []
        self._append_log('Présences du jour réinitialisées.')

    # ------------------------------------------------------------------
    # Divers
    # ------------------------------------------------------------------
    def _append_log(self, message):
        self.txt_log.config(state='normal')
        self.txt_log.insert(tk.END, message + '\n')
        self.txt_log.see(tk.END)
        self.txt_log.config(state='disabled')

    def run(self):
        self.root.mainloop()


# Alias conservé pour compatibilité avec d'anciens scripts / imports externes.
AttendanceApp = FaceAttendanceWindow

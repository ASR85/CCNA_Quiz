#!/usr/bin/env python3
import json
import os
import random
import sys
from datetime import datetime
import customtkinter as ctk
from tkinter import filedialog, messagebox

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

# avec pyinstaller, __file__ pointe dans un dossier temporaire, d'où ce test
if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(APP_DIR, "config.json")
HISTORY_FILE = os.path.join(APP_DIR, "historique.json")
NB_CHOICES = [10, 20, 30, 40, 50, 100]


# renvoie une liste/un dict vide si le fichier manque ou est cassé
def lire_json(path, expected_type):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, expected_type):
            return data
    except (OSError, ValueError):
        pass
    return expected_type()


def ecrire_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError as e:
        messagebox.showerror("Erreur", f"Sauvegarde impossible :\n{e}")


class CCNAQuizMaster(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("CCNA Quiz Master • v2.0")
        self.geometry("1024x768")
        self.minsize(1000, 650)

        self.profil = lire_json(CONFIG_FILE, dict)
        self.history = lire_json(HISTORY_FILE, list)
        self.all_questions = []
        self.session_questions = []
        self.user_answers = []
        self.current_index = 0
        self.score = 0

        self.tabview = ctk.CTkTabview(self, corner_radius=20)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=20)
        self.tab_home = self.tabview.add("Accueil")
        self.tab_stats = self.tabview.add("Statistiques")
        self.tab_profile = self.tabview.add("Profil")

        self.onglet_accueil()
        self.onglet_stats()
        self.onglet_profil()
        self.maj_accueil()

        if not self.profil:
            self.after(200, self.creer_profil)

    def sauver_profil(self):
        ecrire_json(CONFIG_FILE, self.profil)

    def sauver_historique(self):
        ecrire_json(HISTORY_FILE, self.history)

    # sous linux le grab_set plante si la fenêtre n'est pas encore affichée, on réessaie
    def bloquer_fenetre(self, window):
        if not window.winfo_exists():
            return
        try:
            window.grab_set()
        except Exception:
            window.after(100, lambda: self.bloquer_fenetre(window))

    # titre de la fenêtre + message de bienvenue
    def maj_accueil(self):
        prenom = self.profil.get("prenom", "")
        nom = self.profil.get("nom", "")
        self.title(f"CCNA Quiz Master • {prenom} {nom}" if prenom else "CCNA Quiz Master • v2.0")
        self.hello_label.configure(text=f"Bonjour {prenom or 'Utilisateur'}")

    def remplir_champs_profil(self):
        for entry, key in ((self.prenom_entry, "prenom"), (self.nom_entry, "nom")):
            entry.delete(0, "end")
            entry.insert(0, self.profil.get(key, ""))
        self.db_label.configure(text=self.profil.get("db_path") or "Non défini")

    # fenêtre du premier lancement
    def creer_profil(self):
        setup_win = ctk.CTkToplevel(self)
        setup_win.title("Création de Profil")
        setup_win.geometry("500x480")
        setup_win.transient(self)
        setup_win.after(200, lambda: self.bloquer_fenetre(setup_win))

        ctk.CTkLabel(
            setup_win,
            text="Bienvenue dans CCNA Quiz Master",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(pady=20)

        ctk.CTkLabel(setup_win, text="Prénom :").pack(anchor="w", padx=40)
        prenom_entry = ctk.CTkEntry(setup_win, width=400)
        prenom_entry.pack(pady=5, padx=40)

        ctk.CTkLabel(setup_win, text="Nom :").pack(anchor="w", padx=40)
        nom_entry = ctk.CTkEntry(setup_win, width=400)
        nom_entry.pack(pady=5, padx=40)

        path_var = ctk.StringVar()

        def choisir_fichier():
            file = filedialog.askopenfilename(
                parent=setup_win,
                initialdir=APP_DIR,
                filetypes=[("Fichiers JSON", "*.json")],
            )
            if file:
                path_var.set(file)

        ctk.CTkButton(
            setup_win,
            text="Choisir le fichier questions CCNA (.json)",
            command=choisir_fichier,
            width=400,
        ).pack(pady=20, padx=40)
        ctk.CTkLabel(
            setup_win, textvariable=path_var, text_color="lightblue", wraplength=440
        ).pack(pady=5)

        def valider_profil():
            prenom = prenom_entry.get().strip()
            nom = nom_entry.get().strip()
            if not (prenom and nom and path_var.get()):
                messagebox.showerror("Erreur", "Tous les champs sont obligatoires !")
                return
            self.profil = {"prenom": prenom, "nom": nom, "db_path": path_var.get()}
            self.sauver_profil()
            self.maj_accueil()
            self.remplir_champs_profil()
            setup_win.destroy()
            messagebox.showinfo("Succès", f"Profil créé pour {prenom} !")

        ctk.CTkButton(
            setup_win,
            text="Créer mon profil",
            command=valider_profil,
            fg_color="green",
            height=40,
            font=ctk.CTkFont(size=16),
        ).pack(pady=20)

    # --- Accueil ---
    def onglet_accueil(self):
        frame = ctk.CTkFrame(self.tab_home)
        frame.pack(fill="both", expand=True, padx=30, pady=30)

        self.hello_label = ctk.CTkLabel(
            frame, text="", font=ctk.CTkFont(size=28, weight="bold")
        )
        self.hello_label.pack(pady=(0, 10))

        ctk.CTkLabel(
            frame, text="Prêt à progresser en CCNA ?", font=ctk.CTkFont(size=18)
        ).pack(pady=10)

        ctk.CTkLabel(
            frame, text="Nombre de questions :", font=ctk.CTkFont(size=16)
        ).pack(anchor="w", pady=(30, 8))

        self.nb_var = ctk.IntVar(value=20)
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(pady=10)

        self.nb_buttons = {}
        for v in NB_CHOICES:
            btn = ctk.CTkButton(
                btn_frame,
                text=str(v),
                width=60,
                height=40,
                fg_color="blue" if v == 20 else "gray20",
                command=lambda x=v: self.choisir_nombre(x),
            )
            btn.pack(side="left", padx=5)
            self.nb_buttons[v] = btn

        ctk.CTkButton(
            frame,
            text="LANCER LE QUIZ",
            height=60,
            font=ctk.CTkFont(size=20, weight="bold"),
            command=self.lancer_quiz,
        ).pack(pady=40, padx=100, fill="x")

        self.last_score_label = ctk.CTkLabel(frame, text="", font=ctk.CTkFont(size=16))
        self.last_score_label.pack(pady=20)
        self.afficher_dernier_score()

    def choisir_nombre(self, n):
        self.nb_var.set(n)
        for v, btn in self.nb_buttons.items():
            btn.configure(fg_color="blue" if v == n else "gray20")

    # on relit le JSON à chaque fois, pratique si j'ajoute des questions
    def lancer_quiz(self):
        if not self.profil.get("db_path"):
            self.creer_profil()
            return
        try:
            path = os.path.join(APP_DIR, self.profil["db_path"])
            with open(path, "r", encoding="utf-8-sig") as f:
                self.all_questions = json.load(f)
        except Exception as e:
            messagebox.showerror(
                "Erreur", f"Impossible de charger le fichier JSON :\n{e}"
            )
            return

        if not self.all_questions:
            messagebox.showerror("Erreur", "Le fichier JSON ne contient aucune question.")
            return

        nb = min(self.nb_var.get(), len(self.all_questions))
        self.session_questions = random.sample(self.all_questions, nb)
        self.user_answers = [None] * nb
        self.current_index = 0
        self.score = 0

        self.quiz_window = ctk.CTkToplevel(self)
        self.quiz_window.title("Quiz CCNA en cours")
        self.quiz_window.geometry("1280x800")
        self.quiz_window.after(200, lambda w=self.quiz_window: self.bloquer_fenetre(w))
        self.afficher_question()

    # on vide la fenêtre et on redessine tout
    def afficher_question(self):
        for widget in self.quiz_window.winfo_children():
            widget.destroy()

        q = self.session_questions[self.current_index]

        header = ctk.CTkFrame(self.quiz_window, height=80)
        header.pack(fill="x", padx=20, pady=20)
        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text=f"Question {self.current_index + 1} / {len(self.session_questions)}",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).pack(side="left", padx=20)

        prog_bar = ctk.CTkProgressBar(header, width=500)
        prog_bar.set(self.current_index / len(self.session_questions))
        prog_bar.pack(side="left", padx=20, fill="x", expand=True)

        # boutons placés avant la question sinon ils sortent de l'écran
        nav = ctk.CTkFrame(self.quiz_window)
        nav.pack(side="bottom", fill="x", padx=40, pady=20)

        q_frame = ctk.CTkScrollableFrame(self.quiz_window)
        q_frame.pack(fill="both", expand=True, padx=40, pady=20)

        ctk.CTkLabel(
            q_frame,
            text=q["question"],
            wraplength=850,
            font=ctk.CTkFont(size=18),
            justify="left",
        ).pack(pady=30, anchor="w")

        for prop in q["propositions"]:
            selected = self.user_answers[self.current_index] == prop
            ctk.CTkButton(
                q_frame,
                text=prop,
                height=55,
                anchor="w",
                fg_color="blue" if selected else "gray20",
                hover_color="blue",
                command=lambda p=prop: self.choisir_reponse(p),
            ).pack(pady=8, padx=20, fill="x")

        ctk.CTkButton(
            nav,
            text="← Précédent",
            width=150,
            command=self.question_precedente,
            state="normal" if self.current_index > 0 else "disabled",
        ).pack(side="left")

        txt = (
            "Terminer le Quiz"
            if self.current_index == len(self.session_questions) - 1
            else "Suivant →"
        )
        ctk.CTkButton(
            nav, text=txt, width=200, fg_color="green", command=self.question_suivante
        ).pack(side="right")

    def choisir_reponse(self, choice):
        self.user_answers[self.current_index] = choice
        self.afficher_question()

    def question_suivante(self):
        if self.current_index < len(self.session_questions) - 1:
            self.current_index += 1
            self.afficher_question()
        else:
            self.terminer_quiz()

    def question_precedente(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.afficher_question()

    # calcul du score et ajout en tête de l'historique
    def terminer_quiz(self):
        self.score = sum(
            1
            for i, q in enumerate(self.session_questions)
            if self.user_answers[i] == q["reponse_correcte"]
        )
        percent = round((self.score / len(self.session_questions)) * 100, 1)

        self.history.insert(
            0,
            {
                "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "total": len(self.session_questions),
                "score": self.score,
                "pourcentage": f"{percent}%",
            },
        )
        self.sauver_historique()
        self.quiz_window.destroy()
        self.afficher_resultats(percent)

    def afficher_resultats(self, percent):
        result_win = ctk.CTkToplevel(self)
        result_win.title("Résultats du Quiz")
        result_win.geometry("1100x750")

        ctk.CTkLabel(
            result_win,
            text=f"Score final : {self.score}/{len(self.session_questions)} ({percent}%)",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="green",
        ).pack(pady=30)

        ctk.CTkButton(
            result_win,
            text="Retour au menu principal",
            height=50,
            command=result_win.destroy,
        ).pack(side="bottom", pady=20)

        scroll = ctk.CTkScrollableFrame(result_win)
        scroll.pack(fill="both", expand=True, padx=40, pady=20)

        for i, q in enumerate(self.session_questions):
            correct = q["reponse_correcte"]
            user = self.user_answers[i]
            is_ok = user == correct
            color = "green" if is_ok else "red"
            # pas d'emojis, Tk les gère mal sous linux
            icon = "✔" if is_ok else "✘"

            frame = ctk.CTkFrame(scroll)
            frame.pack(fill="x", pady=8, padx=10)

            ctk.CTkLabel(
                frame,
                text=f"{icon} Question {i+1}",
                text_color=color,
                font=ctk.CTkFont(weight="bold"),
            ).pack(anchor="w", padx=15, pady=8)
            ctk.CTkLabel(
                frame, text=q["question"], wraplength=950, justify="left"
            ).pack(anchor="w", padx=15)
            ctk.CTkLabel(
                frame, text=f"Votre réponse : {user or 'Aucune'}", text_color=color
            ).pack(anchor="w", padx=15)
            ctk.CTkLabel(frame, text=f"Réponse correcte : {correct}").pack(
                anchor="w", padx=15
            )

        self.afficher_dernier_score()
        self.actualiser_stats()

    # --- Statistiques ---
    def onglet_stats(self):
        self.stats_frame = ctk.CTkFrame(self.tab_stats)
        self.stats_frame.pack(fill="both", expand=True, padx=35, pady=35)
        self.actualiser_stats()

    def actualiser_stats(self):
        for widget in self.stats_frame.winfo_children():
            widget.destroy()

        if not self.history:
            ctk.CTkLabel(
                self.stats_frame,
                text="Aucun quiz terminé pour le moment.\nLancez votre premier entraînement !",
                font=ctk.CTkFont(size=18),
            ).pack(pady=100)
            return

        total_sessions = len(self.history)
        scores = [float(h["pourcentage"].replace("%", "")) for h in self.history]

        grid = ctk.CTkFrame(self.stats_frame)
        grid.pack(fill="x", pady=30)
        self.carte_stat(grid, "Sessions", total_sessions, 0)
        self.carte_stat(grid, "Moyenne", f"{round(sum(scores) / total_sessions, 1)}%", 1)
        self.carte_stat(grid, "Meilleur", f"{max(scores)}%", 2)

        ctk.CTkLabel(
            self.stats_frame,
            text="Historique des entraînements",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(anchor="w", pady=(30, 10))

        scroll = ctk.CTkScrollableFrame(self.stats_frame)
        scroll.pack(fill="both", expand=True)

        # seulement les 20 dernières
        for entry in self.history[:20]:
            row = ctk.CTkFrame(scroll)
            row.pack(fill="x", pady=6, padx=10)
            ctk.CTkLabel(row, text=entry["date"], width=180, anchor="w").pack(
                side="left", padx=10
            )
            ctk.CTkLabel(
                row, text=f"{entry['score']}/{entry['total']}", width=100
            ).pack(side="left")
            ctk.CTkLabel(
                row,
                text=entry["pourcentage"],
                text_color="green",
                font=ctk.CTkFont(weight="bold"),
            ).pack(side="left", padx=20)

    def carte_stat(self, parent, title, value, col):
        card = ctk.CTkFrame(parent, corner_radius=16)
        card.grid(row=0, column=col, padx=15, sticky="ew")
        parent.grid_columnconfigure(col, weight=1)
        ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=14)).pack(pady=(15, 5))
        ctk.CTkLabel(
            card, text=str(value), font=ctk.CTkFont(size=36, weight="bold")
        ).pack(pady=5)

    # --- Profil ---
    def onglet_profil(self):
        frame = ctk.CTkScrollableFrame(self.tab_profile)
        frame.pack(fill="both", expand=True, padx=40, pady=20)

        ctk.CTkLabel(
            frame,
            text="Modifier votre profil",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).pack(pady=20)

        ctk.CTkLabel(frame, text="Prénom").pack(anchor="w", padx=20)
        self.prenom_entry = ctk.CTkEntry(frame, width=400)
        self.prenom_entry.pack(pady=8, padx=20)

        ctk.CTkLabel(frame, text="Nom").pack(anchor="w", padx=20)
        self.nom_entry = ctk.CTkEntry(frame, width=400)
        self.nom_entry.pack(pady=8, padx=20)

        ctk.CTkLabel(frame, text="Fichier de questions").pack(
            anchor="w", padx=20, pady=(20, 5)
        )
        self.db_label = ctk.CTkLabel(frame, text="", text_color="lightblue")
        self.db_label.pack(anchor="w", padx=20)

        ctk.CTkButton(
            frame, text="Changer le fichier JSON", command=self.changer_fichier
        ).pack(pady=15)
        ctk.CTkButton(
            frame,
            text="Enregistrer les modifications",
            fg_color="green",
            height=45,
            command=self.enregistrer_profil,
        ).pack(pady=20)
        ctk.CTkButton(
            frame,
            text="Supprimer Tout",
            fg_color="red",
            hover_color="darkred",
            height=45,
            command=self.tout_supprimer,
        ).pack(pady=20)

        self.remplir_champs_profil()

    def changer_fichier(self):
        file = filedialog.askopenfilename(
            initialdir=APP_DIR, filetypes=[("JSON", "*.json")]
        )
        if file:
            self.profil["db_path"] = file
            self.db_label.configure(text=file)

    # efface les deux fichiers puis repart de zéro
    def tout_supprimer(self):
        if not messagebox.askyesno(
            "Confirmation", "Supprimer le profil, les statistiques et l'historique ?"
        ):
            return
        try:
            for path in (CONFIG_FILE, HISTORY_FILE):
                if os.path.exists(path):
                    os.remove(path)
        except OSError as e:
            messagebox.showerror("Erreur", f"Suppression impossible :\n{e}")
            return

        self.profil = {}
        self.history = []
        self.remplir_champs_profil()
        self.maj_accueil()
        self.afficher_dernier_score()
        self.actualiser_stats()
        messagebox.showinfo("Réinitialisation", "Toutes les données ont été supprimées.")
        self.creer_profil()

    def enregistrer_profil(self):
        prenom = self.prenom_entry.get().strip()
        nom = self.nom_entry.get().strip()
        if not (prenom and nom):
            messagebox.showerror("Erreur", "Le prénom et le nom sont obligatoires !")
            return
        self.profil["prenom"] = prenom
        self.profil["nom"] = nom
        self.sauver_profil()
        self.maj_accueil()
        messagebox.showinfo("Succès", "Profil mis à jour !")

    def afficher_dernier_score(self):
        if not self.history:
            self.last_score_label.configure(text="Aucun quiz terminé")
            return
        last = self.history[0]
        self.last_score_label.configure(
            text=f"Dernier score : {last['score']}/{last['total']}  •  {last['pourcentage']}  •  {last['date']}"
        )


if __name__ == "__main__":
    app = CCNAQuizMaster()
    app.mainloop()
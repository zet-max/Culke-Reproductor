import random
from tkinter import filedialog, PhotoImage
import pygame as pg
import customtkinter as ctk
import os
import json
import sys
from Descarga import Descarga

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("gold")

JSON_B = "biblioteca.json"


class App(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Culke")
        self.geometry("1250x500")
        self.resizable(True, False)
        self.config(bg="Black")

        ruta_logo = self.ruta_recurso("CK_icon.png")
        if os.path.exists(ruta_logo):
            self._icono_app = PhotoImage(file=ruta_logo)
            self.iconphoto(True, self._icono_app)

        pg.mixer.init()
        pg.display.init()
        self.FIN_PISTA = pg.USEREVENT + 1
        pg.mixer.music.set_endevent(self.FIN_PISTA)

        self.current_ruta = None
        self.is_playing = False
        self.indece = 0
        self.bucle = True
        self.playlists = {}
        self.playlist_activa = "General"
        self.playlist_reproduciendo = "General"

        self.gui_reproductor()
        self.car_biblioteca()
        self.act_playlists()
        self.act_list(act=0)

        self.after(500, self.vigi_buc)

    def ruta_recurso(self, relativa):
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base, relativa)

    def gui_reproductor(self):

        self.panel_izq = ctk.CTkFrame(
            self,
            fg_color="Gray",
            corner_radius=40,
            width=350,
            bg_color="Black"
        )
        self.panel_izq.pack(side="left", fill="both", expand=False, pady=10, padx=10)

        self.lbl_nombre = ctk.CTkLabel(
            self.panel_izq, text="MUSICA", font=("Arial", 16, "bold"), wraplength=300
        )
        self.lbl_nombre.pack(pady=(20, 10), padx=10)

        self.img_frame = ctk.CTkFrame(
            self.panel_izq,
            border_color="White",
            border_width=2,
            width=350,
            height=250
        )
        self.img_frame.pack(pady=10)
        self.img_frame.propagate(False)

        self.lbl_img = ctk.CTkLabel(
            self.img_frame,
            text="[ Sin Reproducir ]",
            font=("Arial", 12)
        )
        self.lbl_img.pack(expand=True)

        self.fila_butons = ctk.CTkFrame(self.panel_izq, fg_color="transparent")
        self.fila_butons.pack(pady=(0, 10))

        self.butonA = ctk.CTkButton(
            self.fila_butons,
            command=self.back,
            text="<<",
            width=100,
            height=40,
            font=("Arial", 16, "bold")
        )
        self.butonA.pack(pady=10, side="left")

        self.butonP = ctk.CTkButton(
            self.fila_butons,
            command=self.play,
            text="Play",
            width=100,
            height=40,
            font=("Arial", 16, "bold")
        )
        self.butonP.pack(pady=10, side="left")

        self.butonN = ctk.CTkButton(
            self.fila_butons,
            command=self.next,
            text=">>",
            width=100,
            height=40,
            font=("Arial", 16, "bold")
        )
        self.butonN.pack(pady=10, side="left")

        self.options = ctk.CTkSegmentedButton(
            self.panel_izq,
            values=["🔁", "🔀"],
            command=self.reproduct,
            font=("Arial", 18, "bold")
        )
        self.options.pack(pady=5)
        self.options.set("🔁")

        self.panel_int = ctk.CTkFrame(
            self,
            fg_color="#1d1d1d",
            corner_radius=40,
            bg_color="Black"
        )
        self.panel_int.pack(side="left", fill="both", pady=10)

        ctk.CTkLabel(
            self.panel_int, text="Playlist", font=("Arial", 20, "bold")
        ).pack(pady=10)

        self.scrollList = ctk.CTkScrollableFrame(
            self.panel_int,height=300, fg_color="#121212"
        )
        self.scrollList.pack(pady=10, padx=10, fill="both")

        ctk.CTkButton(
            self.panel_int,
            text="+Nueva playList",
            font=("Arial", 14, "bold"),
            command=self.cPlaylist
        ).pack(pady=5, side="bottom")

        self.panel_drc = ctk.CTkFrame(self, fg_color="#1D1D1D", corner_radius=40, bg_color="Black")
        self.panel_drc.pack(side="left", fill="both", expand=True, pady=10, padx=10)

        ctk.CTkLabel(
            self.panel_drc, text="Musica", font=("Arial", 14, "bold")
        ).pack(pady=15)

        self.scrollArea = ctk.CTkScrollableFrame(
            self.panel_drc, width=250, height=320, fg_color="#121212"
        )
        self.scrollArea.pack(padx=18, pady=(0, 8), expand=True, fill="both")

        self.actions = ctk.CTkFrame(
            self.panel_drc, fg_color="transparent"
        )
        self.actions.pack(side="bottom", pady=10)

        self.butonD = ctk.CTkButton(
            self.actions,
            command=self.descarga,
            text="Descargar(url)",
            width=70
        )
        self.butonD.pack(pady=10, side="left")

        self.butonI = ctk.CTkButton(
            self.actions,
            command=self.importar,
            text="Importar(MP3/MP4)",
            width=70
        )
        self.butonI.pack(pady=10, side="left")

# =========================================
# ==============FUNCIONES==================
# =========================================

    def guardar_json(self):
        with open(JSON_B, "w", encoding="utf-8") as f:
            json.dump(self.playlists, f, indent=4, ensure_ascii=False)

    def vigi_buc(self):
        try:
            pistas = self.playlists.get(self.playlist_reproduciendo, [])
            for event in pg.event.get():
                if event.type == self.FIN_PISTA and self.bucle:
                    if pistas:
                        self.next()
                if event.type == self.FIN_PISTA and not self.bucle:
                    if pistas:
                        if len(pistas) > 1:
                            candidatas = [p for p in pistas if p.get("ruta") != self.current_ruta]
                            pista = random.choice(candidatas if candidatas else pistas)
                        else:
                            pista = pistas[0]

                        self.reproducir_pista(pista["ruta"], pista["titulo"])

        finally:
            if self.winfo_exists():
                self.after(500, self.vigi_buc)

    def car_biblioteca(self):
        if not os.path.exists(JSON_B):
            self.playlists = {"General": []}
            self.guardar_json()
            return

        with open(JSON_B, "r", encoding="utf-8") as f:
            datos = json.load(f)

        if isinstance(datos, dict) and datos:
            limpias = {}
            modificado = False
            for pl, pistas in datos.items():
                if isinstance(pistas, list):
                    validas = [p for p in pistas if os.path.exists(p.get("ruta", ""))]
                    limpias[pl] = validas
                    if len(validas) != len(pistas):
                        modificado = True
            self.playlists = limpias if limpias else {"General": []}
            if modificado:
                self.guardar_json()
        else:
            self.playlists = {"General": []}

        if self.playlist_activa not in self.playlists:
            self.playlist_activa = next(iter(self.playlists))
        self.playlist_reproduciendo = self.playlist_activa

    def act_playlists(self):
        for widget in self.scrollList.winfo_children():
            widget.destroy()

        for nombre in self.playlists:
            activa = (nombre == self.playlist_activa)
            ctk.CTkButton(
                self.scrollList,
                text=nombre,
                anchor="w",
                fg_color="#2b2b2b" if activa else "transparent",
                hover_color="#383838",
                text_color="#ffffff",
                command=lambda n=nombre: self.seleccionar_playlist(n),
            ).pack(fill="x", pady=2, padx=5)

    def seleccionar_playlist(self, nombre):
        if nombre not in self.playlists:
            return
        self.playlist_activa = nombre
        self.act_playlists()
        self.act_list(act=0)

    def meter_json(self, titulo, ruta):
        entry = {"ruta": ruta, "titulo": titulo}
        self.playlists.setdefault(self.playlist_activa, []).append(entry)
        self.guardar_json()
        self.act_list(1, titulo, ruta)

    def act_list(self, act=0, titulo=None, ruta=None):
        pistas = self.playlists.get(self.playlist_activa, [])

        if act == 0:
            for widget in self.scrollArea.winfo_children():
                widget.destroy()

            if not pistas:
                ctk.CTkLabel(
                    self.scrollArea, text="No hay canciones aún", text_color="#888888"
                ).pack(pady=20)
                return

            for item in pistas:
                titul = item.get("titulo", "Sin titulo")
                rut = item.get("ruta", "")

                ctk.CTkButton(
                    self.scrollArea,
                    text=f"{titul}",
                    anchor="w",
                    fg_color="transparent",
                    hover_color="#2b2b2b",
                    text_color="#ffffff",
                    command=lambda r=rut, tit=titul: self.reproducir_pista(
                        r, tit
                    ),
                ).pack(fill="x", pady=2, padx=5)

        elif act == 1 and titulo and ruta:
            for widget in self.scrollArea.winfo_children():
                if isinstance(widget, ctk.CTkLabel) and "No hay canciones" in widget.cget("text"):
                    widget.destroy()

            ctk.CTkButton(
                self.scrollArea,
                text=f"{titulo}",
                anchor="w",
                fg_color="transparent",
                hover_color="#2b2b2b",
                text_color="#ffffff",
                command=lambda r=ruta, tit=titulo: self.reproducir_pista(
                    r, tit
                ),
            ).pack(fill="x", pady=2, padx=5)

    def reproduct(self, value):
        if value == "🔁":
            self.bucle = True
        else:
            self.bucle = False

    def reproducir_pista(self, ruta, titulo):
        if not os.path.exists(ruta):
            print(f"El archivo no existe: {ruta}")
            return

        self.current_ruta = ruta
        self.playlist_reproduciendo = self.playlist_activa
        self.lbl_nombre.configure(text=titulo)

        try:
            pg.mixer.music.load(ruta)
            pg.mixer.music.play()
            self.is_playing = True
            self.butonP.configure(text="Pause")
        except Exception as e:
            print(f"Error al reproducir con Pygame: {e}")

        self.lbl_img.configure(image="", text="🎵 [ Archivo MP3 ]")

    def play(self):
        if not self.current_ruta:
            print("No hay pista seleccionada")
            return

        if self.is_playing:
            pg.mixer.music.pause()
            self.is_playing = False
            self.butonP.configure(text="Play")
        else:
            pg.mixer.music.unpause()
            self.is_playing = True
            self.butonP.configure(text="Pause")

    def next(self):
        pistas = self.playlists.get(self.playlist_reproduciendo, [])
        if not pistas:
            return
        try:
            idx = next(
                i
                for i, item in enumerate(pistas)
                if item["ruta"] == self.current_ruta
            )
            sig_idx = (idx + 1) % len(pistas)
        except (StopIteration, TypeError):
            sig_idx = 0

        pista = pistas[sig_idx]
        self.reproducir_pista(pista["ruta"], pista["titulo"])

    def back(self):
        pistas = self.playlists.get(self.playlist_reproduciendo, [])
        if not pistas:
            return
        try:
            idx = next(
                i
                for i, item in enumerate(pistas)
                if item["ruta"] == self.current_ruta
            )
            ant_idx = (idx - 1) % len(pistas)
        except (StopIteration, TypeError):
            ant_idx = len(pistas) - 1

        pista = pistas[ant_idx]
        self.reproducir_pista(pista["ruta"], pista["titulo"])

    def descarga(self):
        Descarga(master=self)

    def importar(self):
        archivos = filedialog.askopenfilenames(
            title="Seleccionar archivos mp3",
            filetypes=[
                ("Archivos mp3", "*.mp3")
            ]
        )

        if not archivos:
            return

        pistas_actuales = self.playlists.get(self.playlist_activa, [])

        for archivo in archivos:
            name_ext = os.path.basename(archivo)
            name, _ = os.path.splitext(name_ext)

            titulo = name.replace("_", " ").title()

            exist = any(item.get("ruta") == archivo for item in pistas_actuales)

            if not exist:
                self.meter_json(titulo, archivo)

    def cPlaylist(self):
        dialogo = ctk.CTkInputDialog(
            text="Nombre de la nueva playlist:",
            title="Nueva Playlist"
        )
        nombre = dialogo.get_input()

        if not nombre:
            return

        nombre = nombre.strip()
        if nombre and nombre not in self.playlists:
            self.playlists[nombre] = []
            self.playlist_activa = nombre
            self.guardar_json()
            self.act_playlists()
            self.seleccionar_playlist(nombre)


if __name__ == "__main__":
    app = App()
    app.mainloop()


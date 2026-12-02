from tkinter import filedialog
import customtkinter as ctk
import yt_dlp as y
import os
import threading
import imageio_ffmpeg

ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

class Descarga(ctk.CTkToplevel):
    def __init__(self, master=None, *args, **kwargs):
        super().__init__(master, *args, **kwargs)

        self.title("Descarga")
        self.geometry("400x500")

        self.master_app = master

        self.gui_des()

    def gui_des(self):
        self.url_entry = ctk.CTkEntry(
            self,
            placeholder_text="Pega tu enlace aqui...",
            width=400,
        )
        self.url_entry.pack(pady=40)

        self.filaRuta = ctk.CTkFrame(self, fg_color="transparent")
        self.filaRuta.pack(pady=20, padx=20, fill="x")

        self.entryB = ctk.CTkEntry(
            self.filaRuta,
            placeholder_text="Carpeta de destino",
        )
        self.entryB.pack(side="left", expand=True, fill="x", padx=(0, 8))

        self.broserB = ctk.CTkButton(
            self.filaRuta,
            text="Examinar...",
            width=90,
            command=self.broser,
            text_color="Black",
        )
        self.broserB.pack(side="left")

        self.button = ctk.CTkButton(
            self,
            text="Descargar",
            command=self.descarga,
            text_color="Black",
        )
        self.button.pack(pady=10)

        ctk.CTkLabel(
            self, 
            text="Si no llegara a aparecer la musica descargada en 'Mi musica'\n" \
            "favor de importarla de la carpeta seleccionada(pasa solo con playlist)"
        ).pack(fill="x", expand=True)

    def broser(self):
        location = filedialog.askdirectory()
        if location:
            self.entryB.delete(0, ctk.END)
            self.entryB.insert(0, location)

    def descarga(self):
        url = self.url_entry.get()
        ruta = self.entryB.get().strip() or "."

        self.button.configure(state="disabled")

        if not url:
            return

        threading.Thread(
            target=self.des_hilo, args=(ruta, url), daemon=True
        ).start()

    def fin(self, titulo, ruta):
        if self.master_app:
            self.master_app.meter_json(titulo, ruta)
        if self.winfo_exists():
            self.destroy()

    def des_hilo(self, ruta, url):
        ydl_opts = {
            "format": "bestaudio/best",
            'ffmpeg_location': ffmpeg_path,
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
            "outtmpl": f"{ruta}/%(title)s.%(ext)s",
        }

        try:
            with y.YoutubeDL(ydl_opts) as yd:
                info = yd.extract_info(url, download=True)
                titulo = info.get("title", "Audio de YouTube")

                filename = yd.prepare_filename(info)
                filename_mp3 = os.path.splitext(filename)[0] + ".mp3"

            self.after(0, self.fin, titulo, filename_mp3)

        except Exception as e:
            self.after(0, lambda: self.button.configure(state="normal"))
            print(f"Error en la descarga: {e}")

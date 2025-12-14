import customtkinter as ctk
from tkinter import filedialog, messagebox
import yt_dlp
import threading
import os

# Configuração da aparência (segue o tema do sistema ou força Dark Mode)
ctk.set_appearance_mode("System") 
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configurações da Janela
        self.title("Zorin Downloader - yt-dlp")
        self.geometry("600x450")
        self.resizable(False, False)

        # Variáveis
        self.download_path = os.path.expanduser("~/Downloads")

        # --- Criação dos Widgets ---
        
        # Título
        self.label_title = ctk.CTkLabel(self, text="YouTube Downloader", font=("Roboto", 24, "bold"))
        self.label_title.pack(pady=20)

        # Input de URL
        self.url_entry = ctk.CTkEntry(self, placeholder_text="Cole o link do vídeo aqui...", width=450)
        self.url_entry.pack(pady=10)

        # Botão Selecionar Pasta
        self.folder_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.folder_frame.pack(pady=10)
        
        self.btn_folder = ctk.CTkButton(self.folder_frame, text="Selecionar Pasta", command=self.select_folder, width=150)
        self.btn_folder.pack(side="left", padx=10)
        
        self.label_path = ctk.CTkLabel(self.folder_frame, text=f"Salvar em: Downloads", text_color="gray")
        self.label_path.pack(side="left")

        # Opções de Formato (Radio Buttons)
        self.format_var = ctk.StringVar(value="video")
        
        self.radio_frame = ctk.CTkFrame(self)
        self.radio_frame.pack(pady=20, padx=20, fill="x")
        
        self.label_format = ctk.CTkLabel(self.radio_frame, text="Formato:", font=("Roboto", 14, "bold"))
        self.label_format.pack(side="left", padx=20, pady=10)

        self.radio_video = ctk.CTkRadioButton(self.radio_frame, text="Vídeo (Melhor Qualidade)", variable=self.format_var, value="video")
        self.radio_video.pack(side="left", padx=10)

        self.radio_audio = ctk.CTkRadioButton(self.radio_frame, text="Apenas Áudio (MP3)", variable=self.format_var, value="audio")
        self.radio_audio.pack(side="left", padx=10)

        # Barra de Progresso
        self.progress_bar = ctk.CTkProgressBar(self, width=450)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=20)
        
        self.label_status = ctk.CTkLabel(self, text="Aguardando...", text_color="gray")
        self.label_status.pack(pady=5)

        # Botão de Download
        self.btn_download = ctk.CTkButton(self, text="BAIXAR", command=self.start_download_thread, width=200, height=40, font=("Roboto", 16, "bold"))
        self.btn_download.pack(pady=10)

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.download_path = folder
            # Encurta o texto se for muito longo para caber na label
            display_text = folder if len(folder) < 30 else "..." + folder[-25:]
            self.label_path.configure(text=f"Salvar em: {display_text}")

    def start_download_thread(self):
        # Usamos threading para a interface não congelar durante o download
        threading.Thread(target=self.download).start()

    def progress_hook(self, d):
        if d['status'] == 'downloading':
            try:
                p = d.get('_percent_str', '0%').replace('%','')
                self.progress_bar.set(float(p) / 100)
                self.label_status.configure(text=f"Baixando: {d.get('_percent_str')} | ETA: {d.get('_eta_str')}")
            except:
                pass
        elif d['status'] == 'finished':
            self.progress_bar.set(1)
            self.label_status.configure(text="Download concluído! Processando conversão (se necessário)...")

    def download(self):
        url = self.url_entry.get()
        if not url:
            messagebox.showwarning("Erro", "Por favor, insira uma URL.")
            return

        self.btn_download.configure(state="disabled", text="Baixando...")
        self.progress_bar.set(0)

        # Configurações do yt-dlp
        ydl_opts = {
            'outtmpl': f'{self.download_path}/%(title)s.%(ext)s',
            'progress_hooks': [self.progress_hook],
            # Caminho do ffmpeg é detectado automaticamente no Linux geralmente,
            # mas se der erro, você pode precisar apontar 'ffmpeg_location'
        }

        if self.format_var.get() == "audio":
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        else:
            ydl_opts.update({
                'format': 'bestvideo+bestaudio/best', # Baixa melhor video e audio e junta
                'merge_output_format': 'mp4',
            })

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            self.label_status.configure(text="Sucesso! Arquivo salvo.")
            messagebox.showinfo("Sucesso", "Download finalizado com sucesso!")
            self.url_entry.delete(0, 'end')
        except Exception as e:
            self.label_status.configure(text="Erro ao baixar.")
            messagebox.showerror("Erro", f"Ocorreu um erro:\n{str(e)}")
        finally:
            self.btn_download.configure(state="normal", text="BAIXAR")

if __name__ == "__main__":
    app = App()
    app.mainloop()

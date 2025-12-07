import os
import sys
import shutil
import threading
import subprocess
import platform
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox
import yt_dlp

class YouTubeDownloaderApp(ttk.Window):
    def __init__(self):
        super().__init__(themename="superhero")
        self.title("YouTube Audio Downloader")
        self.geometry("600x500")
        self.resizable(False, False)

        # Variables
        self.url_var = ttk.StringVar()
        self.status_var = ttk.StringVar(value="Ready to download")
        self.download_folder = os.path.join(os.path.expanduser("~"), "Downloads", "YouTube Audio")

        # Create downloads directory if it doesn't exist
        os.makedirs(self.download_folder, exist_ok=True)

        self.create_widgets()

    def create_widgets(self):
        # Header
        header_frame = ttk.Frame(self, padding=20)
        header_frame.pack(fill=X)
        
        title_lbl = ttk.Label(
            header_frame, 
            text="YouTube Audio Downloader", 
            font=("Helvetica", 20, "bold"),
            bootstyle="primary"
        )
        title_lbl.pack()

        # Input Area
        input_frame = ttk.Frame(self, padding=20)
        input_frame.pack(fill=X)

        url_lbl = ttk.Label(input_frame, text="Video URL:")
        url_lbl.pack(fill=X)
        
        url_entry = ttk.Entry(input_frame, textvariable=self.url_var, width=50)
        url_entry.pack(fill=X, pady=5)
        url_entry.focus()

        # Buttons
        btn_frame = ttk.Frame(self, padding=10)
        btn_frame.pack(fill=X)

        self.download_btn = ttk.Button(
            btn_frame, 
            text="Download Audio", 
            command=self.start_download_thread,
            bootstyle="success-outline",
            width=20
        )
        self.download_btn.pack(side=LEFT, padx=10, expand=True)

        self.open_folder_btn = ttk.Button(
            btn_frame,
            text="Open Downloads",
            command=self.open_download_folder,
            bootstyle="info-outline",
            width=20
        )
        self.open_folder_btn.pack(side=LEFT, padx=10, expand=True)

        # Progress
        progress_frame = ttk.Frame(self, padding=20)
        progress_frame.pack(fill=X)

        self.progress = ttk.Floodgauge(
            progress_frame, 
            bootstyle="success", 
            font=("Helvetica", 10), 
            mask="{}%",
            maximum=100,
            orient=HORIZONTAL,
            mode=DETERMINATE
        )
        self.progress.pack(fill=X, pady=10)

        # Status / Log
        self.status_lbl = ttk.Label(
            progress_frame, 
            textvariable=self.status_var,
            bootstyle="secondary",
            font=("Helvetica", 10),
            justify="center"  # Center align text
        )
        self.status_lbl.pack(fill=X)
        
        # Footer (Location)
        footer_frame = ttk.Frame(self, padding=20)
        footer_frame.pack(fill=X, side=BOTTOM)
        
        loc_lbl = ttk.Label(
            footer_frame, 
            text=f"Downloads will be saved to:\n{self.download_folder}", 
            font=("Helvetica", 8),
            bootstyle="secondary",
            justify="center"
        )
        loc_lbl.pack()

    def open_download_folder(self):
        """Opens the download folder in the system's file explorer."""
        try:
            if platform.system() == "Darwin":  # macOS
                subprocess.run(["open", self.download_folder])
            elif platform.system() == "Windows":
                os.startfile(self.download_folder)
            else:  # Linux
                subprocess.run(["xdg-open", self.download_folder])
        except Exception as e:
            messagebox.showerror("Error", f"Could not open folder: {e}")

    def start_download_thread(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Input Error", "Please enter a YouTube URL")
            return

        self.download_btn.config(state=DISABLED)
        self.progress.configure(value=0)
        self.status_var.set("Initializing...")
        
        # Run download in separate thread
        thread = threading.Thread(target=self.download_audio, args=(url,), daemon=True)
        thread.start()

    def progress_hook(self, d):
        if d['status'] == 'downloading':
            p = d.get('_percent_str', '0%').replace('%','')
            
            # Get filename for display
            filename = os.path.basename(d.get('filename', 'Unknown File'))
            # Clean up extension if it's temporary
            if filename.endswith('.part'):
                filename = filename[:-5]
            
            # Truncate filename if too long for UI
            display_name = (filename[:40] + '...') if len(filename) > 40 else filename

            try:
                clean_p = float(p.strip())
                self.progress.configure(value=clean_p)
                
                # Update status with filename and stats
                status_msg = (
                    f"Downloading: {display_name}\n"
                    f"{d.get('_percent_str', '0%')} | Speed: {d.get('_speed_str', 'N/A')}"
                )
                self.status_var.set(status_msg)
            except ValueError:
                pass
        elif d['status'] == 'finished':
            self.progress.configure(value=100)
            self.status_var.set("Download complete! Converting audio...")

    def find_ffmpeg(self):
        """Find FFmpeg in common locations."""
        # Check if it's in PATH first
        ffmpeg_path = shutil.which('ffmpeg')
        if ffmpeg_path:
            return os.path.dirname(ffmpeg_path)

        # Common macOS locations
        common_paths = [
            '/opt/homebrew/bin',           # Apple Silicon Homebrew
            '/usr/local/bin',              # Intel Homebrew
            '/opt/local/bin',              # MacPorts
        ]

        for path in common_paths:
            if os.path.isfile(os.path.join(path, 'ffmpeg')):
                return path

        return None

    def download_audio(self, url):
        ffmpeg_location = self.find_ffmpeg()

        if not ffmpeg_location:
            self.after(0, lambda: messagebox.showerror(
                "FFmpeg Not Found",
                "FFmpeg is required but not installed.\n\n"
                "Install it with:\n"
                "brew install ffmpeg"
            ))
            self.after(0, lambda: self.download_btn.config(state=NORMAL))
            return

        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320',
            }],
            'outtmpl': os.path.join(self.download_folder, '%(title)s.%(ext)s'),
            'progress_hooks': [self.progress_hook],
            'noplaylist': True,
            'ffmpeg_location': ffmpeg_location,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Extract info first to get the title immediately (optional, but nice)
                # info = ydl.extract_info(url, download=False)
                # self.after(0, lambda: self.status_var.set(f"Found: {info.get('title', 'Video')}"))
                
                ydl.download([url])
            
            self.after(0, lambda: self.status_var.set(f"Success! Saved to downloads folder."))
            self.after(0, lambda: messagebox.showinfo("Success", "Audio downloaded and converted successfully!"))
        except Exception as e:
            error_msg = str(e)
            self.after(0, lambda: self.status_var.set("Error occurred."))
            self.after(0, lambda: messagebox.showerror("Error", f"An error occurred:\n{error_msg}"))
        finally:
            self.after(0, lambda: self.download_btn.config(state=NORMAL))
            self.after(0, lambda: self.progress.configure(value=0))

if __name__ == "__main__":
    app = YouTubeDownloaderApp()
    app.mainloop()
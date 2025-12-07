# YouTube Audio Downloader

A modern Python-based application to download audio from YouTube videos and automatically convert it to MP3.

## Features

- **Clean UI:** Built with `ttkbootstrap` for a modern, dark-themed look
- **Fast Downloads:** Uses `yt-dlp` for reliable and high-speed downloading
- **Auto-Conversion:** Automatically extracts audio and saves it as MP3 using FFmpeg
- **Progress Tracking:** Real-time progress bar and speed stats

## Prerequisites

**FFmpeg** must be installed on your system.

### macOS (via Homebrew)
```bash
brew install ffmpeg
```

### Windows
Download FFmpeg from [ffmpeg.org](https://ffmpeg.org/download.html) and add it to your system PATH.

## Installation & Usage

### Option 1: Using `uv` (Recommended)

1. **Install uv** (if you don't have it):
    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

2. **Clone the repository** and navigate into it.
    ```bash
    git clone https://github.com/kashw1n/youtube-audio-downloader.git
    cd youtube-audio-downloader
    ```

3. **Run the app**:
    ```bash
    uv run python downloader.py
    ```

### Option 2: Standard Python (pip)

1. Ensure you have Python 3.13+ installed.
2. Install dependencies:
    ```bash
    pip install yt-dlp ttkbootstrap
    ```
3. Run the app:
    ```bash
    python downloader.py
    ```

## Building a Standalone App (macOS)

To create a distributable `.app` bundle:

```bash
uv run pyinstaller --onefile --windowed --name "YouTube Audio Downloader" downloader.py
```

The app will be created in `dist/YouTube Audio Downloader.app`.

**Note for recipients:** On first launch, you may need to:
1. Remove the quarantine attribute:
   ```bash
   xattr -cr "YouTube Audio Downloader.app"
   ```
2. Or right-click the app and select "Open"

## Troubleshooting

**"FFmpeg not found" error:**
- Ensure FFmpeg is installed: `brew install ffmpeg`
- Verify installation: `ffmpeg -version`

**App won't open / "unidentified developer" warning:**
- Run: `xattr -cr "YouTube Audio Downloader.app"`
- Or: Right-click > Open

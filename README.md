# YouTube Playlist Downloader

A simple Python script to download YouTube playlists and convert them to AAC audio files using yt-dlp.

## Features

- Downloads YouTube playlists and converts to AAC audio
- Waits 5 seconds between downloads to be respectful to servers
- Shows minimal output by default, with option for full output
- Organizes files in folders by playlist name
- Names files with playlist index and video title

## Requirements

- Python 3.x
- yt-dlp (installed and accessible from command line)
- ffmpeg (required for audio extraction and conversion)

## Installation

1. Make sure you have Python 3.x installed
2. Install the required packages: `pip install -r requirements.txt`
3. Install ffmpeg (required for audio extraction and conversion):
   - Windows: Download from https://ffmpeg.org/download.html
   - macOS: `brew install ffmpeg`
   - Linux: `sudo apt install ffmpeg` (Ubuntu/Debian) or equivalent
4. Install yt-dlp:
   - Windows: Download the latest release from https://github.com/yt-dlp/yt-dlp/releases
   - macOS: `brew install yt-dlp`
   - Linux: `sudo apt install yt-dlp` (Ubuntu/Debian) or equivalent

## Usage

### Command Line

```bash
python download_playlist.py <playlist_url> [-o output_directory] [--cookies cookies_file] [-v]
```

### Examples

Download a playlist to the default "downloads" folder:
```bash
python download_playlist.py "https://www.youtube.com/playlist?list=PLirAqAtl_h2r5g8xGXRWhy4gUx86Iepz4"
```

Download a playlist to a custom folder:
```bash
python download_playlist.py "https://www.youtube.com/playlist?list=PLirAqAtl_h2r5g8xGXRWhy4gUx86Iepz4" -o "/path/to/my/music"
```

Download a playlist using cookies (for age-restricted or private content):
```bash
python download_playlist.py "https://www.youtube.com/playlist?list=PLirAqAtl_h2r5g8xGXRWhy4gUx86Iepz4" --cookies cookies.txt
```

Download a playlist with full output (for debugging):
```bash
python download_playlist.py "https://www.youtube.com/playlist?list=PLirAqAtl_h2r5g8xGXRWhy4gUx86Iepz4" -v
```

### Batch File (Windows)

On Windows, you can also use the included batch file:
```cmd
download_playlist.bat "https://www.youtube.com/playlist?list=PLirAqAtl_h2r5g8xGXRWhy4gUx86Iepz4"
```

## Options

- `-o, --output`: Output directory (default: ./downloads)
- `--cookies`: Path to cookies file (for age-restricted or private content)
- `-v, --verbose`: Show full yt-dlp output (useful for debugging)

## Process

The script follows these steps for each video in the playlist:
1. Downloads the best available audio
2. Converts the audio to AAC format
3. Saves the file with playlist index and title

## Output

The script will show minimal output by default:
```
Downloading playlist: https://www.youtube.com/playlist?list=PLirAqAtl_h2r5g8xGXRWhy4gUx86Iepz4
Output directory: ./downloads
Format: AAC audio
Delay between downloads: 5 seconds
--------------------------------------------------
Downloading 1 - Video Title
Downloading 2 - Another Video Title
Download completed successfully!
```

With the `-v` flag, it will show the full yt-dlp output for debugging purposes.

## File Naming

Files are saved in the following structure:
```
output_directory/
└── playlist_name/
    ├── 01 - Video Title.aac
    ├── 02 - Another Video Title.aac
    └── ...
```
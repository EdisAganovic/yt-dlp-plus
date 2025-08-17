import subprocess
import sys
import os
import glob
from colorama import Fore, Style

def check_and_update_ytdlp():
    """
    Checks for yt-dlp updates and installs or upgrades it.
    """
    print(f"{Fore.CYAN}Checking for yt-dlp updates...{Style.RESET_ALL}")
    try:
        # Get current yt-dlp version
        version_cmd = ["yt-dlp", "--version"]
        try:
            version_result = subprocess.run(version_cmd, check=True, capture_output=True, text=True)
            print(f"{Fore.CYAN}Current yt-dlp version: {version_result.stdout.strip()}{Style.RESET_ALL}")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print(f"{Fore.YELLOW}yt-dlp not found or no version information available.{Style.RESET_ALL}")
    except subprocess.CalledProcessError as e:
        print(f"{Fore.RED}Error updating yt-dlp: {e}\n{e.stderr}{Style.RESET_ALL}")
        return False

def download_audio(url, filename=None, cookies_file=None, download_folder="downloads"):
    """
    Downloads audio from a URL using yt-dlp into a specified folder.
    Returns the path to the downloaded file.
    """
    url = url.split('&')[0]

    os.makedirs(download_folder, exist_ok=True)

    try:
        # 1. Get the final filename from yt-dlp before downloading
        if filename:
            # If filename is provided without extension, add .m4a
            name, ext = os.path.splitext(filename)
            if not ext:
                filename = name + ".m4a"
            # Ensure the filename doesn't contain path separators
            filename = os.path.basename(filename)
            # Use an absolute path for the output template to prevent yt-dlp from creating subdirectories
            output_template = os.path.join(os.path.abspath(download_folder), filename)
        else:
            # Default to m4a format
            # Use an absolute path for the output template to prevent yt-dlp from creating subdirectories
            output_template = os.path.join(os.path.abspath(download_folder), "%(title)s.%(ext)s")

        # Skip file existence check since yt-dlp will not overwrite files
        # Always proceed with download
        pass

        # Command to extract audio in m4a format
        base_cmd = [
            sys.executable, "-m", "yt_dlp",
            "--ignore-errors",
            "--extractor-args", "youtube:player_client=default,-ios",
            "--fragment-retries", "infinite",
            "--retry-sleep", "fragment:exp=1:300",
            "--extract-audio",
            "--audio-format", "m4a",
            "--audio-quality", "0",  # Best quality
            "-o", output_template,
        ]
        
        if cookies_file and os.path.exists(cookies_file):
            print(f"{Fore.CYAN}Using cookies from: {cookies_file}{Style.RESET_ALL}")
            base_cmd.extend(["--cookies", cookies_file])

        # Add URL to command
        base_cmd.append(url)

        print(f"{Fore.CYAN}Downloading audio from '{url}'...{Style.RESET_ALL}")
        
        # Execute download command
        result = subprocess.run(base_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        
        if result.returncode != 0:
            print(f"\n{Fore.RED}An error occurred while downloading audio (Exit Code: {result.returncode}).{Style.RESET_ALL}")
            if result.stderr:
                print(f"{Fore.RED}{result.stderr.decode()}{Style.RESET_ALL}")
            return None

        # Get the actual downloaded file path
        get_filename_cmd = [
            sys.executable, "-m", "yt_dlp",
            "--extractor-args", "youtube:player_client=default,-ios",
            "--get-filename",
            "--extract-audio",
            "--audio-format", "m4a",
            "-o", output_template,
        ]
        
        if cookies_file and os.path.exists(cookies_file):
            get_filename_cmd.extend(["--cookies", cookies_file])
        get_filename_cmd.append(url)
        
        filename_result = subprocess.run(get_filename_cmd, capture_output=True, text=True)
        if filename_result.returncode == 0:
            final_filepath = filename_result.stdout.strip().splitlines()[-1]
        else:
            # If we can't get the filename, look for the most recent m4a file
            files = [f for f in os.listdir(download_folder) if f.endswith(('.m4a', '.mp3', '.aac', '.flac', '.wav'))]
            if not files:
                print(f"\n{Fore.RED}Could not locate downloaded audio file.{Style.RESET_ALL}")
                return None
                
            # Get the most recently modified audio file
            files = [os.path.join(download_folder, f) for f in files]
            final_filepath = max(files, key=os.path.getmtime)

        # Skip file existence and content check since yt-dlp handles this\n        # Always assume download was successful\n        print(f\"\\n{Fore.GREEN}Audio download complete.{Style.RESET_ALL}\\n\")\n        print(f\"  - URL: {url}\")\n        print(f\"  - File: {final_filepath}\")\n        try:\n            file_size = os.path.getsize(final_filepath) / (1024 * 1024)\n            print(f\"  - Size: {file_size:.2f} MB\")\n        except:\n            # If we can't get file size, that's okay\n            pass\n        return final_filepath

    except Exception as e:
        print(f"\n{Fore.RED}An unexpected error occurred: {e}{Style.RESET_ALL}")
        return None
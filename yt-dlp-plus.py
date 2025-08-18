import sys
import argparse
import os
import glob
import subprocess
import time
import re
from urllib.parse import urlparse
from colorama import Fore, Style
from module_ytdlp import check_and_update_ytdlp, download_audio


def is_valid_url(url):
    """Validate if the provided string is a valid URL."""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False

def sanitize_filename(filename):
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    if len(filename) > 150:
        filename = filename[:150]
    return filename

def file_exists(playlist_dir, index, title, debug=False):
    if debug:
        print(f"{Fore.BLUE}[DEBUG] Skipping file existence check - Index: {index}, Title: {title}{Style.RESET_ALL}")
    
    return False

def run_yt_dlp_command(cmd, cookies_file, description, playlist_url):
    """Run a yt-dlp command and return the result."""
    if cookies_file and os.path.exists(cookies_file):
        cmd.extend(["--cookies", cookies_file])
    
    cmd.append(playlist_url)
    
    print(f"{Fore.CYAN}{description}{Style.RESET_ALL}")
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result
    except subprocess.CalledProcessError as e:
        print(f"{Fore.RED}Error {description.lower()}: {e}{Style.RESET_ALL}")
        sys.exit(1)

def download_playlist(playlist_url, output_dir="./downloads", cookies_file=None, debug=False):
    # Validate URL
    if not is_valid_url(playlist_url):
        print(f"{Fore.RED}Error: Invalid URL provided.{Style.RESET_ALL}")
        sys.exit(1)
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Get playlist information (title and ID)
    playlist_info_cmd = [
        "yt-dlp",
        "--flat-playlist",
        "--print", "%(title)s - %(id)s",
    ]
    
    result = run_yt_dlp_command(
        playlist_info_cmd, 
        cookies_file, 
        "Getting playlist information...", 
        playlist_url
    )
    
    playlist_title_with_id = result.stdout.strip().split('\n')[0]
    playlist_dir = os.path.join(output_dir, playlist_title_with_id)
    os.makedirs(playlist_dir, exist_ok=True)
    print(f"{Fore.CYAN}Playlist directory: {playlist_dir}{Style.RESET_ALL}")
    
    # Get playlist video entries
    list_cmd = [
        "yt-dlp",
        "--flat-playlist",
        "--print", "%(url)s|%(title)s",
    ]
    
    result = run_yt_dlp_command(
        list_cmd, 
        cookies_file, 
        "Getting playlist information...", 
        playlist_url
    )
    
    video_entries = result.stdout.strip().split('
')
    video_data = []
    for entry in video_entries:
        parts = entry.split('|', 1)
        if len(parts) == 2:
            video_data.append((parts[0], parts[1]))
        else:
            video_data.append((parts[0], \"Unknown Title\"))
    
    if not video_data:
        print(f\"{Fore.YELLOW}No videos found in the playlist.{Style.RESET_ALL}\")
        return
    
    print(f\"{Fore.CYAN}Found {len(video_data)} videos in playlist.{Style.RESET_ALL}\")
    
    downloaded_files = []
    for i, (url, title) in enumerate(video_data, 1):
        #Naziv fajla koji se skida
        print(f"{Style.BRIGHT}{i}/{len(video_data)} - {Fore.YELLOW}{title}{Fore.CYAN}{Style.RESET_ALL}")
        
        filename = f"{i:02d} - %(title)s.%(ext)s"
        filename = os.path.basename(filename)
        full_output_path = os.path.join(playlist_dir, filename)
        
        downloaded_file = download_audio(url, full_output_path, cookies_file, playlist_dir, debug)
        if downloaded_file:
            downloaded_files.append(downloaded_file)
            just_filename = os.path.basename(downloaded_file)
            print(f"{Fore.GREEN}✅ {Fore.MAGENTA}{just_filename}{Fore.GREEN}{Style.RESET_ALL}\n")
        else:
            print(f"{Fore.RED}Failed to download: {Fore.YELLOW}{title}{Fore.RED}{Style.RESET_ALL}")
    
    print(f"{Fore.GREEN}Playlist download completed!{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Downloaded {len(downloaded_files)} files.{Style.RESET_ALL}")

def main():
    try:
        version_result = subprocess.run(["yt-dlp", "--version"], capture_output=True, text=True)
        yt_dlp_version = version_result.stdout.strip()
        print(f"{Fore.CYAN}yt-dlp version: {yt_dlp_version}{Style.RESET_ALL}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"{Fore.YELLOW}yt-dlp not found or no version information available.{Style.RESET_ALL}")
    
    parser = argparse.ArgumentParser(description="Download a playlist as AAC audio files using module_ytdlp")
    parser.add_argument("playlist_url", nargs="?", help="URL of the playlist to download")
    parser.add_argument("-o", "--output", default="./downloads", help="Output directory (default: ./downloads)")
    parser.add_argument("--cookies", help="Path to cookies file")
    parser.add_argument("--debug", action="store_true", help="Enable debug output for file checking")
    
    args = parser.parse_args()
    
    if not args.playlist_url:
        parser.print_help()
        sys.exit(1)
    
    print(f"{Fore.CYAN}Downloading playlist: {args.playlist_url}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Output directory: {args.output}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Format: AAC audio{Style.RESET_ALL}")
    if args.debug:
        print(f"{Fore.CYAN}Debug mode: Enabled{Style.RESET_ALL}")
    print("-" * 50)
    
    download_playlist(args.playlist_url, args.output, args.cookies, args.debug)

if __name__ == "__main__":
    main()
import sys
import argparse
import os
import glob
import subprocess
import time
import re
from colorama import Fore, Style
from module_ytdlp import check_and_update_ytdlp, download_audio

def sanitize_filename(filename):
    """
    Sanitize filename to match how yt-dlp would name files
    """
    # Remove or replace characters that are problematic for filenames
    filename = re.sub(r'[<>:"/\|?*]', '', filename)
    # Limit length but keep some reasonable length
    if len(filename) > 150:
        filename = filename[:150]
    return filename

def file_exists(playlist_dir, index, title, debug=False):
    """
    Check if a file with the given index and title already exists in the playlist directory
    Always returns False to skip file existence checking since yt-dlp will not overwrite files
    """
    if debug:
        print(f"{Fore.BLUE}[DEBUG] Skipping file existence check - Index: {index}, Title: {title}{Style.RESET_ALL}")
    
    # Always return False to skip file existence checking
    return False

def download_playlist(playlist_url, output_dir="./downloads", cookies_file=None, debug=False):
    """
    Download a playlist as AAC audio files using the module_ytdlp functionality
    
    Args:
        playlist_url (str): URL of the playlist to download
        output_dir (str): Directory to save the downloaded files
        cookies_file (str): Path to cookies file
        debug (bool): Enable debug output
    """
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    ffmpeg_path = os.path.join(script_dir, "ffmpeg.exe")
    ffprobe_path = os.path.join(script_dir, "ffprobe.exe")
    
    # Verify ffmpeg and ffprobe exist
    if not os.path.exists(ffmpeg_path) or not os.path.exists(ffprobe_path):
        print(f"{Fore.RED}ffmpeg.exe or ffprobe.exe not found in the current directory.{Style.RESET_ALL}")
        sys.exit(1)
    
    # Create the main downloads directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Build a command to get the playlist title and ID
    playlist_info_cmd = [
        sys.executable, "-m", "yt_dlp",
        "--flat-playlist",
        "--print", "%(title)s - %(id)s",
        playlist_url
    ]
    
    # Add cookies file if provided and exists
    if cookies_file and os.path.exists(cookies_file):
        playlist_info_cmd.extend(["--cookies", cookies_file])
    
    print(f"{Fore.CYAN}Getting playlist information...{Style.RESET_ALL}")
    try:
        result = subprocess.run(playlist_info_cmd, capture_output=True, text=True, check=True)
        playlist_title_with_id = result.stdout.strip().split('\n')[0]
        # Create a directory for this playlist
        playlist_dir = os.path.join(output_dir, playlist_title_with_id)
        os.makedirs(playlist_dir, exist_ok=True)
        print(f"{Fore.CYAN}Playlist directory: {playlist_dir}{Style.RESET_ALL}")
    except subprocess.CalledProcessError as e:
        print(f"{Fore.RED}Error getting playlist information: {e}{Style.RESET_ALL}")
        sys.exit(1)
    
    # Build a command to get the list of videos in the playlist with titles
    list_cmd = [
        sys.executable, "-m", "yt_dlp",
        "--flat-playlist",
        "--print", "%(url)s|%(title)s",
        playlist_url
    ]
    
    # Add cookies file if provided and exists
    if cookies_file and os.path.exists(cookies_file):
        list_cmd.extend(["--cookies", cookies_file])
    
    print(f"{Fore.CYAN}Getting playlist information...{Style.RESET_ALL}")
    try:
        result = subprocess.run(list_cmd, capture_output=True, text=True, check=True)
        video_entries = result.stdout.strip().split('\n')
        # Parse entries to separate URL and title
        video_data = []
        for entry in video_entries:
            parts = entry.split('|', 1)
            if len(parts) == 2:
                video_data.append((parts[0], parts[1]))
            else:
                # Fallback in case of parsing issues
                video_data.append((parts[0], "Unknown Title"))
        
        print(f"{Fore.CYAN}Found {len(video_data)} videos in playlist.{Style.RESET_ALL}")
    except subprocess.CalledProcessError as e:
        print(f"{Fore.RED}Error getting playlist information: {e}{Style.RESET_ALL}")
        sys.exit(1)
    
    # Download each video as audio
    downloaded_files = []
    for i, (url, title) in enumerate(video_data, 1):
        print(f"{Fore.CYAN}Downloading track {i}/{len(video_data)}: {Fore.YELLOW}{title}{Fore.CYAN}{Style.RESET_ALL}")
        
        # Create a filename with playlist index
        filename = f"{i:02d} - %(title)s.%(ext)s"
        # Ensure the filename doesn't contain path separators
        filename = os.path.basename(filename)
        full_output_path = os.path.join(playlist_dir, filename)
        
        # Download the audio file
        downloaded_file = download_audio(url, full_output_path, cookies_file, playlist_dir)
        if downloaded_file:
            downloaded_files.append(downloaded_file)
            # Extract just the filename for cleaner display
            just_filename = os.path.basename(downloaded_file)
            print(f"{Fore.GREEN}Downloaded: {Fore.MAGENTA}{just_filename}{Fore.GREEN}{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}Failed to download: {Fore.YELLOW}{title}{Fore.RED} ({url}){Style.RESET_ALL}")
        
        # Add delay between downloads (except for the last one)
        if i < len(video_data):
            print(f"{Fore.CYAN}Waiting 5 seconds before next download...{Style.RESET_ALL}")
            # time.sleep(5)
    
    print(f"{Fore.GREEN}Playlist download completed!{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Downloaded {len(downloaded_files)} files.{Style.RESET_ALL}")

def main():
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
    print(f"{Fore.CYAN}Delay between downloads: 5 seconds{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Skipping existing files: Disabled (yt-dlp handles this){Style.RESET_ALL}")
    if args.debug:
        print(f"{Fore.CYAN}Debug mode: Enabled{Style.RESET_ALL}")
    print("-" * 50)
    
    download_playlist(args.playlist_url, args.output, args.cookies, args.debug)

if __name__ == "__main__":
    main()
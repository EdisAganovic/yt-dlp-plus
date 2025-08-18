import subprocess
import sys
import os
import glob
import time
from colorama import Fore, Style

def check_and_update_ytdlp():
    print(f"{Fore.CYAN}Checking for yt-dlp updates...{Style.RESET_ALL}")
    try:
        version_cmd = ["yt-dlp", "--version"]
        version_result = subprocess.run(version_cmd, check=True, capture_output=True, text=True)
        print(f"{Fore.CYAN}Current yt-dlp version: {version_result.stdout.strip()}{Style.RESET_ALL}")
    except FileNotFoundError:
        print(f"{Fore.YELLOW}yt-dlp not found. Please install yt-dlp.{Style.RESET_ALL}")
    except subprocess.CalledProcessError as e:
        print(f"{Fore.RED}Error checking yt-dlp version: {e}{Style.RESET_ALL}")
        if e.stderr:
            print(f"{Fore.RED}Error details: {e.stderr.decode()}{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}Unexpected error checking yt-dlp version: {e}{Style.RESET_ALL}")

def download_audio(url, filename=None, cookies_file=None, download_folder="downloads", debug=False):
    url = url.split('&')[0]

    os.makedirs(download_folder, exist_ok=True)

    try:
        if filename:
            name, ext = os.path.splitext(filename)
            if not ext:
                filename = name + ".m4a"
            filename = os.path.basename(filename)
            name_without_ext = os.path.splitext(filename)[0]
            output_template = os.path.join(os.path.abspath(download_folder), name_without_ext)
        else:
            output_template = os.path.join(os.path.abspath(download_folder), "%(title)s")

        base_cmd = [
            "yt-dlp",
            "--ignore-errors",
            "--extractor-args", "youtube:player_client=default,-ios",
            "--fragment-retries", "infinite",
            "--retry-sleep", "fragment:exp=1:300",
            "-f", "bestaudio[ext=m4a][acodec^=mp4a]",
            "--no-post-overwrites",
            "-o", output_template + ".%(ext)s",
        ]
        
        if cookies_file and os.path.exists(cookies_file):
            print(f"{Fore.CYAN}Using cookies from: {cookies_file}{Style.RESET_ALL}")
            base_cmd.extend(["--cookies", cookies_file])

        base_cmd.append(url)

        print(f"{Fore.CYAN}- {url} {Style.RESET_ALL}")
        
        result = subprocess.run(base_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        
        if result.returncode != 0:
            print(f"\n{Fore.RED}An error occurred while downloading audio (Exit Code: {result.returncode}).{Style.RESET_ALL}")
            if result.stderr:
                stderr_lines = result.stderr.decode().strip().split('\n')
                last_lines = stderr_lines[-3:] if len(stderr_lines) > 3 else stderr_lines
                for line in last_lines:
                    print(f"{Fore.RED}{line}{Style.RESET_ALL}")
            return None

        get_filename_cmd = [
            "yt-dlp",
            "--extractor-args", "youtube:player_client=default,-ios",
            "--get-filename",
            "-f", "bestaudio[ext=m4a][acodec^=mp4a]",
            "-o", output_template + ".%(ext)s",
        ]
        
        if cookies_file and os.path.exists(cookies_file):
            get_filename_cmd.extend(["--cookies", cookies_file])
        get_filename_cmd.append(url)
        
        filename_result = subprocess.run(get_filename_cmd, capture_output=True, text=True)
        final_filepath = None
        
        if filename_result.returncode == 0:
            expected_filename = filename_result.stdout.strip().splitlines()[-1]
            # For the new method, the extension is already included in the filename
            final_filepath = expected_filename
            
            if debug:
                print(f"{Fore.BLUE}[DEBUG] Expected filename: {final_filepath}{Style.RESET_ALL}")
            
            # Verify the file exists
            if not os.path.exists(final_filepath):
                if debug:
                    print(f"{Fore.BLUE}[DEBUG] Expected file not found: {final_filepath}{Style.RESET_ALL}")
                final_filepath = None
        else:
            if debug:
                print(f"{Fore.BLUE}[DEBUG] Could not get expected filename from yt-dlp{Style.RESET_ALL}")

        if not final_filepath:
            files = []
            for f in os.listdir(download_folder):
                f_path = os.path.join(download_folder, f)
                # Skip files with .part extension
                if os.path.isfile(f_path) and not f.endswith('.part'):
                    files.append(f_path)
            
            if files:
                final_filepath = max(files, key=os.path.getmtime)
                
                if debug:
                    print(f"{Fore.BLUE}[DEBUG] Found most recent file: {final_filepath}{Style.RESET_ALL}")
            else:
                print(f"\n{Fore.RED}Could not locate downloaded audio file.{Style.RESET_ALL}")
                return None

        max_wait_time = 30
        wait_interval = 1
        waited_time = 0
        
        while waited_time < max_wait_time:
            if os.path.exists(final_filepath):
                # Additional check to ensure the file doesn't have .part extension
                if not final_filepath.endswith('.part'):
                    try:
                        if os.path.getsize(final_filepath) > 0:
                            if debug:
                                print(f"{Fore.BLUE}[DEBUG] File found and non-empty after {waited_time} seconds{Style.RESET_ALL}")
                            break
                    except OSError:
                        if debug:
                            print(f"{Fore.BLUE}[DEBUG] File temporarily inaccessible, waiting...{Style.RESET_ALL}")
                        pass
                else:
                    if debug:
                        print(f"{Fore.BLUE}[DEBUG] Found .part file, waiting for final file... ({waited_time}s){Style.RESET_ALL}")
            elif debug:
                print(f"{Fore.BLUE}[DEBUG] File not found yet, waiting... ({waited_time}s){Style.RESET_ALL}")
                
            time.sleep(wait_interval)
            waited_time += wait_interval
        
        if waited_time >= max_wait_time:
            print(f"{Fore.YELLOW}Warning: File download may not be complete yet.{Style.RESET_ALL}")

        try:
            time.sleep(1)
            
            # Check that the file exists and is not a .part file
            if os.path.exists(final_filepath) and not final_filepath.endswith('.part'):
                file_size = os.path.getsize(final_filepath)
                
                if debug:
                    print(f"{Fore.BLUE}[DEBUG] Initial file size: {file_size} bytes{Style.RESET_ALL}")
                
                if file_size <= 0:
                    time.sleep(2)
                    file_size = os.path.getsize(final_filepath)
                    
                    if debug:
                        print(f"{Fore.BLUE}[DEBUG] File size after additional wait: {file_size} bytes{Style.RESET_ALL}")
                
                if file_size <= 0:
                    print(f"{Fore.YELLOW}Warning: Downloaded file appears to be empty or missing.{Style.RESET_ALL}")
                    return None
                elif file_size < 1024:
                    print(f"{Fore.YELLOW}Warning: Downloaded file is very small ({file_size} bytes).{Style.RESET_ALL}")
                else:
                    if debug:
                        print(f"{Fore.BLUE}[DEBUG] File verification passed: {file_size} bytes.{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}Error: Downloaded file not found at expected location or is a temporary .part file.{Style.RESET_ALL}")
                return None
        except Exception as e:
            print(f"{Fore.YELLOW}Warning: Could not verify file size: {e}{Style.RESET_ALL}")
  
        return final_filepath

    except subprocess.TimeoutExpired:
        print(f"\n{Fore.RED}Download timed out.{Style.RESET_ALL}")
        return None
    except PermissionError:
        print(f"\n{Fore.RED}Permission denied when accessing files.{Style.RESET_ALL}")
        return None
    except FileNotFoundError:
        print(f"\n{Fore.RED}Required file not found.{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"\n{Fore.RED}An unexpected error occurred: {e}{Style.RESET_ALL}")
        return None
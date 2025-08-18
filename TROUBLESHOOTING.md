# Troubleshooting Guide

This guide will help you resolve common issues with the playlist downloader script.

## Common Issues and Solutions

### 1. Script runs but doesn't download anything

**Problem**: The script processes the playlist but doesn't download any files.

**Solutions**:
- Make sure you're providing a valid playlist URL (not a single video URL)
- Check that the playlist is publicly accessible
- Try using the verbose flag (`-v`) to see detailed output:
  ```bash
  python download_playlist.py "YOUR_PLAYLIST_URL" -v
  ```

### 2. "yt-dlp not found" error

**Problem**: Error message saying "yt-dlp not found".

**Solutions**:
- Make sure yt-dlp is installed as an executable:
  - Windows: Download the latest release from https://github.com/yt-dlp/yt-dlp/releases
  - macOS: `brew install yt-dlp`
  - Linux: `sudo apt install yt-dlp` (Ubuntu/Debian) or equivalent
- Check that yt-dlp is in your PATH:
  ```bash
  yt-dlp --version
  ```

### 3. "ffmpeg not found" error

**Problem**: Error message saying "ffmpeg not found" or "Postprocessing failed".

**Solutions**:
- Install ffmpeg:
  - Windows: Download from https://ffmpeg.org/download.html
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg` (Ubuntu/Debian)
- Make sure ffmpeg is in your PATH:
  ```bash
  ffmpeg -version
  ```

### 4. Permission errors

**Problem**: Error messages about not being able to write files.

**Solutions**:
- Make sure you have write permissions to the output directory
- Try specifying a different output directory you have access to:
  ```bash
  python download_playlist.py "YOUR_PLAYLIST_URL" -o "./my_downloads"
  ```

### 5. Age-restricted or private content

**Problem**: Can't download age-restricted or private playlists.

**Solutions**:
- Use cookies from an authenticated session:
  ```bash
  python download_playlist.py "YOUR_PLAYLIST_URL" --cookies cookies.txt
  ```
- To export cookies, use a browser extension like "Get cookies.txt" for Chrome/Firefox

### 6. Slow downloads or connection errors

**Problem**: Downloads are very slow or fail with connection errors.

**Solutions**:
- Try increasing the sleep interval:
  ```bash
  python download_playlist.py "YOUR_PLAYLIST_URL" --extra-args "--sleep-interval 10"
  ```
- Check your internet connection
- Try again later when network conditions improve

## Testing the Setup

To verify that everything is working correctly:

1. Test yt-dlp installation:
   ```bash
   yt-dlp --version
   ```

2. Test ffmpeg installation:
   ```bash
   ffmpeg -version
   ```

3. Test with a simple single video (not a playlist):
   ```bash
   yt-dlp -x --audio-format aac "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -o "test.%(ext)s"
   ```

4. If that works, try the full script with verbose output:
   ```bash
   python download_playlist.py "YOUR_PLAYLIST_URL" -v
   ```

## Advanced Troubleshooting

If you're still having issues:

1. Run the script with maximum verbosity to see all output:
   ```bash
   python download_playlist.py "YOUR_PLAYLIST_URL" -v
   ```

2. Try running the underlying yt-dlp command directly:
   ```bash
   yt-dlp -x --audio-format aac --audio-quality 0 --sleep-interval 5 --print "Downloading %(playlist_index)s - %(title)s" -o "./downloads/%(playlist)s/%(playlist_index)02d - %(title)s.%(ext)s" --yes-playlist "YOUR_PLAYLIST_URL"
   ```

3. Check the yt-dlp documentation for additional options:
   ```bash
   yt-dlp --help
   ```

## Getting Help

If you're still having trouble:

1. Make sure all requirements are installed correctly
2. Check that you're using a valid, accessible playlist URL
3. Try the verbose mode to see detailed error messages
4. Search the yt-dlp GitHub issues page for similar problems
5. Consider posting your issue with the full verbose output for help
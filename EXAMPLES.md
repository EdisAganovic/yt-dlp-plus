# Example Usage

Here are some example commands for using the download_playlist.py script:

## Basic Usage

Download a public playlist:
```
python download_playlist.py "https://www.youtube.com/playlist?list=PLirAqAtl_h2r5g8xGXRWhy4gUx86Iepz4"
```

## Advanced Usage

Download to a custom directory:
```
python download_playlist.py "https://www.youtube.com/playlist?list=PLirAqAtl_h2r5g8xGXRWhy4gUx86Iepz4" -o "./my_music"
```

Download with cookies (for private or age-restricted content):
```
python download_playlist.py "https://www.youtube.com/playlist?list=PLirAqAtl_h2r5g8xGXRWhy4gUx86Iepz4" --cookies "./cookies.txt"
```

Download with full output (for debugging):
```
python download_playlist.py "https://www.youtube.com/playlist?list=PLirAqAtl_h2r5g8xGXRWhy4gUx86Iepz4" -v
```

## Windows Batch File

On Windows, you can also use the batch file:
```
download_playlist.bat "https://www.youtube.com/playlist?list=PLirAqAtl_h2r5g8xGXRWhy4gUx86Iepz4"
```
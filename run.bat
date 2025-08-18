@echo off
echo Starting yt-dlp playlist downloader...
echo.

set /p playlist_url="Enter the playlist URL: "
echo.

if "%playlist_url%"=="" (
    echo No URL entered. Exiting...
    pause
    exit /b
)

yt-dlp-plus.exe "%playlist_url%"
echo.
echo Download completed!
pause
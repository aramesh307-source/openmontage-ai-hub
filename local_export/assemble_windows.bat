@echo off
setlocal
if "%~2"=="" (
  echo Usage: assemble_windows.bat clips.txt output.mp4
  echo clips.txt must be an FFmpeg concat demuxer list with local clip paths.
  exit /b 2
)
where ffmpeg >nul 2>nul || (echo FFmpeg not found in PATH.& exit /b 3)
ffmpeg -y -f concat -safe 0 -i "%~1" -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24,format=yuv420p" -c:v libx264 -preset medium -crf 20 -an -movflags +faststart "%~2"
if errorlevel 1 exit /b 4
echo Export complete: %~2

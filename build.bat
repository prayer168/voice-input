@echo off
echo Installing PyInstaller...
python -m pip install pyinstaller --quiet
if errorlevel 1 (
    echo ERROR: PyInstaller install failed
    pause
    exit /b 1
)

echo Building EXE...
pyinstaller VoiceInput.spec --noconfirm
if errorlevel 1 (
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo.
echo Build complete! Output: dist\VoiceInput\VoiceInput.exe
pause

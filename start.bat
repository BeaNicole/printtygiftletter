@echo off
echo Starting a local server. Your page: http://localhost:8000/book-gift.html
echo (close this window to stop it)
start "" /b cmd /c "timeout /t 2 /nobreak >nul & start http://localhost:8000/book-gift.html"
py -m http.server 8000 2>nul || python -m http.server 8000

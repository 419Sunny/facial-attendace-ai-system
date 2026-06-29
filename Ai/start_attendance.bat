@echo off
echo Starting PHP server...
cd /d "C:\Users\emman\Desktop\Ai\Attendance"
start "PHP Server" php -S localhost:8000
timeout /t 2 /nobreak >nul
echo Opening browser...
start http://localhost:8000/attendance.php
echo Server running. Close the PHP window to stop it.
@echo off
cd /d "%~dp0"
echo Starting CineMatch... (first start takes 10-20 seconds)
echo To stop the website press Ctrl + C in this window.
python -m streamlit run app.py
pause

@echo off
echo Compilando aplicación Citibank Processor...

pyinstaller --onefile --windowed ^
    --name="main1" ^
    ..\simple_processor.py

echo Compilación completada.
pause
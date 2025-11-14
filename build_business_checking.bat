@echo off
echo Compilando procesador de cuentas comerciales de Chase...
echo.

pyinstaller --onefile --windowed ^
    --name="business_checking_processor" ^
    --add-data "banking-framework;banking-framework" ^
    business_checking_processor.py

echo.
echo Compilación completada.
echo El ejecutable se encuentra en la carpeta 'dist'
pause
# Procesador de Estados de Cuenta Citibank

Una aplicación avanzada para procesar estados de cuenta bancarios de Citibank, extraer transacciones y exportar a Excel con formato profesional.

## Características

- **Procesamiento Automático**: Extrae automáticamente transacciones, balances y fechas de PDFs de Citibank
- **Interfaz Gráfica**: GUI intuitiva con barra de progreso y vista previa de archivos
- **Exportación Excel**: Formato profesional con fórmulas dinámicas y totales mensuales
- **Sistema de Logging**: Seguimiento completo de operaciones y errores
- **Validación Avanzada**: Verificación de balances y detección de formatos
- **Multi-banco**: Arquitectura extensible para otros bancos (BOFA, etc.)

## Requisitos del Sistema

- Python 3.8+
- Windows 10/11
- PDFs de estados de cuenta de Citibank

## Instalación

1. Clona o descarga el proyecto
2. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

## Uso

### Desde Código Fuente

```bash
python src/main.py
```

### Ejecutable Compilado

Ejecuta `main1.exe` desde la carpeta `dist/`

### Pasos de Uso

1. **Seleccionar Archivos**: Haz clic en "Seleccionar Archivos PDF" y elige tus statements de Citibank
2. **Procesar**: La aplicación detectará automáticamente las páginas y procesará los datos
3. **Exportar**: Elige la ubicación para guardar el archivo Excel
4. **Verificar**: Revisa los logs para confirmar el procesamiento exitoso

## Estructura del Proyecto

```
nuevo-procesador-citibank/
├── src/
│   ├── main.py                 # Aplicación principal
│   ├── gui.py                  # Interfaz gráfica
│   ├── pdf_processor.py        # Procesamiento de PDFs
│   ├── data_processor.py       # Procesamiento de datos
│   ├── excel_exporter.py       # Exportación a Excel
│   └── config.py              # Configuraciones
├── tests/
│   ├── test_pdf_processing.py
│   ├── test_data_processing.py
│   └── sample_pdfs/           # PDFs de ejemplo
├── docs/
│   ├── README.md
│   └── usage_guide.md
├── requirements.txt
├── setup.py
└── build.bat                  # Script de compilación
```

## Formato de Salida Excel

El archivo Excel generado incluye:

- **Columna A**: Fecha (MM/DD/YY)
- **Columna B**: Check (número de cheque o tipo especial)
- **Columna C**: Descripción de la transacción
- **Columna D**: Cuenta (vacío)
- **Columna E**: Depósitos (montos positivos)
- **Columna F**: Débitos (montos negativos)
- **Columna G**: Balance (calculado con fórmulas)

### Características Especiales

- **Totales Mensuales**: Filas con sumas automáticas por mes
- **Fórmulas Dinámicas**: Balances calculados automáticamente
- **Formato Condicional**: Resaltado de totales mensuales
- **Validación de Datos**: Verificación del balance inicial

## Sistema de Logging

La aplicación mantiene un registro detallado de todas las operaciones:

- Procesamiento de PDFs
- Extracción de datos
- Errores y advertencias
- Operaciones de exportación

Los logs se guardan en `citibank_processor.log` y se pueden visualizar desde la interfaz.

## Desarrollo

### Ejecutar Tests

```bash
python -m unittest tests/
```

### Compilar Ejecutable

```bash
./build.bat
```

Esto genera `dist/main1.exe` listo para distribución.

## Solución de Problemas

### PDFs No Reconocidos

- Verifica que los PDFs sean statements válidos de Citibank
- Asegúrate de que no estén protegidos por contraseña
- Revisa los logs para detalles específicos del error

### Errores de Balance

- Verifica el balance inicial en la celda G2 del Excel
- Compara con el balance real del statement
- Los balances se calculan automáticamente con fórmulas

### Problemas de Rendimiento

- PDFs muy grandes pueden tardar más en procesarse
- La aplicación procesa automáticamente todas las páginas válidas

## Licencia

Este proyecto es de uso privado. No distribuir sin autorización.

## Soporte

Para soporte técnico, revisa los logs de la aplicación o contacta al desarrollador.
# Estructura del Proyecto - Funciones Reutilizables

## 📁 Estructura Recomendada

```
tu-proyecto/
├── core/                          # Funciones base reutilizables
│   ├── pdf_reader.py             # read_pdf_text() - Extrae texto de PDFs
│   ├── text_parser.py            # Funciones de parsing de texto
│   └── data_processor.py         # Procesamiento de datos bancarios
├── processors/                   # Procesadores específicos por banco
│   ├── chase_processor.py        # Lógica específica de Chase
│   ├── citibank_processor.py     # Lógica específica de Citibank
│   └── bofa_processor.py         # Lógica específica de Bank of America
├── output/                       # Funciones de exportación
│   ├── excel_writer.py           # Exportar a Excel
│   └── csv_writer.py             # Exportar a CSV
├── utils/                        # Utilidades generales
│   ├── file_utils.py             # Manejo de archivos
│   └── validation_utils.py       # Validaciones
└── main.py                       # Punto de entrada principal
```

## 🎯 Función read_pdf_text() - Ubicación y Uso

### 📍 **Ubicación Actual:**
- Archivo: `core/pdf_reader.py`
- Ruta completa: `tu-proyecto/core/pdf_reader.py`

### 📝 **Por qué esta ubicación:**
- ✅ **Core**: Es una función base que puede ser usada por cualquier procesador
- ✅ **Reutilizable**: No depende de lógica específica de un banco
- ✅ **Estable**: No cambia frecuentemente
- ✅ **Testeable**: Fácil de probar de forma aislada

### 🚀 **Cómo usar en cualquier archivo:**

```python
# En cualquier archivo .py de tu proyecto:

# Opción 1: Importar función específica
from core.pdf_reader import read_pdf_text

texto = read_pdf_text("statement.pdf")

# Opción 2: Importar módulo completo
import core.pdf_reader as pdf_reader

texto = pdf_reader.read_pdf_text("statement.pdf")
```

## 📚 Otras Funciones Reutilizables

### En `core/text_parser.py`:
```python
from core.text_parser import extract_dates, extract_amounts, clean_text
```

### En `core/data_processor.py`:
```python
from core.data_processor import validate_transaction, calculate_balance
```

### En `output/excel_writer.py`:
```python
from output.excel_writer import write_excel_with_formulas
```

## 🔧 Instalación y Configuración

### 1. **Requisitos:**
```bash
pip install pdfplumber pandas openpyxl
```

### 2. **Estructura de importaciones:**
```python
# En main.py o cualquier script
import sys
sys.path.append('.')  # Para importar módulos locales

from core.pdf_reader import read_pdf_text
from processors.chase_processor import process_chase_statement
from output.excel_writer import export_to_excel
```

### 3. **Uso típico:**
```python
def main():
    # 1. Extraer texto (reutilizable)
    texto = read_pdf_text("chase_statement.pdf")

    # 2. Procesar según banco (específico)
    datos = process_chase_statement(texto)

    # 3. Exportar (reutilizable)
    export_to_excel(datos, "resultado.xlsx")
```

## 🎯 Ventajas de esta estructura:

- **🔄 Reutilización**: Funciones core se usan en múltiples procesadores
- **🧪 Testeabilidad**: Cada función se puede probar por separado
- **📦 Modularidad**: Cambios en un módulo no afectan otros
- **🚀 Escalabilidad**: Fácil agregar nuevos bancos o formatos
- **🛠️ Mantenibilidad**: Código organizado y fácil de entender

## 📋 Checklist para nuevas funciones:

- [ ] ¿Es reutilizable por múltiples bancos? → `core/`
- [ ] ¿Es específica de un banco? → `processors/nombre_banco_processor.py`
- [ ] ¿Exporta datos? → `output/`
- [ ] ¿Utilidad general? → `utils/`

¡Esta estructura hace que tu código sea profesional, mantenible y fácil de expandir!
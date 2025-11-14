# 🏦 Banking PDF Processor

[![PyPI version](https://badge.fury.io/py/banking-pdf-processor.svg)](https://badge.fury.io/py/banking-pdf-processor)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Librería Python para procesar statements bancarios en PDF y extraer datos estructurados de transacciones, balances y movimientos financieros.

## ✨ Características

- 🔍 **Extracción de texto** de PDFs bancarios
- 🏦 **Soporte multi-banco** (Chase, Citibank, Bank of America)
- 📊 **Análisis de transacciones** automático
- 📈 **Exportación a Excel/CSV** con fórmulas
- 🛡️ **Validación de datos** robusta
- 🚀 **API simple** y fácil de usar

## 🚀 Instalación

```bash
pip install banking-pdf-processor
```

O desde el código fuente:

```bash
git clone https://github.com/tu-usuario/banking-pdf-processor.git
cd banking-pdf-processor
pip install -e .
```

## 💡 Uso Rápido

```python
from banking_processor import read_pdf_text, process_chase_statement

# Extraer texto de PDF bancario
texto = read_pdf_text("chase_statement.pdf")
print(f"Extraído: {len(texto)} caracteres")

# Procesar statement completo
datos = process_chase_statement("chase_statement.pdf")

# Exportar a Excel
from banking_processor.output import export_to_excel
export_to_excel(datos, "resultado.xlsx")
```

## 📚 Funciones por Categoría

### 🔍 Extracción de Texto
| Función | Descripción |
|---------|-------------|
| `read_pdf_text(pdf_path)` | Extrae texto completo de PDFs bancarios |
| `extract_structured_text(pdf_path)` | Extrae texto preservando estructura |

### 🏦 Procesamiento por Banco
| Función | Descripción |
|---------|-------------|
| `process_chase_statement(pdf_path)` | Procesa statements de Chase Business Checking |
| `process_citibank_statement(pdf_path)` | Procesa statements de Citibank |
| `process_bofa_statement(pdf_path)` | Procesa statements de Bank of America |

### 📊 Análisis de Datos
| Función | Descripción |
|---------|-------------|
| `extract_transactions(text)` | Extrae transacciones del texto |
| `calculate_balances(transactions)` | Calcula balances acumulados |
| `validate_transaction_data(data)` | Valida integridad de datos |

### 📈 Exportación
| Función | Descripción |
|---------|-------------|
| `export_to_excel(data, filename)` | Exporta a Excel con fórmulas automáticas |
| `export_to_csv(data, filename)` | Exporta a CSV plano |
| `export_to_json(data, filename)` | Exporta a JSON estructurado |

## 📖 Ejemplos Completos

### Procesar Statement de Chase

```python
from banking_processor import process_chase_statement, export_to_excel

# Procesar PDF
datos = process_chase_statement("chase_business_checking.pdf")

# Ver resumen
print(f"Transacciones encontradas: {len(datos['transactions'])}")
print(f"Balance inicial: ${datos['initial_balance']}")
print(f"Balance final: ${datos['final_balance']}")

# Exportar
export_to_excel(datos, "chase_procesado.xlsx")
```

### Procesamiento Batch

```python
from banking_processor import read_pdf_text
import os

# Procesar múltiples PDFs
pdf_folder = "statements/"
resultados = {}

for filename in os.listdir(pdf_folder):
    if filename.endswith(".pdf"):
        pdf_path = os.path.join(pdf_folder, filename)
        texto = read_pdf_text(pdf_path)
        resultados[filename] = {
            'caracteres': len(texto),
            'lineas': len(texto.split('\n'))
        }

# Mostrar resultados
for pdf, info in resultados.items():
    print(f"{pdf}: {info['caracteres']} caracteres, {info['lineas']} líneas")
```

## 🏗️ Arquitectura

```
banking-pdf-processor/
├── src/banking_processor/
│   ├── core/                    # Funciones base reutilizables
│   │   ├── pdf_reader.py       # Extracción de texto PDF
│   │   ├── text_parser.py      # Parsing de texto
│   │   └── data_validator.py   # Validaciones
│   ├── processors/             # Procesadores específicos
│   │   ├── chase.py           # Lógica Chase
│   │   ├── citibank.py        # Lógica Citibank
│   │   └── bofa.py            # Lógica BofA
│   └── output/                 # Exportadores
│       └── excel_writer.py     # Exportación Excel
├── tests/                      # Tests unitarios
├── docs/                       # Documentación
└── examples/                   # Ejemplos de uso
```

## 🧪 Tests

```bash
# Ejecutar tests
pytest

# Con cobertura
pytest --cov=banking_processor --cov-report=html
```

## 📋 Requisitos

- Python 3.8+
- pdfplumber >= 0.9.0
- pandas >= 1.5.0
- openpyxl >= 3.0.0

## 🤝 Contribuir

1. Fork el proyecto
2. Crea tu rama de feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para más detalles.

## 🙏 Agradecimientos

- [pdfplumber](https://github.com/jsvine/pdfplumber) - Para extracción de texto PDF
- [pandas](https://pandas.pydata.org/) - Para manipulación de datos
- [openpyxl](https://openpyxl.readthedocs.io/) - Para exportación Excel

## 📞 Soporte

- 🐛 [Reportar Issues](https://github.com/tu-usuario/banking-pdf-processor/issues)
- 💬 [Discusiones](https://github.com/tu-usuario/banking-pdf-processor/discussions)
- 📧 Email: tu-email@ejemplo.com

---

⭐ Si este proyecto te ayuda, ¡dale una estrella en GitHub!
# Framework de Procesamiento de Estados de Cuenta Bancarios

Este framework permite procesar estados de cuenta bancarios de diferentes instituciones financieras y convertirlos a un formato Excel estandarizado.

## 🚀 Inicio Rápido

### Para Usuarios

1. **Ejecutar la aplicación:**
   ```bash
   cd banking-framework
   python banking_processor_app.py
   ```

2. **Seleccionar PDF del banco** (la aplicación detecta automáticamente el tipo de banco)

3. **Exportar a Excel** con formato estandarizado

### Para Desarrolladores

#### Agregar un Nuevo Banco

1. **Usar el script automático:**
   ```bash
   python scripts/new_bank_setup.py chase "Chase Bank"
   ```

2. **Configurar el procesador específico:**
   - Editar `banks/chase_processor.py`
   - Ajustar `config/banks/chase.json`

3. **Probar con PDF real:**
   ```bash
   python banking_processor_app.py
   ```

## 📁 Estructura del Proyecto

```
banking-framework/
├── banking_processor_app.py    # Aplicación principal (GUI)
├── core/                       # Lógica central del framework
│   ├── base_bank_processor.py  # Clase base abstracta
│   └── bank_processor_factory.py # Fábrica de procesadores
├── banks/                      # Implementaciones específicas por banco
│   └── bofa_processor.py       # Procesador Bank of America
├── config/                     # Configuraciones
│   └── banks/
│       └── bofa.json          # Configuración BOFA
├── utils/                      # Utilidades compartidas
├── tests/                      # Pruebas unitarias
├── docs/                       # Documentación
└── scripts/                    # Scripts de automatización
    └── new_bank_setup.py      # Configuración de nuevos bancos
```

## 🏦 Bancos Soportados

### ✅ Bank of America (BOFA)
- **Detección automática:** Busca "Bank of America" o "bankofamerica.com"
- **Secciones procesadas:** Deposits, Withdrawals, Checks, Service fees
- **Formato de checks:** Tabular de dos columnas
- **Balance inicial:** Desde sección "Account summary"

## 📊 Formato Excel de Salida

| Columna | Nombre | Descripción |
|---------|--------|-------------|
| A | Date | Fecha en formato mm/dd/yyyy |
| B | Check | Número de check o "Zelle" para transferencias |
| C | Description | Descripción de la transacción |
| D | Account | Siempre vacío |
| E | Deposits | Montos positivos (depósitos) |
| F | Debits | Montos negativos (retiros, checks, fees) |
| G | Balance | Balance acumulado (formato 0.00) |

### Características Especiales

- **Resaltado amarillo:** Última transacción de cada mes
- **Totales mensuales:** Con fórmulas SUM automáticas
- **Comentario en G2:** "Verifica el balance real con el statement"
- **Validación de datos:** Mensaje emergente en G2
- **Fórmulas dinámicas:** Balance se calcula automáticamente

## 🔧 Configuración de Nuevo Banco

### Paso 1: Crear Archivos Básicos
```bash
python scripts/new_bank_setup.py NOMBRE_BANCO "Nombre Completo del Banco"
```

Esto crea automáticamente:
- `banks/nombre_banco_processor.py` (plantilla)
- `config/banks/nombre_banco.json` (configuración)
- `tests/test_nombre_banco_processor.py` (pruebas)

### Paso 2: Analizar PDF del Banco

1. **Abrir PDF** y identificar:
   - Marcadores de sección (Deposits, Withdrawals, etc.)
   - Formato de fechas
   - Formato de montos
   - Estructura de checks
   - Ubicación del balance inicial

2. **Editar configuración JSON:**
   ```json
   {
     "bank_name": "Nombre del Banco",
     "detection_indicators": ["palabra1", "palabra2"],
     "sections": {
       "deposits": "Marcador de depósitos",
       "withdrawals": "Marcador de retiros",
       "checks": "Marcador de checks",
       "fees": "Marcador de fees"
     }
   }
   ```

### Paso 3: Implementar Lógica Específica

Editar `banks/nombre_banco_processor.py`:

```python
def extract_transactions(self, pdf_path, pages):
    # Implementar parsing específico del banco
    # Seguir la estructura de bofa_processor.py como ejemplo
    pass

def extract_initial_balance(self, pdf_path):
    # Implementar extracción de balance inicial
    # Buscar marcadores específicos del banco
    pass
```

### Paso 4: Probar y Ajustar

```bash
# Ejecutar pruebas
python -m pytest tests/test_nombre_banco_processor.py

# Probar con aplicación
python banking_processor_app.py
```

## 🧪 Sistema de Pruebas

Cada banco tiene sus propias pruebas unitarias:

```bash
# Ejecutar todas las pruebas
python -m pytest tests/

# Ejecutar pruebas de un banco específico
python -m pytest tests/test_bofa_processor.py
```

## 📚 API Reference

### Clase BaseBankProcessor

```python
class BaseBankProcessor(ABC):
    def extract_initial_balance(self, pdf_path):
        """Extrae balance inicial del PDF"""

    def extract_transactions(self, pdf_path, pages):
        """Extrae transacciones del PDF"""

    def get_section_markers(self):
        """Retorna marcadores de sección"""

    def detect_bank_type(self, pdf_path):
        """Detecta si el PDF pertenece a este banco"""
```

### BankProcessorFactory

```python
factory = BankProcessorFactory()
processor = factory.create_processor('bofa')
bank_code = factory.detect_bank(pdf_path)
```

## 🚨 Solución de Problemas

### Problema: Banco no detectado
- Verificar `detection_indicators` en el JSON de configuración
- Agregar más palabras clave del PDF

### Problema: Transacciones no extraídas
- Revisar marcadores de sección en `sections`
- Verificar formato de parsing en el procesador

### Problema: Balance incorrecto
- Revisar `balance_section` y `balance_marker`
- Verificar lógica de extracción de balance

## 🤝 Contribución

1. Fork el proyecto
2. Crear rama para nuevo banco: `git checkout -b add-bank-NOMBRE`
3. Implementar procesador y configuración
4. Agregar pruebas
5. Hacer pull request

## 📄 Licencia

Este proyecto es de uso interno. No distribuir sin autorización.
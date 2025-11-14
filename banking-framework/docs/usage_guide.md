# Guía de Uso del Framework de Procesamiento Bancario

## 🎯 Para Usuarios Finales

### Paso 1: Instalar Dependencias
```bash
pip install pdfplumber pandas openpyxl
```

### Paso 2: Ejecutar la Aplicación
```bash
cd banking-framework
python banking_processor_app.py
```

### Paso 3: Procesar un Estado de Cuenta

1. **Hacer clic en "Seleccionar Archivos PDF"**
2. **Elegir el PDF** del estado de cuenta bancario
3. **Verificar detección automática** del banco en la etiqueta
4. **Hacer clic en "Procesar y Exportar a Excel"**
5. **Elegir ubicación** para guardar el archivo Excel

### Resultado Final
Obtendrás un archivo Excel con:
- ✅ Todas las transacciones organizadas
- ✅ Balance calculado automáticamente
- ✅ Última transacción de cada mes resaltada en amarillo
- ✅ Totales mensuales con fórmulas SUM
- ✅ Formato profesional y consistente

## 🛠️ Para Desarrolladores - Agregar Nuevo Banco

### Método Rápido (Recomendado)
```bash
# Crear estructura completa automáticamente
python scripts/new_bank_setup.py chase "Chase Bank"
```

### Método Manual (Avanzado)

#### 1. Crear Procesador del Banco
```python
# Archivo: banks/chase_processor.py
from core.base_bank_processor import BaseBankProcessor

class ChaseProcessor(BaseBankProcessor):
    def extract_initial_balance(self, pdf_path):
        # Lógica específica de Chase
        pass

    def extract_transactions(self, pdf_path, pages):
        # Parsing específico de Chase
        pass
```

#### 2. Crear Configuración JSON
```json
// Archivo: config/banks/chase.json
{
  "bank_name": "Chase Bank",
  "detection_indicators": ["Chase", "chase.com"],
  "sections": {
    "deposits": "Deposits and Credits",
    "withdrawals": "Payments and Debits",
    "checks": "Checks Paid",
    "fees": "Fees Charged"
  }
}
```

#### 3. Registrar en la Fábrica
```python
# Archivo: core/bank_processor_factory.py
from banks.chase_processor import ChaseProcessor

# Agregar al diccionario bank_classes
'chase': ChaseProcessor,
```

## 📋 Checklist para Nuevo Banco

### Antes de Implementar
- [ ] Obtener PDF de muestra del banco
- [ ] Identificar marcadores de sección
- [ ] Analizar formato de fechas y montos
- [ ] Localizar sección de balance inicial

### Durante la Implementación
- [ ] Crear procesador con script automático
- [ ] Configurar detection_indicators
- [ ] Implementar extract_initial_balance()
- [ ] Implementar extract_transactions()
- [ ] Probar con PDF real

### Después de Implementar
- [ ] Ejecutar pruebas unitarias
- [ ] Verificar formato Excel de salida
- [ ] Probar con múltiples PDFs
- [ ] Documentar casos especiales

## 🔍 Solución de Problemas Comunes

### "Banco no detectado"
```json
// Agregar más indicadores en config/banks/banco.json
"detection_indicators": [
  "Nombre del Banco",
  "sitio.com",
  "otra palabra clave"
]
```

### "Transacciones no aparecen"
- Verificar marcadores de sección en configuración
- Revisar formato de parsing en el procesador
- Comparar con formato de PDF real

### "Balance incorrecto"
- Verificar sección de balance en configuración
- Revisar lógica de extracción de montos
- Comparar con PDF original

## 📊 Formato Excel Detallado

### Columnas Principales
- **A (Date):** Fecha en formato mm/dd/yyyy
- **B (Check):** Número de check o identificador especial
- **C (Description):** Descripción de la transacción
- **D (Account):** Siempre vacío
- **E (Deposits):** Montos positivos
- **F (Debits):** Montos negativos
- **G (Balance):** Balance acumulado

### Características Especiales
- **Fila 2 (G2):** Balance inicial + comentario + validación
- **Resaltado amarillo:** Última transacción de cada mes
- **Totales mensuales:** Filas grises con fórmulas SUM
- **Fórmulas dinámicas:** Balance se recalcula automáticamente

## 🚀 Ejemplos de Uso

### Procesar BOFA (ya implementado)
```python
from core.bank_processor_factory import BankProcessorFactory

factory = BankProcessorFactory()
processor = factory.create_processor('bofa')

transactions, balance = processor.process_pdf('bofa_statement.pdf')
```

### Agregar Nuevo Banco Programáticamente
```python
# Crear configuración
config = {
    'bank_name': 'Nuevo Banco',
    'detection_indicators': ['nuevo', 'banco.com'],
    'sections': {...}
}

# Crear procesador
processor = NuevoBancoProcessor(config)
```

## 📞 Soporte

Si encuentras problemas:

1. **Revisar logs** de la aplicación
2. **Verificar configuración** del banco
3. **Comparar con PDF original**
4. **Consultar documentación** del banco específico
5. **Ejecutar pruebas** unitarias

Para soporte técnico, revisar:
- `docs/README.md` - Documentación completa
- `tests/` - Ejemplos de pruebas
- `banks/bofa_processor.py` - Ejemplo de implementación
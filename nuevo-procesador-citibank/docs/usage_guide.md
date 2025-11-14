# Guía de Uso - Procesador Citibank

## Inicio Rápido

1. **Ejecuta la aplicación**: Doble clic en `main1.exe` o ejecuta `python src/main.py`
2. **Selecciona PDFs**: Usa el botón "Seleccionar Archivos PDF" para elegir tus statements
3. **Procesa**: Haz clic en "Procesar y Exportar a Excel"
4. **Guarda**: Elige dónde guardar el archivo Excel generado

## Interfaz de Usuario

### Elementos Principales

- **Título**: "Chase Bank - Procesador de Estados de Cuenta"
- **Botón Seleccionar**: Elige archivos PDF de Citibank
- **Lista de Archivos**: Muestra archivos seleccionados y número de páginas
- **Botón Procesar**: Inicia el procesamiento (habilitado después de seleccionar archivos)
- **Barra de Progreso**: Muestra el avance del procesamiento
- **Etiqueta de Estado**: Información del proceso actual
- **Botón Ver Logs**: Muestra el registro de operaciones
- **Área de Logs**: Texto con detalles del procesamiento

### Flujo de Trabajo

```
Seleccionar PDFs → Procesar → Exportar Excel → Verificar Logs
```

## Procesamiento de PDFs

### Archivos Soportados

- Statements de Citibank en formato PDF
- Múltiples archivos por sesión
- Todas las páginas procesadas automáticamente

### Detección Automática

La aplicación detecta automáticamente:

- **Año del Statement**: Busca fechas en el documento
- **Balance Inicial**: Extrae de secciones específicas
- **Transacciones**: Identifica patrones de fecha y monto
- **Tipo de Transacción**: Depósitos vs débitos

### Secciones Procesadas

- Checking Activity
- Debits
- Credits
- Beginning Balance
- Ending Balance

## Formato de Excel Generado

### Estructura de Columnas

| Columna | Nombre | Descripción |
|---------|--------|-------------|
| A | Date | Fecha en formato MM/DD/YY |
| B | Check | Número de cheque o tipo especial |
| C | Description | Descripción de la transacción |
| D | Account | Campo vacío (reservado) |
| E | Deposits | Montos positivos (depósitos) |
| F | Debits | Montos negativos (retiros/cheques) |
| G | Balance | Balance calculado automáticamente |

### Características Especiales

#### Balance Inicial (G2)
- Editable con validación
- Comentario explicativo
- Valor por defecto extraído del PDF

#### Totales Mensuales
- Filas grises con sumas automáticas
- Aparecen al final de cada mes
- Fórmulas: `=SUM(E[start]:E[end])` y `=SUM(F[start]:F[end])`

#### Fórmulas Dinámicas
- Balance: `=G[fila_anterior] + E[fila_actual] - F[fila_actual]`
- Totales mensuales calculados automáticamente

#### Formato Condicional
- Última transacción de cada mes resaltada en amarillo
- Totales mensuales en gris claro

## Sistema de Logs

### Tipos de Mensajes

- **INFO**: Operaciones normales exitosas
- **WARNING**: Situaciones que requieren atención
- **ERROR**: Problemas que impiden el procesamiento

### Información Registrada

- Archivos procesados y páginas
- Año del statement detectado
- Balance inicial encontrado
- Número de transacciones extraídas
- Errores específicos por archivo
- Resultado de exportación

### Visualización

- **Botón "Ver Logs y Errores"**: Carga el archivo completo de logs
- **Área de Texto**: Muestra logs en tiempo real durante procesamiento
- **Archivo**: `citibank_processor.log` en el directorio de la aplicación

## Solución de Problemas

### Problemas Comunes

#### "No se pudo abrir archivo PDF"
- Verifica que el PDF no esté corrupto
- Asegúrate de que no tenga protección por contraseña
- Comprueba permisos de lectura

#### "No se encontraron transacciones"
- Verifica que sea un statement válido de Citibank
- Revisa que las páginas contengan datos de transacciones
- Consulta logs para detalles específicos

#### "Error de balance"
- Verifica el valor en G2 del Excel
- Compáralo con el balance real del statement
- Los cálculos se hacen automáticamente

#### "PDF no reconocido como Citibank"
- Confirma que sea un statement de Citibank
- Verifica que contenga los marcadores esperados
- Logs mostrarán qué marcadores se encontraron

### Verificación de Resultados

1. **Cuenta de Transacciones**: Compara con el statement original
2. **Balance Inicial**: Verifica G2 en el Excel
3. **Totales Mensuales**: Deben coincidir con los del statement
4. **Balance Final**: Debe calcularse correctamente

## Configuración Avanzada

### Archivo config.py

```python
BANK_CONFIG = {
    'citibank': {
        'detection_indicators': ['Citibank', 'CITIBANK, N. A.'],
        'sections': {
            'checking_activity': 'CHECKING ACTIVITY',
            'debits': 'Debits',
            'credits': 'Credits'
        }
    }
}

LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': 'citibank_processor.log'
}
```

### Personalización

- **Indicadores de Detección**: Agregar más términos para detectar bancos
- **Secciones**: Configurar nombres de secciones específicas
- **Logging**: Ajustar nivel y formato de logs

## Rendimiento

### Optimizaciones

- Procesamiento en hilo separado para no bloquear UI
- Extracción eficiente de texto de PDFs
- Validación por lotes de transacciones

### Limitaciones

- PDFs muy grandes (>100MB) pueden ser lentos
- Muchos archivos simultáneos aumentan tiempo de procesamiento
- Dependiente de formato consistente de statements

## Soporte Técnico

### Información para Reportar Problemas

1. **Versión de Python**: `python --version`
2. **Contenido del Log**: Archivo `citibank_processor.log`
3. **PDF de Ejemplo**: Un statement que cause problemas (sin datos sensibles)
4. **Sistema Operativo**: Windows versión
5. **Descripción del Error**: Pasos para reproducir

### Logs de Depuración

Para problemas específicos, activa modo debug en config.py:
```python
LOGGING_CONFIG = {
    'level': 'DEBUG',  # Cambiar de 'INFO' a 'DEBUG'
    ...
}
```

Esto proporciona información más detallada sobre el procesamiento interno.
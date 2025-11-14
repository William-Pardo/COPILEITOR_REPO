# Configuraciones del procesador Citibank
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

EXCEL_FORMAT = {
    'header_fill': 'CCCCCC',
    'total_fill': 'D3D3D3',
    'yellow_highlight': 'FFFF00'
}

# Configuración de logging
LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': 'citibank_processor.log'
}

# Configuración de validación
VALIDATION_CONFIG = {
    'checksum_verification': True,
    'balance_tolerance': 0.01,
    'date_format': '%m/%d/%y'
}
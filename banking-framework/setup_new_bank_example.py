#!/usr/bin/env python3
"""
Ejemplo paso a paso de cómo configurar un nuevo banco.
Este script demuestra el proceso completo para agregar un nuevo banco al framework.
"""

import os
import json
import subprocess
import sys


def demonstrate_new_bank_setup():
    """
    Demuestra cómo configurar un nuevo banco paso a paso.
    """
    print("🏦 CONFIGURACIÓN DE NUEVO BANCO - EJEMPLO PASO A PASO")
    print("=" * 60)

    # Paso 1: Usar el script automático
    print("\n📋 PASO 1: Crear estructura básica con script automático")
    print("-" * 50)

    bank_code = "chase"
    bank_name = "Chase Bank"

    print(f"Comando: python scripts/new_bank_setup.py {bank_code} \"{bank_name}\"")
    print("Esto crea automáticamente:")
    print("✅ banks/chase_processor.py (plantilla)")
    print("✅ config/banks/chase.json (configuración)")
    print("✅ tests/test_chase_processor.py (pruebas)")
    print("✅ Actualización de core/bank_processor_factory.py")

    # Simular la creación (no ejecutar realmente para evitar archivos duplicados)
    print("\n[Simulando creación - no se ejecuta realmente]")

    # Paso 2: Revisar y editar configuración
    print("\n📋 PASO 2: Revisar y editar configuración")
    print("-" * 40)

    config_example = {
        "bank_name": "Chase Bank",
        "bank_code": "CHASE",
        "detection_indicators": [
            "Chase",
            "chase.com",
            "Chase Online"
        ],
        "sections": {
            "deposits": "Deposits and Other Credits",
            "withdrawals": "Payments and Other Debits",
            "checks": "Checks Paid",
            "fees": "Fees and Interest Charged"
        },
        "parsing_rules": {
            "check_format": "single_line_per_check",
            "date_format": "MM/DD/YYYY",
            "balance_section": "Account Summary",
            "balance_marker": "Beginning Balance",
            "amount_pattern": "[\\d,]+\\.\\d{2}",
            "check_number_pattern": "\\d{4}\\*?"
        },
        "output_format": {
            "columns": [
                "Date", "Check", "Description", "Account",
                "Deposits", "Debits", "Balance"
            ],
            "date_format": "mm/dd/yyyy",
            "number_format": "0.00",
            "highlight_color": "FFFF32",
            "monthly_total_color": "FFD3D3D3"
        },
        "validation_rules": {
            "balance_comment": "Verifica el balance real con el statement",
            "data_validation_title": "Verificar el balance",
            "data_validation_message": "Por favor verifica el balance real con el statement"
        }
    }

    print("Archivo: config/banks/chase.json")
    print("Ajustar según el formato real del PDF de Chase:")
    print(json.dumps(config_example, indent=2, ensure_ascii=False))

    # Paso 3: Implementar lógica específica
    print("\n📋 PASO 3: Implementar lógica específica del banco")
    print("-" * 48)

    processor_code = '''
def extract_initial_balance(self, pdf_path):
    """Extrae balance inicial específico de Chase."""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if not text:
                    continue

                lines = text.split('\\n')
                in_summary = False

                for line in lines:
                    line = line.strip()

                    # Detectar sección Account Summary
                    if 'account summary' in line.lower():
                        in_summary = True
                        continue

                    if in_summary:
                        # Buscar "Beginning Balance" (diferente a BOFA)
                        if 'beginning balance' in line.lower():
                            amounts = re.findall(r'\\$?[\\d,]+\\.\\d{{2}}', line)
                            if amounts:
                                amount_str = amounts[-1].replace('$', '').replace(',', '')
                                return float(amount_str)
    except Exception as e:
        print(f"Error Chase balance: {e}")
    return 0.0

def extract_transactions(self, pdf_path, pages):
    """Parsing específico de transacciones Chase."""
    transactions = []

    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page_num in pages:
                if page_num > len(pdf.pages):
                    continue

                page = pdf.pages[page_num - 1]
                text = page.extract_text()
                if not text:
                    continue

                lines = text.split('\\n')
                current_section = ""
                in_section = False

                i = 0
                while i < len(lines):
                    line = lines[i].strip()
                    if not line:
                        i += 1
                        continue

                    # Marcadores específicos de Chase
                    sections = self.get_section_markers()
                    if line == sections['deposits']:
                        current_section = "DEPOSITS"
                        in_section = True
                    elif line == sections['withdrawals']:
                        current_section = "WITHDRAWALS"
                        in_section = True
                    # ... resto de la lógica específica de Chase

    except Exception as e:
        print(f"Error Chase transactions: {e}")

    return transactions
'''

    print("Archivo: banks/chase_processor.py")
    print("Implementar métodos específicos:")
    print(processor_code)

    # Paso 4: Probar
    print("\n📋 PASO 4: Probar implementación")
    print("-" * 32)

    test_commands = '''
# Ejecutar pruebas unitarias
python -m pytest tests/test_chase_processor.py

# Probar con aplicación GUI
python banking_processor_app.py

# Probar uso programático
python example_usage.py
'''

    print("Comandos para probar:")
    print(test_commands)

    # Paso 5: Documentar
    print("\n📋 PASO 5: Documentar y finalizar")
    print("-" * 33)

    documentation = '''
# Actualizar docs/README.md
- Agregar Chase a "Bancos Soportados"
- Documentar formato específico de Chase

# Actualizar docs/bank_adaptation_guide.md
- Agregar caso de estudio de Chase
- Documentar lecciones aprendidas
'''

    print("Actualizar documentación:")
    print(documentation)


def show_current_structure():
    """
    Muestra la estructura actual del framework.
    """
    print("\n📁 ESTRUCTURA ACTUAL DEL FRAMEWORK")
    print("=" * 40)

    structure = '''
banking-framework/
├── banking_processor_app.py       # 🖥️  Aplicación GUI principal
├── example_usage.py               # 📚 Ejemplos de uso programático
├── requirements.txt               # 📦 Dependencias
├── core/                          # 🏗️  Arquitectura central
│   ├── base_bank_processor.py     # 📋 Clase base abstracta
│   └── bank_processor_factory.py  # 🏭 Fábrica de procesadores
├── banks/                         # 🏦 Implementaciones por banco
│   └── bofa_processor.py          # ✅ Bank of America (completo)
├── config/                        # ⚙️  Configuraciones
│   └── banks/
│       └── bofa.json              # ✅ Config BOFA
├── utils/                         # 🔧 Utilidades (por crear)
├── tests/                         # 🧪 Pruebas (por crear)
├── docs/                          # 📖 Documentación
│   ├── README.md                  # 📋 Documentación principal
│   └── usage_guide.md             # 🚀 Guía de uso
└── scripts/                       # 🤖 Automatización
    └── new_bank_setup.py          # ⚡ Configuración automática
'''

    print(structure)


def main():
    """
    Menú principal del ejemplo.
    """
    while True:
        print("\n🎯 Framework Bancario - Ejemplo de Configuración")
        print("=" * 50)
        print("1. Ver estructura actual del framework")
        print("2. Ver proceso completo para nuevo banco")
        print("3. Ejecutar ejemplo de uso básico")
        print("0. Salir")

        choice = input("\nElige una opción: ").strip()

        if choice == "0":
            print("👋 ¡Hasta luego!")
            break
        elif choice == "1":
            show_current_structure()
        elif choice == "2":
            demonstrate_new_bank_setup()
        elif choice == "3":
            print("\n💡 Para ejecutar ejemplos:")
            print("python example_usage.py")
            print("python banking_processor_app.py")
        else:
            print("❌ Opción no válida")

        input("\nPresiona Enter para continuar...")


if __name__ == "__main__":
    main()
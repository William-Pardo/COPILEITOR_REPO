#!/usr/bin/env python3
"""
Script para configurar un nuevo banco en el framework.
Crea la estructura básica de archivos y configuraciones.
"""

import os
import json
import argparse
from pathlib import Path


def create_bank_processor_template(bank_code, bank_name):
    """
    Crea una plantilla de procesador para un nuevo banco.

    Args:
        bank_code (str): Código del banco (ej: 'chase', 'wells_fargo')
        bank_name (str): Nombre completo del banco
    """
    template = f'''"""
Procesador específico para {bank_name}.
Implementa la lógica de parsing específica para PDFs de {bank_name}.
"""

import pdfplumber
import re
from core.base_bank_processor import BaseBankProcessor


class {bank_code.title()}Processor(BaseBankProcessor):
    """
    Procesador específico para estados de cuenta de {bank_name}.
    """

    def __init__(self, config=None):
        # Configuración por defecto para {bank_name}
        if config is None:
            config = {{
                'bank_name': '{bank_name}',
                'detection_indicators': ['{bank_name.lower()}', '{bank_code}.com'],
                'sections': {{
                    'deposits': 'Deposits and other credits',
                    'withdrawals': 'Withdrawals and other debits',
                    'checks': 'Checks',
                    'fees': 'Service fees'
                }},
                'parsing_rules': {{
                    'check_format': 'tabular_two_column',
                    'date_format': 'MM/DD/YY',
                    'balance_section': 'Account summary',
                    'balance_marker': 'Beginning balance on'
                }}
            }}
        super().__init__(config)

    def get_section_markers(self):
        """Retorna los marcadores de sección para {bank_name}."""
        return self.config['sections']

    def extract_initial_balance(self, pdf_path):
        """
        Extrae el balance inicial de PDFs de {bank_name}.
        Busca específicamente en la sección "Account summary" la línea "Beginning balance on".
        """
        try:
            with pdfplumber.open(pdf_path) as pdf:
                # Buscar en todas las páginas hasta encontrar la sección de balance
                for page in pdf.pages:
                    text = page.extract_text()
                    if not text:
                        continue

                    lines = text.split('\n')
                    in_account_summary = False

                    for line in lines:
                        line = line.strip()

                        # Detectar sección de resumen de cuenta (ajustar según el banco)
                        if 'account summary' in line.lower() or 'statement summary' in line.lower():
                            in_account_summary = True
                            continue

                        # Solo buscar dentro de la sección apropiada
                        if in_account_summary:
                            # Buscar la línea de balance inicial (ajustar según el banco)
                            if 'beginning balance' in line.lower() or 'opening balance' in line.lower():
                                # Encontrar todos los montos monetarios en esta línea
                                amounts = re.findall(r'\\$?[\\d,]+\\.\\d{{2}}', line)
                                if amounts:
                                    # El último monto en esta línea debería ser el balance
                                    amount_str = amounts[-1].replace('$', '').replace(',', '')
                                    try:
                                        return float(amount_str)
                                    except ValueError:
                                        continue

        except Exception as e:
            print(f"Error extrayendo balance inicial {bank_name}: {{e}}")

        return 0.0

    def extract_transactions(self, pdf_path, pages):
        """
        Extrae transacciones de PDFs de {bank_name}.
        [DESCRIBIR EL FORMATO ESPECÍFICO DEL BANCO AQUÍ]
        """
        transactions = []

        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num in pages:
                    if page_num > len(pdf.pages):
                        continue

                    page = pdf.pages[page_num - 1]  # 0-based
                    text = page.extract_text()
                    if not text:
                        continue

                    lines = text.split('\n')
                    current_section = ""
                    in_section = False

                    i = 0
                    while i < len(lines):
                        line = lines[i].strip()
                        if not line:
                            i += 1
                            continue

                        # Detectar secciones (ajustar según el banco)
                        sections = self.get_section_markers()
                        if line == sections['deposits']:
                            current_section = "DEPOSITS"
                            in_section = True
                            i += 1
                            continue
                        elif line == sections['withdrawals']:
                            current_section = "WITHDRAWALS"
                            in_section = True
                            i += 1
                            continue
                        elif line.startswith(sections['checks']):
                            current_section = "CHECKS"
                            in_section = True
                            i += 1
                            continue
                        elif sections['fees'] in line:
                            current_section = "FEES"
                            in_section = True
                            i += 1
                            continue
                        elif any(end_marker in line.lower() for end_marker in
                                ['total deposits', 'total withdrawals', 'total checks', 'total service fees']):
                            in_section = False
                            i += 1
                            continue

                        # Procesar líneas dentro de secciones
                        if in_section and current_section:
                            # [IMPLEMENTAR LÓGICA ESPECÍFICA DEL BANCO AQUÍ]
                            # Esta es una plantilla básica - ajustar según el formato real del banco

                            if current_section == "CHECKS":
                                # Procesamiento de checks (ajustar según formato del banco)
                                parts = line.split()
                                if len(parts) >= 3:
                                    try:
                                        date1 = parts[0]
                                        check_num1 = parts[1].rstrip('*')
                                        amount1 = parts[2]

                                        transaction1 = {{
                                            'Type': 'CHECK',
                                            'Date': date1,
                                            'Check_Num': check_num1,
                                            'Amount': amount1,
                                            'Description': f"Check #{{check_num1}}",
                                            'Section': current_section
                                        }}
                                        transactions.append(transaction1)

                                        # Segundo check si existe
                                        if len(parts) >= 6:
                                            date2 = parts[3]
                                            check_num2 = parts[4].rstrip('*')
                                            amount2 = parts[5]

                                            transaction2 = {{
                                                'Type': 'CHECK',
                                                'Date': date2,
                                                'Check_Num': check_num2,
                                                'Amount': amount2,
                                                'Description': f"Check #{{check_num2}}",
                                                'Section': current_section
                                            }}
                                            transactions.append(transaction2)

                                    except (IndexError, ValueError) as e:
                                        pass

                            elif current_section in ["DEPOSITS", "WITHDRAWALS", "FEES"]:
                                # Procesamiento de otras transacciones (ajustar según formato)
                                if len(line) >= 9 and line[2] == '/' and line[5] == '/' and line[8] != '/':
                                    date = line[:8]

                                    remaining = line[8:].strip()
                                    amount_matches = re.findall(r'[\\d,]+\\.\\d{{2}}', remaining)
                                    if amount_matches:
                                        amount = amount_matches[-1]
                                        if current_section == "WITHDRAWALS":
                                            amount = f"-{{amount}}"
                                        elif current_section == "FEES":
                                            amount = f"-{{amount}}"

                                        description = remaining
                                        for match in amount_matches:
                                            description = description.replace(match, '').strip()
                                        description = re.sub(r'\\s+', ' ', description).strip()
                                        description = re.sub(r'^-+', '', description).strip()

                                        transaction = {{
                                            'Type': 'NORMAL',
                                            'Date': date,
                                            'Description': description,
                                            'Amount': amount,
                                            'Section': current_section
                                        }}
                                        transactions.append(transaction)

                        i += 1

        except Exception as e:
            print(f"Error extrayendo transacciones {bank_name} de {{pdf_path}}: {{e}}")
            import traceback
            traceback.print_exc()

        return transactions
'''

    # Crear archivo del procesador
    processor_file = f"banks/{bank_code}_processor.py"
    with open(processor_file, 'w', encoding='utf-8') as f:
        f.write(template)

    print(f"✅ Creado procesador: {processor_file}")


def create_bank_config(bank_code, bank_name):
    """
    Crea un archivo de configuración JSON para el nuevo banco.

    Args:
        bank_code (str): Código del banco
        bank_name (str): Nombre completo del banco
    """
    config = {
        "bank_name": bank_name,
        "bank_code": bank_code.upper(),
        "detection_indicators": [
            bank_name.lower(),
            f"{bank_code}.com"
        ],
        "sections": {
            "deposits": "Deposits and other credits",
            "withdrawals": "Withdrawals and other debits",
            "checks": "Checks",
            "fees": "Service fees"
        },
        "parsing_rules": {
            "check_format": "tabular_two_column",
            "date_format": "MM/DD/YY",
            "balance_section": "Account summary",
            "balance_marker": "Beginning balance on",
            "amount_pattern": "[\\d,]+\\.\\d{2}",
            "check_number_pattern": "\\d{4}\\*?"
        },
        "output_format": {
            "columns": [
                "Date",
                "Check",
                "Description",
                "Account",
                "Deposits",
                "Debits",
                "Balance"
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

    # Crear archivo de configuración
    config_file = f"config/banks/{bank_code}.json"
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

    print(f"✅ Creada configuración: {config_file}")


def update_factory(bank_code):
    """
    Actualiza la fábrica para incluir el nuevo banco.

    Args:
        bank_code (str): Código del banco
    """
    factory_file = "core/bank_processor_factory.py"

    # Leer archivo actual
    with open(factory_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Importar el nuevo procesador
    import_line = f"from banks.{bank_code}_processor import {bank_code.title()}Processor"
    if import_line not in content:
        # Encontrar la línea de import del BOFA processor
        bofa_import_line = "from banks.bofa_processor import BOFAProcessor"
        if bofa_import_line in content:
            content = content.replace(
                bofa_import_line,
                f"{bofa_import_line}\n{import_line}"
            )

    # Agregar al diccionario bank_classes
    bank_class_entry = f"            '{bank_code}': {bank_code.title()}Processor,"
    if bank_class_entry not in content:
        # Encontrar el diccionario bank_classes
        if "'bofa': BOFAProcessor," in content:
            content = content.replace(
                "            'bofa': BOFAProcessor,",
                f"            'bofa': BOFAProcessor,\n            '{bank_code}': {bank_code.title()}Processor,"
            )

    # Escribir archivo actualizado
    with open(factory_file, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"✅ Actualizada fábrica para incluir: {bank_code}")


def create_test_template(bank_code, bank_name):
    """
    Crea una plantilla de pruebas para el nuevo banco.

    Args:
        bank_code (str): Código del banco
        bank_name (str): Nombre completo del banco
    """
    test_template = f'''"""
Pruebas para el procesador de {bank_name}.
"""

import unittest
import os
from core.bank_processor_factory import BankProcessorFactory


class Test{bank_code.title()}Processor(unittest.TestCase):
    """
    Pruebas unitarias para el procesador de {bank_name}.
    """

    def setUp(self):
        """Configuración inicial para las pruebas."""
        self.factory = BankProcessorFactory()
        self.processor = self.factory.create_processor('{bank_code}')

    def test_bank_detection(self):
        """Prueba la detección del banco."""
        # Crear un PDF de prueba o mock
        # self.assertTrue(self.processor.detect_bank_type(test_pdf_path))

    def test_initial_balance_extraction(self):
        """Prueba la extracción del balance inicial."""
        # Usar un PDF de prueba
        # balance = self.processor.extract_initial_balance(test_pdf_path)
        # self.assertIsInstance(balance, float)

    def test_transaction_extraction(self):
        """Prueba la extracción de transacciones."""
        # Usar un PDF de prueba
        # transactions = self.processor.extract_transactions(test_pdf_path, [1])
        # self.assertIsInstance(transactions, list)

    def test_section_markers(self):
        """Prueba los marcadores de sección."""
        markers = self.processor.get_section_markers()
        self.assertIsInstance(markers, dict)
        self.assertIn('deposits', markers)
        self.assertIn('withdrawals', markers)
        self.assertIn('checks', markers)
        self.assertIn('fees', markers)


if __name__ == '__main__':
    unittest.main()
'''

    # Crear archivo de pruebas
    test_file = f"tests/test_{bank_code}_processor.py"
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write(test_template)

    print(f"✅ Creadas pruebas: {test_file}")


def main():
    """Función principal para configurar un nuevo banco."""
    parser = argparse.ArgumentParser(description='Configurar un nuevo banco en el framework')
    parser.add_argument('bank_code', help='Código del banco (ej: chase, wells_fargo)')
    parser.add_argument('bank_name', help='Nombre completo del banco (ej: "Chase Bank")')

    args = parser.parse_args()

    bank_code = args.bank_code.lower()
    bank_name = args.bank_name

    print(f"🚀 Configurando nuevo banco: {bank_name} ({bank_code})")
    print("=" * 50)

    try:
        # Crear procesador
        create_bank_processor_template(bank_code, bank_name)

        # Crear configuración
        create_bank_config(bank_code, bank_name)

        # Actualizar fábrica
        update_factory(bank_code)

        # Crear pruebas
        create_test_template(bank_code, bank_name)

        print("\n" + "=" * 50)
        print("✅ CONFIGURACIÓN COMPLETA")
        print("=" * 50)
        print(f"Para usar el nuevo banco {bank_name}:")
        print(f"1. Edita banks/{bank_code}_processor.py con la lógica específica")
        print(f"2. Ajusta config/banks/{bank_code}.json según el formato real")
        print(f"3. Ejecuta las pruebas: python -m pytest tests/test_{bank_code}_processor.py")
        print(f"4. Prueba con un PDF real: python banking_processor_app.py")

    except Exception as e:
        print(f"❌ Error durante la configuración: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
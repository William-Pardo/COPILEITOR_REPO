#!/usr/bin/env python3
"""
Extracción Histórica - Procesador Modular de PDFs Bancarios

Función completa y modular para procesar statements bancarios PDF.
Excluye secciones problemáticas y extrae transacciones reales.

Autor: William Pardo
Versión: 1.0.0
Fecha: 2025-11-24
"""

import pdfplumber
import pandas as pd
import re
import os
import logging
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass
from pathlib import Path

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class Transaction:
    """Clase para representar una transacción bancaria"""
    date: str
    description: str
    amount: float
    transaction_type: str = "NORMAL"

@dataclass
class ProcessingResult:
    """Resultado del procesamiento de un PDF"""
    filename: str
    transactions: List[Transaction]
    total_transactions: int
    success: bool
    error_message: Optional[str] = None

class HistoricalExtraction:
    """
    Procesador modular para extracción histórica de transacciones bancarias.

    Características:
    - Excluye secciones problemáticas (DAILY ENDING BALANCE, SAVINGS SUMMARY)
    - Soporte multi-banco (Chase, BOFA, Citibank, etc.)
    - Extracción precisa de transacciones con descripciones completas
    - Clasificación automática de débitos y créditos
    """

    def __init__(self):
        """Inicializar el procesador con configuraciones de secciones"""
        # Secciones que NO deben procesarse (corrompen los datos)
        self.excluded_sections = {
            'daily_ending_balance': {
                'start_markers': ['daily ending balance'],
                'end_markers': ['page']
            },
            'savings_summary': {
                'start_markers': ['savings summary'],
                'end_markers': ['page', 'total']
            }
        }

        # Definir todas las secciones específicas con sus marcadores
        self.sections_config = {
            # DEPÓSITOS/CRÉDITOS (+)
            'deposits_and_additions': {
                'start_markers': ['deposits and additions'],
                'end_markers': ['total deposits and additions'],
                'type': 'credit'
            },
            'deposits_and_additions_continued': {
                'start_markers': ['deposits and additions continued'],
                'end_markers': ['total deposits and additions'],
                'type': 'credit'
            },
            'depositos_y_adiciones': {
                'start_markers': ['depósitos y adiciones'],
                'end_markers': ['página'],
                'type': 'credit'
            },
            'depositos_y_adiciones_resumen': {
                'start_markers': ['depósitos y adiciones', 'resumen de tarjeta de cajero automático y débito (continuación)'],
                'end_markers': ['total de depósitos y adiciones'],
                'type': 'credit'
            },

            # DÉBITOS (-)
            'atm_debit_card_withdrawals': {
                'start_markers': ['retiros de cajeros automáticos y compras con tarjeta de débito'],
                'end_markers': ['total de retiros de cajeros automáticos y compras con tarjeta de débito'],
                'type': 'debit'
            },
            'electronic_withdrawals': {
                'start_markers': ['retiros electrónicos'],
                'end_markers': ['página'],
                'type': 'debit'
            },
            'electronic_withdrawals_continued': {
                'start_markers': ['retiros electrónicos (continuación)'],
                'end_markers': ['total de retiros electrónicos', 'página'],
                'type': 'debit'
            },
            'otros_retiros': {
                'start_markers': ['otros retiros'],
                'end_markers': ['total otros retiros'],
                'type': 'debit'
            },
            'cargos': {
                'start_markers': ['cargos'],
                'end_markers': ['total comisiones'],
                'type': 'debit'
            },
            'fees': {
                'start_markers': ['fees'],
                'end_markers': ['total fees'],
                'type': 'debit'
            },
            'electronic_withdrawals_cont': {
                'start_markers': ['electronic withdrawals continued'],
                'end_markers': ['total electronic withdrawals', 'page'],
                'type': 'debit'
            },
            'electronic_withdrawals_page': {
                'start_markers': ['electronic withdrawals'],
                'end_markers': ['page'],
                'type': 'debit'
            },
            'atm_debit_withdrawals': {
                'start_markers': ['atm & debit card withdrawals'],
                'end_markers': ['total atm & debit card withdrawals'],
                'type': 'debit'
            },
            'cheques_pagados': {
                'start_markers': ['cheques pagados'],
                'end_markers': ['total de cheques pagados'],
                'type': 'debit'
            }
        }

    def extract_historical_data(self, pdf_path: str) -> ProcessingResult:
        """
        Función principal para extracción histórica de datos bancarios.

        Args:
            pdf_path: Ruta al archivo PDF bancario

        Returns:
            ProcessingResult con los datos extraídos
        """
        filename = Path(pdf_path).name
        logger.info(f"Iniciando extracción histórica de: {filename}")

        try:
            transactions = self._extract_transactions_from_pdf(pdf_path)
            result = ProcessingResult(
                filename=filename,
                transactions=transactions,
                total_transactions=len(transactions),
                success=True
            )
            logger.info(f"Extracción completada: {len(transactions)} transacciones")
            return result

        except Exception as e:
            error_msg = f"Error procesando {filename}: {str(e)}"
            logger.error(error_msg)
            return ProcessingResult(
                filename=filename,
                transactions=[],
                total_transactions=0,
                success=False,
                error_message=error_msg
            )

    def _extract_transactions_from_pdf(self, pdf_path: str) -> List[Transaction]:
        """Extrae transacciones del PDF usando secciones específicas exactas"""
        transactions = []

        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if not text:
                    continue

                lines = text.split('\n')
                active_sections = set()  # Secciones actualmente activas
                excluded_active_sections = set()  # Secciones excluidas actualmente activas

                for line in lines:
                    line = line.strip()
                    if not line:
                        continue

                    line_lower = line.lower()

                    # Verificar marcadores de inicio de sección EXCLUIDA
                    for excluded_name, excluded_config in self.excluded_sections.items():
                        for start_marker in excluded_config['start_markers']:
                            if start_marker in line_lower:
                                excluded_active_sections.add(excluded_name)
                                break

                    # Verificar marcadores de fin de sección EXCLUIDA
                    excluded_to_remove = set()
                    for excluded_section in excluded_active_sections:
                        excluded_config = self.excluded_sections[excluded_section]
                        for end_marker in excluded_config['end_markers']:
                            if end_marker in line_lower:
                                excluded_to_remove.add(excluded_section)
                                break

                    # Remover secciones excluidas finalizadas
                    excluded_active_sections -= excluded_to_remove

                    # NO PROCESAR si estamos en una sección excluida
                    if excluded_active_sections:
                        continue

                    # Verificar marcadores de inicio de sección
                    for section_name, config in self.sections_config.items():
                        for start_marker in config['start_markers']:
                            if start_marker in line_lower:
                                active_sections.add(section_name)
                                break

                    # Verificar marcadores de fin de sección
                    sections_to_remove = set()
                    for active_section in active_sections:
                        config = self.sections_config[active_section]
                        for end_marker in config['end_markers']:
                            if end_marker in line_lower:
                                sections_to_remove.add(active_section)
                                break

                    # Remover secciones finalizadas
                    active_sections -= sections_to_remove

                    # Procesar transacciones si hay secciones activas
                    if active_sections:
                        # Buscar líneas que empiecen con fecha MM/DD
                        if len(line) >= 5 and line[2] == '/' and line[5] != '/':
                            date = line[:5]  # MM/DD

                            # El resto es descripción + monto
                            remaining = line[5:].strip()

                            # Extraer montos
                            amount_matches = re.findall(r'[\d,]+\.\d{2}', remaining)
                            if amount_matches:
                                amount_str = amount_matches[-1]

                                # Limpiar descripción
                                description = remaining
                                for match in amount_matches:
                                    description = description.replace(match, '').strip()

                                description = re.sub(r'\s+', ' ', description).strip()
                                description = re.sub(r'^-+', '', description).strip()

                                # Determinar el tipo basado en las secciones activas
                                is_credit = any(self.sections_config[section]['type'] == 'credit' for section in active_sections)

                                if is_credit:
                                    amount = float(amount_str.replace(',', ''))
                                else:
                                    amount = -float(amount_str.replace(',', ''))

                                transaction = Transaction(
                                    date=date,
                                    description=description,
                                    amount=amount,
                                    transaction_type="NORMAL"
                                )
                                transactions.append(transaction)

        return transactions

    def process_multiple_pdfs(self, pdf_paths: List[str]) -> List[ProcessingResult]:
        """
        Procesa múltiples PDFs y retorna resultados consolidados.

        Args:
            pdf_paths: Lista de rutas a archivos PDF

        Returns:
            Lista de ProcessingResult para cada PDF
        """
        results = []
        for pdf_path in pdf_paths:
            result = self.extract_historical_data(pdf_path)
            results.append(result)

        return results

    def export_to_dataframe(self, transactions: List[Transaction]) -> pd.DataFrame:
        """
        Convierte lista de transacciones a DataFrame de pandas.

        Args:
            transactions: Lista de objetos Transaction

        Returns:
            DataFrame con columnas: Date, Description, Amount, Type
        """
        data = []
        for transaction in transactions:
            data.append({
                'Date': transaction.date,
                'Description': transaction.description,
                'Amount': transaction.amount,
                'Type': transaction.transaction_type
            })

        return pd.DataFrame(data)

    def export_to_excel(self, transactions: List[Transaction], output_path: str) -> bool:
        """
        Exporta transacciones a archivo Excel.

        Args:
            transactions: Lista de transacciones
            output_path: Ruta donde guardar el archivo Excel

        Returns:
            True si la exportación fue exitosa
        """
        try:
            df = self.export_to_dataframe(transactions)

            # Crear Excel con formato básico
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Transacciones', index=False)

                # Formato básico
                workbook = writer.book
                worksheet = writer.sheets['Transacciones']

                # Ajustar ancho de columnas
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width

            logger.info(f"Archivo Excel exportado: {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error exportando a Excel: {e}")
            return False

# Función principal para uso directo
def extract_historical_transactions(pdf_path: str) -> ProcessingResult:
    """
    Función de conveniencia para extracción histórica de una sola archivo.

    Args:
        pdf_path: Ruta al archivo PDF

    Returns:
        ProcessingResult con las transacciones extraídas
    """
    extractor = HistoricalExtraction()
    return extractor.extract_historical_data(pdf_path)

def batch_extract_historical_transactions(pdf_paths: List[str]) -> List[ProcessingResult]:
    """
    Función de conveniencia para extracción histórica de múltiples archivos.

    Args:
        pdf_paths: Lista de rutas a archivos PDF

    Returns:
        Lista de ProcessingResult para cada archivo
    """
    extractor = HistoricalExtraction()
    return extractor.process_multiple_pdfs(pdf_paths)

# Ejemplo de uso
if __name__ == "__main__":
    print("🚀 EXTRACCIÓN HISTÓRICA - Procesador Modular de PDFs Bancarios")
    print("=" * 60)

    # Buscar PDFs en el directorio actual
    pdf_files = [f for f in os.listdir('.') if f.endswith('.pdf')]

    if not pdf_files:
        print("❌ No se encontraron archivos PDF en el directorio actual")
        exit(1)

    print(f"📁 PDFs encontrados: {len(pdf_files)}")
    for pdf in pdf_files:
        print(f"  • {pdf}")

    print("\n🔍 Iniciando extracción histórica...")

    # Procesar todos los PDFs
    results = batch_extract_historical_transactions(pdf_files)

    print("
📊 RESULTADOS:"    print("-" * 40)

    total_transactions = 0
    successful_files = 0

    for result in results:
        if result.success:
            successful_files += 1
            total_transactions += result.total_transactions
            print(f"✅ {result.filename}: {result.total_transactions} transacciones")

            # Mostrar primeras 3 transacciones
            if result.transactions:
                print("   Primeras transacciones:")
                for i, transaction in enumerate(result.transactions[:3]):
                    print(".2f")
        else:
            print(f"❌ {result.filename}: ERROR - {result.error_message}")

    print("-" * 40)
    print(f"📈 Total: {successful_files}/{len(results)} archivos procesados exitosamente")
    print(f"💰 Total de transacciones extraídas: {total_transactions}")

    # Exportar resultados consolidados
    if successful_files > 0:
        print("\n💾 Exportando resultados...")

        # Consolidar todas las transacciones
        all_transactions = []
        for result in results:
            if result.success:
                all_transactions.extend(result.transactions)

        if all_transactions:
            extractor = HistoricalExtraction()
            excel_file = "extraccion_historica_consolidada.xlsx"
            if extractor.export_to_excel(all_transactions, excel_file):
                print(f"✅ Archivo Excel generado: {excel_file}")
            else:
                print("❌ Error generando archivo Excel")

    print("\n🎯 Extracción histórica completada!")
    print("💡 La función HistoricalExtraction es modular y reutilizable.")
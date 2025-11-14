#!/usr/bin/env python3
"""
Procesador de estados de cuenta de cuentas corrientes comerciales de Chase Bank.
Extrae transacciones de PDFs y las exporta a Excel.
"""

import sys
import os
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd

# Agregar el directorio del framework al path
sys.path.append('banking-framework')

from banks.chase_business_checking_processor import ChaseBusinessCheckingProcessor
from data_processor import process_extracted_data, consolidate_data
from excel_exporter import export_to_excel

def process_business_checking_pdf(pdf_path, excel_path=None):
    """
    Procesa un PDF de cuenta comercial de Chase y genera archivo Excel.

    Args:
        pdf_path (str): Ruta al archivo PDF
        excel_path (str, optional): Ruta para guardar el Excel. Si no se especifica, usa el nombre del PDF.

    Returns:
        tuple: (success, message, mismatched_details)
    """
    try:
        # Verificar que el archivo existe
        if not os.path.exists(pdf_path):
            return False, f"Archivo no encontrado: {pdf_path}", []

        # Generar nombre de archivo Excel si no se especificó
        if not excel_path:
            base_name = os.path.splitext(os.path.basename(pdf_path))[0]
            excel_path = f"{base_name}_procesado.xlsx"

        print(f"Procesando: {pdf_path}")
        print(f"Guardando en: {excel_path}")

        # Crear procesador
        processor = ChaseBusinessCheckingProcessor()

        # Extraer balance inicial
        initial_balance = processor.extract_initial_balance(pdf_path)
        print(f"Balance inicial: ${initial_balance:,.2f}")

        # Extraer todas las transacciones
        transactions = processor.extract_transactions(pdf_path)
        print(f"Transacciones extraídas: {len(transactions)}")

        if not transactions:
            return False, "No se encontraron transacciones en el PDF", []

        # Procesar datos extraídos
        df = process_extracted_data(transactions)

        # Consolidar datos
        consolidated_df, balance = consolidate_data([df])

        # Exportar a Excel
        success, message, details = export_to_excel(consolidated_df, excel_path, initial_balance)

        if success:
            print(f"✅ Archivo Excel generado exitosamente: {excel_path}")
            print(f"📊 Total de transacciones procesadas: {len(consolidated_df)}")
        else:
            print(f"❌ Error al generar Excel: {message}")

        return success, message, details

    except Exception as e:
        error_msg = f"Error procesando PDF: {str(e)}"
        print(f"❌ {error_msg}")
        return False, error_msg, []

def select_pdf_file():
    """Abre diálogo para seleccionar archivo PDF."""
    root = tk.Tk()
    root.withdraw()  # Ocultar ventana principal

    file_path = filedialog.askopenfilename(
        title="Seleccionar archivo PDF de cuenta comercial Chase",
        filetypes=[("Archivos PDF", "*.pdf"), ("Todos los archivos", "*.*")]
    )

    return file_path

def select_excel_location(pdf_path):
    """Abre diálogo para seleccionar ubicación del archivo Excel."""
    root = tk.Tk()
    root.withdraw()

    # Sugerir nombre basado en el PDF
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    suggested_name = f"{base_name}_procesado.xlsx"

    file_path = filedialog.asksaveasfilename(
        title="Guardar archivo Excel procesado",
        defaultextension=".xlsx",
        initialfile=suggested_name,
        filetypes=[("Archivos Excel", "*.xlsx"), ("Todos los archivos", "*.*")]
    )

    return file_path

def main():
    """Función principal."""
    print("🏦 Procesador de Cuentas Corrientes Comerciales de Chase Bank")
    print("=" * 60)

    # Verificar si se pasaron argumentos de línea de comandos
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
        excel_path = sys.argv[2] if len(sys.argv) > 2 else None
    else:
        # Usar interfaz gráfica
        try:
            pdf_path = select_pdf_file()
            if not pdf_path:
                print("No se seleccionó ningún archivo.")
                return

            excel_path = select_excel_location(pdf_path)
            if not excel_path:
                print("No se especificó ubicación para guardar el Excel.")
                return

        except ImportError:
            # Si tkinter no está disponible, pedir rutas manualmente
            pdf_path = input("Ruta al archivo PDF: ").strip()
            excel_path = input("Ruta para guardar Excel (opcional): ").strip() or None

    # Procesar el PDF
    success, message, details = process_business_checking_pdf(pdf_path, excel_path)

    # Mostrar resultado
    if success:
        print("\n✅ Proceso completado exitosamente!")
        print(f"📁 Archivo guardado: {excel_path}")
    else:
        print(f"\n❌ Error: {message}")
        if details:
            print("Detalles:")
            for detail in details:
                print(f"  - {detail}")

    # Pausa para que el usuario vea el resultado
    input("\nPresione Enter para salir...")

if __name__ == "__main__":
    main()
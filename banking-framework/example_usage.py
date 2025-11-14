#!/usr/bin/env python3
"""
Ejemplo de uso del Framework de Procesamiento Bancario.
Muestra cómo usar el framework de forma programática.
"""

import os
import sys

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.bank_processor_factory import BankProcessorFactory
from data_processor import process_extracted_data, consolidate_data
from excel_exporter import export_to_excel


def example_basic_usage():
    """
    Ejemplo básico: Procesar un PDF y exportar a Excel.
    """
    print("🚀 Ejemplo Básico de Uso del Framework")
    print("=" * 50)

    # 1. Crear fábrica de procesadores
    factory = BankProcessorFactory()

    # 2. Detectar banco automáticamente (o especificar manualmente)
    pdf_path = "ruta/a/tu/archivo.pdf"  # Cambia esta ruta

    if os.path.exists(pdf_path):
        detected_bank = factory.detect_bank(pdf_path)
        print(f"📊 Banco detectado: {detected_bank}")

        # 3. Crear procesador para el banco detectado
        processor = factory.create_processor(detected_bank)

        # 4. Procesar PDF
        print("⚙️ Procesando PDF...")
        transactions, initial_balance = processor.process_pdf(pdf_path)

        print(f"📄 Transacciones encontradas: {len(transactions)}")
        print(f"💰 Balance inicial: ${initial_balance:.2f}")

        # 5. Procesar datos
        print("🔄 Procesando datos...")
        df = process_extracted_data(transactions)
        consolidated = consolidate_data([df])

        # 6. Exportar a Excel
        output_path = "resultado.xlsx"
        print(f"📊 Exportando a Excel: {output_path}")
        success, message, _ = export_to_excel(consolidated, output_path, initial_balance)

        if success:
            print("✅ ¡Exportación exitosa!")
            print(f"📁 Archivo guardado en: {output_path}")
        else:
            print(f"❌ Error en exportación: {message}")

    else:
        print(f"❌ Archivo no encontrado: {pdf_path}")
        print("💡 Cambia la variable pdf_path con la ruta a tu archivo PDF")


def example_manual_bank_selection():
    """
    Ejemplo: Especificar banco manualmente.
    """
    print("\n🔧 Ejemplo: Selección Manual de Banco")
    print("=" * 40)

    factory = BankProcessorFactory()

    # Lista de bancos disponibles
    available_banks = factory.get_available_banks()
    print(f"🏦 Bancos disponibles: {', '.join(available_banks)}")

    # Crear procesador específico
    bank_code = "bofa"  # Cambia según necesites
    processor = factory.create_processor(bank_code)

    if processor:
        print(f"✅ Procesador creado para: {processor.bank_name}")

        # Aquí iría el procesamiento del PDF
        # processor.process_pdf(pdf_path)
    else:
        print(f"❌ No se pudo crear procesador para: {bank_code}")


def example_bank_info():
    """
    Ejemplo: Obtener información de bancos disponibles.
    """
    print("\n📋 Información de Bancos Disponibles")
    print("=" * 40)

    factory = BankProcessorFactory()

    for bank_code in factory.get_available_banks():
        bank_info = factory.get_bank_info(bank_code)
        print(f"🏦 {bank_code.upper()}: {bank_info.get('bank_name', 'N/A')}")
        print(f"   📍 Detectores: {bank_info.get('detection_indicators', [])}")
        print()


def main():
    """
    Función principal con menú de ejemplos.
    """
    print("🎯 Framework de Procesamiento Bancario - Ejemplos")
    print("=" * 55)

    examples = {
        "1": ("Uso Básico", example_basic_usage),
        "2": ("Selección Manual de Banco", example_manual_bank_selection),
        "3": ("Información de Bancos", example_bank_info),
    }

    while True:
        print("\nElige un ejemplo:")
        for key, (name, _) in examples.items():
            print(f"{key}. {name}")

        print("0. Salir")

        choice = input("\nTu elección: ").strip()

        if choice == "0":
            print("👋 ¡Hasta luego!")
            break
        elif choice in examples:
            try:
                examples[choice][1]()
            except Exception as e:
                print(f"❌ Error ejecutando ejemplo: {e}")
        else:
            print("❌ Opción no válida")

        input("\nPresiona Enter para continuar...")


if __name__ == "__main__":
    main()
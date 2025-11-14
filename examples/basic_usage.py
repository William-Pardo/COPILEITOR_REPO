#!/usr/bin/env python3
"""
Ejemplo básico de uso de banking-pdf-processor
"""

from banking_processor.core.pdf_reader import read_pdf_text
from banking_processor.processors.chase import process_chase_statement
from banking_processor.output.excel_writer import export_to_excel

def main():
    print("🏦 Banking PDF Processor - Ejemplo Básico")
    print("=" * 50)

    # 1. Extraer texto de PDF
    print("\n1. Extrayendo texto de PDF...")
    pdf_path = "chase_statement.pdf"

    try:
        texto = read_pdf_text(pdf_path)
        print(f"✅ Extraído: {len(texto)} caracteres")
        print(f"📄 Líneas: {len(texto.split(chr(10)))}")

        # Mostrar primeras líneas
        lineas = texto.split('\n')[:5]
        print("\n📋 Primeras 5 líneas:")
        for i, linea in enumerate(lineas, 1):
            print(f"  {i}: {linea[:80]}...")

    except FileNotFoundError:
        print(f"❌ Archivo no encontrado: {pdf_path}")
        print("💡 Asegúrate de tener un PDF de Chase en el directorio")
        return
    except Exception as e:
        print(f"❌ Error extrayendo texto: {e}")
        return

    # 2. Procesar datos bancarios
    print("\n2. Procesando datos bancarios...")
    try:
        datos = process_chase_statement(pdf_path)
        print("✅ Datos procesados exitosamente"        print(f"💰 Transacciones: {len(datos.get('transactions', []))}")
        print(f"📊 Balance inicial: ${datos.get('initial_balance', 0):.2f}")
        print(f"🎯 Balance final: ${datos.get('final_balance', 0):.2f}")

    except Exception as e:
        print(f"❌ Error procesando datos: {e}")
        return

    # 3. Exportar resultados
    print("\n3. Exportando a Excel...")
    excel_path = "resultado_chase.xlsx"

    try:
        export_to_excel(datos, excel_path)
        print(f"✅ Exportado a: {excel_path}")
        print("📊 El archivo Excel incluye fórmulas automáticas de balance")

    except Exception as e:
        print(f"❌ Error exportando: {e}")
        return

    print("\n" + "=" * 50)
    print("🎉 ¡Proceso completado exitosamente!")
    print("📁 Revisa los archivos generados:")
    print(f"   • {excel_path} - Resultados en Excel")
    print("=" * 50)

if __name__ == "__main__":
    main()
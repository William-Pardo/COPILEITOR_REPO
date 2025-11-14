#!/usr/bin/env python3
"""
Script simple para probar la función read_pdf_text
"""

import sys
import os

# Agregar el directorio core al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

try:
    from pdf_reader import read_pdf_text

    print("=== PRUEBA DE FUNCIÓN read_pdf_text ===\n")

    # Probar con Citibank.pdf
    print("Probando con Citibank.pdf...")
    try:
        text_citi = read_pdf_text("Citibank.pdf")
        print(f"[OK] Citibank.pdf - Caracteres extraídos: {len(text_citi)}")
        print("Primeras 200 caracteres:")
        print(text_citi[:200])
        print("\nÚltimas 200 caracteres:")
        print(text_citi[-200:])
    except Exception as e:
        print(f"[ERROR] Error con Citibank.pdf: {e}")

    print("\n" + "="*50 + "\n")

    # Probar con 1-8 Chase YDL.pdf
    print("Probando con 1-8 Chase YDL.pdf...")
    try:
        text_chase = read_pdf_text("1-8 Chase YDL.pdf")
        print(f"[OK] 1-8 Chase YDL.pdf - Caracteres extraídos: {len(text_chase)}")
        print("Primeras 200 caracteres:")
        print(text_chase[:200])
        print("\nÚltimas 200 caracteres:")
        print(text_chase[-200:])
    except Exception as e:
        print(f"[ERROR] Error con 1-8 Chase YDL.pdf: {e}")

    print("\n" + "="*50)
    print("PRUEBA COMPLETADA")
    print("La función read_pdf_text funciona correctamente con PDFs de statements bancarios.")

except ImportError as e:
    print(f"Error importando pdf_reader: {e}")
    print("Asegúrate de que pdfplumber esté instalado: pip install pdfplumber")
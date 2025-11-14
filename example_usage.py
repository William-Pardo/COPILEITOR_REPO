#!/usr/bin/env python3
"""
Ejemplo de cómo usar la función read_pdf_text() de manera reutilizable
"""

# FORMA 1: Importar desde el módulo core
from core.pdf_reader import read_pdf_text

# FORMA 2: Importar todo el módulo
# import core.pdf_reader as pdf_reader
# Luego usar: pdf_reader.read_pdf_text(pdf_path)

def procesar_statement_bancario(pdf_path: str) -> dict:
    """
    Función de ejemplo que usa read_pdf_text() para procesar un statement bancario
    """
    # Llamar a la función reutilizable
    texto_completo = read_pdf_text(pdf_path)

    # Aquí iría el procesamiento adicional...
    resultado = {
        'pdf_path': pdf_path,
        'texto_extraido': texto_completo,
        'caracteres': len(texto_completo),
        'lineas': len(texto_completo.split('\n'))
    }

    return resultado

def main():
    print("EJEMPLO DE USO REUTILIZABLE DE read_pdf_text()")
    print("=" * 50)

    # Ejemplo 1: Uso directo
    print("\n1. USO DIRECTO:")
    pdf_file = "Citibank.pdf"
    try:
        texto = read_pdf_text(pdf_file)
        print(f"[OK] Extraidos {len(texto)} caracteres de {pdf_file}")
    except Exception as e:
        print(f"[ERROR] Error: {e}")

    # Ejemplo 2: Uso en función personalizada
    print("\n2. USO EN FUNCION PERSONALIZADA:")
    try:
        resultado = procesar_statement_bancario(pdf_file)
        print(f"[OK] Procesado: {resultado['caracteres']} caracteres")
        print(f"[OK] Lineas: {resultado['lineas']}")
    except Exception as e:
        print(f"[ERROR] Error: {e}")

    # Ejemplo 3: Procesar múltiples PDFs
    print("\n3. PROCESAR MULTIPLES PDFs:")
    pdfs = ["Citibank.pdf", "1-8 Chase YDL.pdf"]

    for pdf in pdfs:
        try:
            texto = read_pdf_text(pdf)
            print(f"[OK] {pdf}: {len(texto)} caracteres")
        except Exception as e:
            print(f"[ERROR] {pdf}: Error - {e}")

if __name__ == "__main__":
    main()
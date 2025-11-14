#!/usr/bin/env python3
"""
Demostración clara de cómo funciona la función read_pdf_text()
Esta función es muy simple y estándar - solo usa pdfplumber para extraer texto de PDFs.
"""

import pdfplumber
import os

def read_pdf_text(pdf_path: str) -> str:
    """
    Lee el texto completo de un archivo PDF.

    Args:
        pdf_path (str): Ruta al archivo PDF

    Returns:
        str: Texto extraído del PDF

    Raises:
        ValueError: Si hay error al leer el PDF
    """
    try:
        with pdfplumber.open(pdf_path) as pdf:
            full_text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"
            return full_text.strip()
    except Exception as e:
        raise ValueError(f"Error leyendo PDF {pdf_path}: {e}")

def main():
    print("=" * 60)
    print("DEMOSTRACIÓN DE LA FUNCIÓN read_pdf_text()")
    print("=" * 60)

    print("\n1. CÓDIGO DE LA FUNCIÓN:")
    print("-" * 30)
    print("""
def read_pdf_text(pdf_path: str) -> str:
    try:
        with pdfplumber.open(pdf_path) as pdf:  # Abre el PDF
            full_text = ""
            for page in pdf.pages:  # Para cada página
                page_text = page.extract_text()  # Extrae texto de la página
                if page_text:
                    full_text += page_text + "\n"  # Agrega a resultado
            return full_text.strip()  # Retorna texto limpio
    except Exception as e:
        raise ValueError(f"Error leyendo PDF {pdf_path}: {e}")
    """)

    print("\n2. EXPLICACIÓN PASO A PASO:")
    print("-" * 30)
    print("• pdfplumber.open(pdf_path): Abre el archivo PDF")
    print("• pdf.pages: Itera por cada página del PDF")
    print("• page.extract_text(): Extrae todo el texto de esa página")
    print("• Concatena todo el texto de todas las páginas")
    print("• Retorna el texto completo como string")

    print("\n3. PRUEBA CON PDF REAL:")
    print("-" * 30)

    # Probar con Citibank.pdf
    pdf_file = "Citibank.pdf"
    if os.path.exists(pdf_file):
        print(f"Procesando {pdf_file}...")

        # Mostrar que la función existe y es ejecutable
        print("[OK] Funcion read_pdf_text definida y lista para ejecutar")

        # Ejecutar la función
        try:
            extracted_text = read_pdf_text(pdf_file)
            char_count = len(extracted_text)

            print(f"[OK] PDF procesado exitosamente")
            print(f"[OK] Caracteres extraidos: {char_count}")

            # Guardar resultado en archivo para verificación
            output_file = "resultado_extraccion_citibank.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(extracted_text)

            print(f"[OK] Resultado guardado en: {output_file}")

            # Mostrar primeras líneas como preview
            print("\n[OK] PRIMERAS 10 LINEAS DEL RESULTADO:")
            lines = extracted_text.split('\n')[:10]
            for i, line in enumerate(lines, 1):
                print(f"{i:2d}: {line}")

            print(f"\n[OK] El archivo {output_file} contiene TODO el texto extraido")
            print("     Puedes abrirlo para verificar que la funcion funciona correctamente")

        except Exception as e:
            print(f"✗ Error: {e}")
    else:
        print(f"✗ Archivo {pdf_file} no encontrado")

    print("\n" + "=" * 60)
    print("CONCLUSIÓN:")
    print("La función read_pdf_text() es extremadamente simple:")
    print("1. Abre el PDF con pdfplumber")
    print("2. Extrae texto de cada página")
    print("3. Concatena todo el texto")
    print("4. Retorna el resultado")
    print("")
    print("NO hay 'magia' ni 'IA compleja' - es código Python estándar")
    print("que cualquier programador podría escribir en 5 minutos.")
    print("=" * 60)

if __name__ == "__main__":
    main()
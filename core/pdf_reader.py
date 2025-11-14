import pdfplumber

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

# TEST MANUAL
if __name__ == "__main__":
    # Prueba con el PDF de ejemplo
    pdf_file = "Chase Hand on Tec 2025.pdf"
    try:
        text = read_pdf_text(pdf_file)
        print(f"Caracteres extraídos: {len(text)}")
        print("Primeras 500 caracteres:")
        print(text[:500])
        print("\nÚltimas 500 caracteres:")
        print(text[-500:])
    except Exception as e:
        print(f"Error en prueba: {e}")
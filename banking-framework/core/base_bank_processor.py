"""
Clase base para procesadores de estados de cuenta bancarios.
Esta clase define la interfaz común que deben implementar todos los bancos.
"""

import pdfplumber
import re
from abc import ABC, abstractmethod


class BaseBankProcessor(ABC):
    """
    Clase base abstracta para procesar estados de cuenta de diferentes bancos.
    """

    def __init__(self, bank_config):
        """
        Inicializa el procesador con la configuración del banco.

        Args:
            bank_config (dict): Configuración específica del banco
        """
        self.config = bank_config
        self.bank_name = bank_config.get('bank_name', 'Unknown Bank')

    @abstractmethod
    def extract_initial_balance(self, pdf_path):
        """
        Extrae el balance inicial del PDF.

        Args:
            pdf_path (str): Ruta al archivo PDF

        Returns:
            float: Balance inicial
        """
        pass

    @abstractmethod
    def extract_transactions(self, pdf_path, pages):
        """
        Extrae las transacciones del PDF.

        Args:
            pdf_path (str): Ruta al archivo PDF
            pages (list): Lista de números de página (1-based)

        Returns:
            list: Lista de diccionarios con transacciones
        """
        pass

    @abstractmethod
    def get_section_markers(self):
        """
        Retorna los marcadores de sección específicos del banco.

        Returns:
            dict: Diccionario con marcadores de sección
        """
        pass

    def detect_bank_type(self, pdf_path):
        """
        Detecta si el PDF pertenece a este banco.

        Args:
            pdf_path (str): Ruta al archivo PDF

        Returns:
            bool: True si es este banco, False en caso contrario
        """
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for i in range(min(3, len(pdf.pages))):
                    page = pdf.pages[i]
                    text = page.extract_text()
                    if text:
                        text_upper = text.upper()
                        # Verificar indicadores específicos del banco
                        indicators = self.config.get('detection_indicators', [])
                        for indicator in indicators:
                            if indicator.upper() in text_upper:
                                return True
        except Exception as e:
            print(f"Error detectando tipo de banco: {e}")

        return False

    def process_pdf(self, pdf_path, pages=None):
        """
        Procesa un PDF completo y retorna transacciones y balance inicial.

        Args:
            pdf_path (str): Ruta al archivo PDF
            pages (list, optional): Páginas específicas a procesar

        Returns:
            tuple: (transactions, initial_balance)
        """
        # Si no se especifican páginas, procesar todas
        if pages is None:
            with pdfplumber.open(pdf_path) as pdf:
                pages = list(range(1, len(pdf.pages) + 1))

        # Extraer datos
        transactions = self.extract_transactions(pdf_path, pages)
        initial_balance = self.extract_initial_balance(pdf_path)

        return transactions, initial_balance
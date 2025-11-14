import unittest
import os
from src.pdf_processor import CitibankPDFProcessor

class TestPDFProcessing(unittest.TestCase):
    def setUp(self):
        self.processor = CitibankPDFProcessor()
        self.test_pdf_path = os.path.join(os.path.dirname(__file__), 'sample_pdfs', '1-8 Chase YDL.pdf')

    def test_extract_statement_year(self):
        """Prueba la extracción del año del statement"""
        if os.path.exists(self.test_pdf_path):
            year = self.processor.extract_statement_year(self.test_pdf_path)
            self.assertIsInstance(year, int)
            self.assertGreater(year, 2000)
            self.assertLess(year, 2030)
        else:
            self.skipTest("Archivo de prueba no encontrado")

    def test_extract_initial_balance(self):
        """Prueba la extracción del balance inicial"""
        if os.path.exists(self.test_pdf_path):
            balance = self.processor.extract_initial_balance(self.test_pdf_path)
            self.assertIsInstance(balance, float)
            self.assertGreaterEqual(balance, 0)
        else:
            self.skipTest("Archivo de prueba no encontrado")

    def test_extract_transactions(self):
        """Prueba la extracción de transacciones"""
        if os.path.exists(self.test_pdf_path):
            transactions = self.processor.extract_transactions(self.test_pdf_path, [1, 2, 3])
            self.assertIsInstance(transactions, list)
            if transactions:  # Si hay transacciones
                transaction = transactions[0]
                self.assertIn('Date', transaction)
                self.assertIn('Description', transaction)
                self.assertIn('Amount', transaction)
                self.assertIn('Type', transaction)
        else:
            self.skipTest("Archivo de prueba no encontrado")

if __name__ == '__main__':
    unittest.main()
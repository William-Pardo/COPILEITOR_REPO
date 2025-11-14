import unittest
import pandas as pd
from src.data_processor import DataProcessor

class TestDataProcessing(unittest.TestCase):
    def setUp(self):
        self.processor = DataProcessor()

    def test_clean_amount(self):
        """Prueba la limpieza de montos"""
        self.assertEqual(self.processor.clean_amount("$1,234.56"), 1234.56)
        self.assertEqual(self.processor.clean_amount("-123.45"), -123.45)
        self.assertEqual(self.processor.clean_amount(""), 0.0)
        self.assertEqual(self.processor.clean_amount(None), 0.0)

    def test_validate_and_parse_date(self):
        """Prueba la validación y parsing de fechas"""
        # Fecha MM/DD
        result = self.processor.validate_and_parse_date("12/25", 2025)
        self.assertEqual(result, "12/25/25")

        # Fecha completa
        result = self.processor.validate_and_parse_date("12/25/2024")
        self.assertEqual(result, "12/25/24")

        # Fecha inválida
        result = self.processor.validate_and_parse_date("")
        self.assertEqual(result, "01/01/00")

    def test_process_extracted_data(self):
        """Prueba el procesamiento de datos extraídos"""
        sample_data = [
            {
                'Type': 'NORMAL',
                'Date': '12/25',
                'Description': 'Test transaction',
                'Amount': '100.00',
                'Check': ''
            },
            {
                'Type': 'CHECK',
                'Date': '12/26',
                'Description': 'Check payment',
                'Amount': '-50.00',
                'Check': '1234'
            }
        ]

        df = self.processor.process_extracted_data(sample_data, 2025)

        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 2)
        self.assertIn('Date', df.columns)
        self.assertIn('Deposits', df.columns)
        self.assertIn('Debits', df.columns)

        # Verificar procesamiento correcto
        self.assertEqual(df.iloc[0]['Deposits'], 100.00)
        self.assertEqual(df.iloc[0]['Debits'], 0.00)
        self.assertEqual(df.iloc[1]['Deposits'], 0.00)
        self.assertEqual(df.iloc[1]['Debits'], 50.00)
        self.assertEqual(df.iloc[1]['Check'], '1234')

if __name__ == '__main__':
    unittest.main()
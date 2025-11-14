from gui import CitibankProcessorGUI
from pdf_processor import CitibankPDFProcessor
from data_processor import DataProcessor
from excel_exporter import ExcelExporter

def main():
    """Función principal para ejecutar la aplicación Citibank Processor."""
    root = tk.Tk()
    processor = CitibankPDFProcessor()
    data_processor = DataProcessor()
    excel_exporter = ExcelExporter()

    app = CitibankProcessorGUI(root, processor, data_processor, excel_exporter)
    root.mainloop()

if __name__ == "__main__":
    import tkinter as tk
    main()
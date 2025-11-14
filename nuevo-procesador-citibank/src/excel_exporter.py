import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font
from openpyxl.utils import get_column_letter
import logging
from config import LOGGING_CONFIG

class ExcelExporter:
    def export_to_excel(self, consolidated_df, filename, initial_balance=0.0):
        """Exporta DataFrame a Excel con formato específico"""
        try:
            # Crear libro
            wb = Workbook()
            ws = wb.active
            ws.title = "Sheet1"

            # Escribir encabezados
            headers = ['Date', 'Check', 'Description', 'Account', 'Deposits', 'Debits', 'Balance']
            for col_num, header in enumerate(headers, 1):
                ws.cell(row=1, column=col_num, value=header)
                ws.cell(row=1, column=col_num).font = Font(bold=True)

            # Set initial balance in G2
            ws.cell(row=2, column=7, value=initial_balance)

            # Add comment to G2
            from openpyxl.comments import Comment
            comment = Comment("Verifica el balance real con el statement", "Sistema")
            ws.cell(row=2, column=7).comment = comment

            # Add data validation to G2
            from openpyxl.worksheet.datavalidation import DataValidation
            dv = DataValidation(type="decimal", operator="greaterThan", formula1="0")
            dv.promptTitle = "Verificar el balance"
            dv.prompt = "Por favor verifica el balance real con el statement"
            dv.showInputMessage = True
            ws.add_data_validation(dv)
            dv.add(ws.cell(row=2, column=7))

            # Escribir datos empezando desde fila 3
            current_row = 3
            monthly_ranges = {}  # Track ranges for each month

            for idx, row in consolidated_df.iterrows():
                is_monthly_total = row.get('Is_Monthly_Total', False)
                highlight_yellow = row.get('Highlight_Yellow', False)

                # Write data
                ws.cell(row=current_row, column=1, value=row.get('Date', ''))
                ws.cell(row=current_row, column=2, value=row.get('Check', ''))
                ws.cell(row=current_row, column=3, value=row.get('Description', ''))

                if is_monthly_total:
                    # Monthly total row - add SUM formulas
                    month_name = str(row.get('Description', '')).replace('Total ', '')
                    if month_name in monthly_ranges:
                        start_row, end_row = monthly_ranges[month_name]
                        # SUM formulas for Deposits (E) and Debits (F)
                        ws.cell(row=current_row, column=5, value=f"=SUM(E{start_row}:E{end_row})")
                        ws.cell(row=current_row, column=6, value=f"=SUM(F{start_row}:F{end_row})")
                        # Balance formula (same as previous row)
                        ws.cell(row=current_row, column=7, value=f"=G{current_row-1}")

                        # Apply gray fill (18%)
                        gray_fill = PatternFill(start_color="FFD3D3D3", end_color="FFD3D3D3", fill_type="solid")
                        ws.cell(row=current_row, column=5).fill = gray_fill
                        ws.cell(row=current_row, column=6).fill = gray_fill
                else:
                    # Regular transaction row
                    ws.cell(row=current_row, column=4, value=row.get('Account', ''))
                    deposits = row.get('Deposits', 0)
                    debits = row.get('Debits', 0)

                    if deposits != 0:
                        ws.cell(row=current_row, column=5, value=deposits)
                    if debits != 0:
                        ws.cell(row=current_row, column=6, value=debits)

                    # Balance verification formula: =G{current_row-1} + E{current_row} - F{current_row}
                    ws.cell(row=current_row, column=7, value=f"=G{current_row-1}+E{current_row}-F{current_row}")

                    # Track monthly ranges for totals
                    if pd.notna(row.get('Date')) and row.get('Date'):
                        try:
                            date_obj = pd.to_datetime(row.get('Date'), errors='coerce')
                            if pd.notna(date_obj):
                                month_key = date_obj.strftime('%B %Y')
                                if month_key not in monthly_ranges:
                                    monthly_ranges[month_key] = [current_row, current_row]
                                else:
                                    monthly_ranges[month_key][1] = current_row
                        except:
                            pass

                # Apply yellow highlighting if needed (RGB 255,255,50)
                if highlight_yellow:
                    yellow_fill = PatternFill(start_color="FFFFFF32", end_color="FFFFFF32", fill_type="solid")
                    for col_num in range(1, 8):
                        ws.cell(row=current_row, column=col_num).fill = yellow_fill

                current_row += 1

            # Formatear columnas
            from openpyxl.styles import NamedStyle

            # Formato de fecha para columna A (mm/dd/yyyy)
            date_style = NamedStyle(name='date_style', number_format='mm/dd/yyyy')
            for row_num in range(3, current_row):  # Desde fila 3 (datos) hasta el final
                if ws.cell(row=row_num, column=1).value:
                    ws.cell(row=row_num, column=1).style = date_style

            # Formato numérico para columna G (0.00)
            number_style = NamedStyle(name='number_style', number_format='0.00')
            for row_num in range(2, current_row):  # Desde fila 2 (balance inicial) hasta el final
                if ws.cell(row=row_num, column=7).value is not None:
                    ws.cell(row=row_num, column=7).style = number_style

            # Ajustar ancho de columnas automáticamente
            for col_num in range(1, 8):
                column_letter = get_column_letter(col_num)
                max_length = 0
                for row_num in range(1, current_row):
                    cell_value = str(ws.cell(row=row_num, column=col_num).value or "")
                    max_length = max(max_length, len(cell_value))
                ws.column_dimensions[column_letter].width = min(max_length + 2, 50)

            # Congelar fila de encabezado
            ws.freeze_panes = 'A2'

            # Agregar filtros a todas las columnas
            ws.auto_filter.ref = f"A1:G{current_row-1}"

            # Guardar el libro
            wb.save(filename)
            logging.info(f"Archivo Excel generado exitosamente: {filename}")
            return True, "Archivo Excel generado exitosamente con totales mensuales y fórmulas dinámicas", []

        except Exception as e:
            error_msg = f"Error exportando a Excel: {str(e)}"
            logging.error(error_msg)
            return False, error_msg, []
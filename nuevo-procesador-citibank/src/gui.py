import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import os
import logging
from config import LOGGING_CONFIG

class CitibankProcessorGUI:
    def __init__(self, root, processor, data_processor, excel_exporter):
        self.root = root
        self.processor = processor
        self.data_processor = data_processor
        self.excel_exporter = excel_exporter

        # Configurar logging
        logging.basicConfig(
            level=getattr(logging, LOGGING_CONFIG['level']),
            format=LOGGING_CONFIG['format'],
            filename=LOGGING_CONFIG['file']
        )

        self.root.title("Chase Bank - Procesador de Estados de Cuenta")
        self.root.geometry("600x400")

        # Variables
        self.pdf_files = []
        self.selected_pages = {}
        self.detected_bank = "Citibank"

        # UI Elements
        self.select_files_btn = tk.Button(
            root, text="Seleccionar Archivos PDF", command=self.select_files, height=2, width=30
        )
        self.select_files_btn.pack(pady=10)

        self.bank_label = tk.Label(root, text="Banco detectado: Citibank")
        self.bank_label.pack(pady=5)

        # Vista previa de archivos seleccionados
        self.files_frame = tk.Frame(root)
        self.files_frame.pack(pady=10, fill=tk.X, padx=20)

        self.files_label = tk.Label(self.files_frame, text="Archivos seleccionados:")
        self.files_label.pack(anchor=tk.W)

        self.files_listbox = tk.Listbox(self.files_frame, height=4)
        self.files_listbox.pack(fill=tk.X)

        self.process_btn = tk.Button(
            root, text="Procesar y Exportar a Excel", command=self.process, state=tk.DISABLED, height=2, width=30
        )
        self.process_btn.pack(pady=10)

        # Botón para ver logs
        self.view_logs_btn = tk.Button(
            root, text="Ver Logs y Errores", command=self.view_logs, height=1, width=20
        )
        self.view_logs_btn.pack(pady=5)

        self.status_label = tk.Label(root, text="")
        self.status_label.pack(pady=10)

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(root, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, padx=20, pady=10)

        # Área de texto para mostrar logs
        self.log_text = tk.Text(root, height=8, wrap=tk.WORD)
        self.log_text.pack(fill=tk.X, padx=20, pady=5)

        # Scrollbar para logs
        scrollbar = tk.Scrollbar(root, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)

    def select_files(self):
        """Selecciona archivos PDF y detecta automáticamente."""
        files = filedialog.askopenfilenames(
            title="Seleccionar Archivos PDF de Citibank",
            filetypes=[("Archivos PDF", "*.pdf")]
        )

        if files:
            self.pdf_files = list(files)
            self.selected_pages = {}

            # Limpiar lista anterior
            self.files_listbox.delete(0, tk.END)

            # Procesar automáticamente todas las páginas para cada archivo
            for pdf_file in self.pdf_files:
                try:
                    import pdfplumber
                    with pdfplumber.open(pdf_file) as pdf:
                        num_pages = len(pdf.pages)
                        self.selected_pages[pdf_file] = list(range(1, num_pages + 1))  # Páginas 1-based

                        # Agregar a la lista visual
                        filename = os.path.basename(pdf_file)
                        self.files_listbox.insert(tk.END, f"{filename} ({num_pages} páginas)")

                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo abrir {os.path.basename(pdf_file)}: {e}")
                    continue

            if self.selected_pages:
                self.process_btn.config(state=tk.NORMAL)
                total_pages = sum(len(pages) for pages in self.selected_pages.values())
                self.status_label.config(text=f"Seleccionados {len(self.selected_pages)} archivos ({total_pages} páginas total)")
                self.log_message(f"Archivos seleccionados: {len(self.selected_pages)} PDFs con {total_pages} páginas totales")
            else:
                messagebox.showwarning("Advertencia", "No se seleccionaron archivos PDF válidos")

    def process(self):
        """Procesa los archivos seleccionados y exporta a Excel."""
        if not self.selected_pages:
            messagebox.showwarning("Advertencia", "No hay archivos seleccionados")
            return

        # Deshabilitar botones durante el procesamiento
        self.process_btn.config(state=tk.DISABLED)
        self.select_files_btn.config(state=tk.DISABLED)

        # Ejecutar procesamiento en un hilo separado
        threading.Thread(target=self._process_thread, daemon=True).start()

    def _process_thread(self):
        """Hilo de procesamiento en segundo plano."""
        try:
            self.progress_var.set(10)
            self.status_label.config(text="Extrayendo datos...")
            self.log_message("Iniciando procesamiento de PDFs...")

            all_data_frames = []
            total_files = len(self.selected_pages)

            for i, (pdf_file, pages) in enumerate(self.selected_pages.items()):
                filename = os.path.basename(pdf_file)
                self.status_label.config(text=f"Procesando {filename}...")
                self.log_message(f"Procesando {filename} (páginas {min(pages)}-{max(pages)})")

                try:
                    # Extraer año del statement
                    statement_year = self.processor.extract_statement_year(pdf_file)
                    self.log_message(f"Año del statement detectado: {statement_year}")

                    # Extraer balance inicial
                    initial_balance = self.processor.extract_initial_balance(pdf_file)
                    self.log_message(f"Balance inicial: ${initial_balance:.2f}")

                    # Extraer transacciones
                    transactions = self.processor.extract_transactions(pdf_file, pages)
                    self.log_message(f"Transacciones extraídas: {len(transactions)}")

                    if transactions:
                        # Procesar en DataFrame
                        df = self.data_processor.process_extracted_data(transactions, statement_year)
                        all_data_frames.append(df)
                        self.log_message(f"DataFrame creado con {len(df)} filas")
                    else:
                        self.root.after(0, lambda: messagebox.showwarning(
                            "Advertencia", f"No se encontraron transacciones en {filename}"
                        ))
                        self.log_message(f"ADVERTENCIA: No se encontraron transacciones en {filename}")
                        continue

                except Exception as e:
                    error_msg = f"Error procesando {filename}: {str(e)}"
                    self.log_message(f"ERROR: {error_msg}")
                    self.root.after(0, lambda: messagebox.showerror("Error de Procesamiento", error_msg))
                    continue

                # Actualizar progreso
                progress = 10 + (i + 1) / total_files * 70
                self.progress_var.set(progress)

            if not all_data_frames:
                self.root.after(0, lambda: messagebox.showwarning(
                    "Advertencia", "No se encontraron datos de transacciones en ningún archivo"
                ))
                self.log_message("ERROR: No se encontraron datos en ningún archivo")
                self.root.after(0, self._reset_ui)
                return

            self.status_label.config(text="Consolidando datos...")
            self.progress_var.set(80)
            self.log_message("Consolidando datos de múltiples archivos...")

            # Consolidar todos los datos
            consolidated, initial_balance = self.data_processor.consolidate_data(all_data_frames)
            self.log_message(f"Datos consolidados: {len(consolidated)} filas, balance inicial: ${initial_balance:.2f}")

            self.status_label.config(text="Exportando a Excel...")
            self.progress_var.set(90)
            self.log_message("Exportando a Excel...")

            # Pedir ubicación para guardar
            filename = filedialog.asksaveasfilename(
                title="Guardar Archivo Excel",
                defaultextension=".xlsx",
                filetypes=[("Archivos Excel", "*.xlsx")]
            )

            if filename:
                try:
                    success, message, _ = self.excel_exporter.export_to_excel(consolidated, filename, initial_balance)
                    self.progress_var.set(100)
                    if success:
                        self.root.after(0, lambda: messagebox.showinfo("Éxito", f"Datos exportados a {filename}"))
                        self.log_message(f"ÉXITO: Archivo exportado a {filename}")
                    else:
                        self.root.after(0, lambda: messagebox.showerror("Error de Validación", message))
                        self.log_message(f"ERROR de validación: {message}")
                except Exception as e:
                    error_msg = f"Error exportando: {str(e)}"
                    self.root.after(0, lambda: messagebox.showerror("Error de Exportación", error_msg))
                    self.log_message(f"ERROR de exportación: {error_msg}")
            else:
                self.root.after(0, lambda: messagebox.showinfo("Cancelado", "Exportación cancelada"))
                self.log_message("Exportación cancelada por el usuario")

        except Exception as e:
            error_msg = f"Error inesperado durante el procesamiento: {str(e)}"
            self.log_message(f"ERROR inesperado: {error_msg}")
            self.root.after(0, lambda: messagebox.showerror("Error Inesperado", error_msg))

        finally:
            self.root.after(0, self._reset_ui)

    def view_logs(self):
        """Muestra el contenido del archivo de logs."""
        try:
            if os.path.exists(LOGGING_CONFIG['file']):
                with open(LOGGING_CONFIG['file'], 'r', encoding='utf-8') as f:
                    log_content = f.read()
                self.log_text.delete(1.0, tk.END)
                self.log_text.insert(tk.END, log_content)
                self.log_text.see(tk.END)
            else:
                self.log_text.delete(1.0, tk.END)
                self.log_text.insert(tk.END, "No hay archivo de logs disponible.")
        except Exception as e:
            self.log_text.delete(1.0, tk.END)
            self.log_text.insert(tk.END, f"Error leyendo logs: {e}")

    def log_message(self, message):
        """Agrega un mensaje al área de logs."""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        logging.info(message)

    def _reset_ui(self):
        """Restablece los elementos de la UI después del procesamiento."""
        self.process_btn.config(state=tk.NORMAL)
        self.select_files_btn.config(state=tk.NORMAL)
        self.status_label.config(text="")
        self.progress_var.set(0)
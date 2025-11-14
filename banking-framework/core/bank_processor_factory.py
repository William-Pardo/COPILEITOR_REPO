"""
Fábrica para crear procesadores de banco específicos.
Gestiona la carga de configuraciones y creación de instancias.
"""

import json
import os
from banks.bofa_processor import BOFAProcessor
from banks.chase_processor import ChaseProcessor


class BankProcessorFactory:
    """
    Fábrica para crear procesadores de banco basados en configuración.
    """

    def __init__(self, config_dir="config/banks"):
        """
        Inicializa la fábrica con el directorio de configuraciones.

        Args:
            config_dir (str): Directorio donde están las configuraciones de bancos
        """
        self.config_dir = config_dir
        self.bank_configs = {}
        self._load_configs()

    def _load_configs(self):
        """Carga todas las configuraciones de bancos disponibles."""
        if not os.path.exists(self.config_dir):
            print(f"Directorio de configuraciones no encontrado: {self.config_dir}")
            return

        for filename in os.listdir(self.config_dir):
            if filename.endswith('.json'):
                bank_code = filename.replace('.json', '')
                config_path = os.path.join(self.config_dir, filename)

                try:
                    with open(config_path, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                        self.bank_configs[bank_code] = config
                        print(f"Configuración cargada para: {config.get('bank_name', bank_code)}")
                except Exception as e:
                    print(f"Error cargando configuración {filename}: {e}")

    def detect_bank(self, pdf_path):
        """
        Detecta automáticamente qué banco corresponde al PDF.

        Args:
            pdf_path (str): Ruta al archivo PDF

        Returns:
            str: Código del banco detectado, o None si no se detecta
        """
        for bank_code, config in self.bank_configs.items():
            processor_class = self._get_processor_class(bank_code)
            if processor_class:
                processor = processor_class(config)
                if processor.detect_bank_type(pdf_path):
                    return bank_code

        return None

    def create_processor(self, bank_code, config_override=None):
        """
        Crea un procesador para el banco especificado.

        Args:
            bank_code (str): Código del banco
            config_override (dict, optional): Configuración para sobreescribir la por defecto

        Returns:
            BaseBankProcessor: Instancia del procesador, o None si no existe
        """
        if bank_code not in self.bank_configs:
            print(f"Banco no encontrado: {bank_code}")
            return None

        config = self.bank_configs[bank_code].copy()
        if config_override:
            # Fusionar configuraciones (config_override tiene prioridad)
            self._deep_update(config, config_override)

        processor_class = self._get_processor_class(bank_code)
        if processor_class:
            return processor_class(config)

        return None

    def _get_processor_class(self, bank_code):
        """
        Retorna la clase del procesador para el código de banco.

        Args:
            bank_code (str): Código del banco

        Returns:
            class: Clase del procesador
        """
        bank_classes = {
            'bofa': BOFAProcessor,
            'BOFA': BOFAProcessor,
            'chase': ChaseProcessor,
            'CHASE': ChaseProcessor,
            # Aquí se agregarán otros bancos
            # 'wells_fargo': WellsFargoProcessor,
        }

        return bank_classes.get(bank_code)

    def _deep_update(self, base_dict, update_dict):
        """
        Actualiza recursivamente un diccionario con otro.

        Args:
            base_dict (dict): Diccionario base
            update_dict (dict): Diccionario con actualizaciones
        """
        for key, value in update_dict.items():
            if isinstance(value, dict) and key in base_dict and isinstance(base_dict[key], dict):
                self._deep_update(base_dict[key], value)
            else:
                base_dict[key] = value

    def get_available_banks(self):
        """
        Retorna la lista de bancos disponibles.

        Returns:
            list: Lista de códigos de bancos
        """
        return list(self.bank_configs.keys())

    def get_bank_info(self, bank_code):
        """
        Retorna información del banco.

        Args:
            bank_code (str): Código del banco

        Returns:
            dict: Información del banco, o None si no existe
        """
        return self.bank_configs.get(bank_code)
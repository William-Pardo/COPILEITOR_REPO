#!/usr/bin/env python3
"""
Script de prueba para el procesador de cuentas corrientes comerciales de Chase Bank.
"""

import sys
import os
sys.path.append('banking-framework')

from banks.chase_business_checking_processor import ChaseBusinessCheckingProcessor

def test_business_checking_processor():
    """Prueba el procesador de cuentas comerciales de Chase."""

    # Ruta al PDF de cuenta comercial
    pdf_path = "Chase Hand on Tec 2025.pdf"

    if not os.path.exists(pdf_path):
        print(f"Error: No se encuentra el archivo {pdf_path}")
        return

    print("Probando procesador de cuentas comerciales de Chase Bank")
    print(f"Procesando: {pdf_path}")
    print("-" * 60)

    # Crear procesador
    processor = ChaseBusinessCheckingProcessor()

    try:
        # Extraer balance inicial
        initial_balance = processor.extract_initial_balance(pdf_path)
        print(f"Balance inicial: ${initial_balance:,.2f}")

        # Extraer depósitos
        deposits = processor.extract_deposits(pdf_path)
        print(f"Depositos encontrados: {len(deposits)}")
        for i, deposit in enumerate(deposits[:3]):  # Mostrar primeros 3
            print(f"   {i+1}. {deposit['Date']} - {deposit['Description'][:50]}... ${deposit['Amount']}")

        # Extraer transacciones ATM/débito
        atm_debit = processor.extract_atm_debit_transactions(pdf_path)
        print(f"Transacciones ATM/Debito: {len(atm_debit)}")
        for i, transaction in enumerate(atm_debit[:3]):  # Mostrar primeros 3
            print(f"   {i+1}. {transaction['Date']} - {transaction['Description'][:50]}... ${transaction['Amount']}")

        # Extraer retiros electrónicos
        electronic = processor.extract_electronic_withdrawals(pdf_path)
        print(f"Retiros electronicos: {len(electronic)}")
        for i, transaction in enumerate(electronic[:3]):  # Mostrar primeros 3
            print(f"   {i+1}. {transaction['Date']} - {transaction['Description'][:50]}... ${transaction['Amount']}")

        # Extraer cargos de servicio
        charges = processor.extract_service_charges(pdf_path)
        print(f"Cargos de servicio: {len(charges)}")
        for i, charge in enumerate(charges[:3]):  # Mostrar primeros 3
            print(f"   {i+1}. {charge['Date']} - {charge['Description'][:50]}... ${charge['Amount']}")

        # Extraer todas las transacciones
        all_transactions = processor.extract_transactions(pdf_path)
        print(f"Total de transacciones: {len(all_transactions)}")

        # Mostrar resumen por tipo
        types = {}
        for transaction in all_transactions:
            ttype = transaction['Type']
            types[ttype] = types.get(ttype, 0) + 1

        print("\nResumen por tipo de transaccion:")
        for ttype, count in types.items():
            print(f"   {ttype}: {count} transacciones")

        print("\nPrueba completada exitosamente!")

    except Exception as e:
        print(f"❌ Error durante la prueba: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_business_checking_processor()
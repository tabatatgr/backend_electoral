#!/usr/bin/env python3
"""
Debug específico para MC en diputados 2018
Verificar si las coaliciones funcionan correctamente en diputados
"""

import pandas as pd
from engine.procesar_diputados_v2 import procesar_diputados_v2

def main():
    print("=== ANÁLISIS MC DIPUTADOS 2018 ===")
    
    # Procesar con el sistema actual
    resultado = procesar_diputados_v2(
        path_parquet="data/computos_diputados_2018.parquet",
        anio=2018, 
        print_debug=True
    )
    
    print("\n=== ESTRUCTURA DEL RESULTADO ===")
    print(f"Tipo: {type(resultado)}")
    if isinstance(resultado, dict):
        print(f"Claves: {list(resultado.keys())}")
        for key, value in resultado.items():
            print(f"{key}: {type(value)} - {value}")
    
    # Buscar específicamente MC
    print("\n=== ESCAÑOS PARA MC ===")
    if isinstance(resultado, dict):
        if 'tot' in resultado:
            mc_escanos = resultado['tot'].get('MC', 0)
            print(f"MC total: {mc_escanos} escaños")
        if 'mr' in resultado:
            mc_mr = resultado['mr'].get('MC', 0)
            print(f"MC MR: {mc_mr} escaños")
        if 'rp' in resultado:
            mc_rp = resultado['rp'].get('MC', 0)
            print(f"MC RP: {mc_rp} escaños")
    else:
        # Si es DataFrame
        if 'PARTIDO' in resultado.columns:
            mc_data = resultado[resultado['PARTIDO'] == 'MC']
            if len(mc_data) > 0:
                mc_escanos = mc_data['ESCANOS'].sum()
                print(f"MC total: {mc_escanos} escaños")
            else:
                print("MC: 0 escaños")
    
    print("\n=== RESULTADO COMPLETO ===")
    print("Escaños totales:")
    if isinstance(resultado, dict) and 'tot' in resultado:
        for partido, escanos in sorted(resultado['tot'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {partido}: {escanos} escaños")
    
    # Verificar siglado
    print("\n=== VERIFICACIÓN ARCHIVO SIGLADO ===")
    try:
        siglado = pd.read_csv("data/siglado-diputados-2018.csv")
        mc_siglado = siglado[siglado['grupo_parlamentario'] == 'MC']
        print(f"Escaños de MC en siglado: {len(mc_siglado)}")
        
        # Mostrar algunos ejemplos
        print("Ejemplos de distritos MC:")
        ejemplos = mc_siglado[['entidad', 'distrito', 'coalicion']].head(10)
        for _, row in ejemplos.iterrows():
            print(f"  {row['entidad']} D{row['distrito']}: {row['coalicion']}")
        
    except Exception as e:
        print(f"Error leyendo siglado: {e}")

if __name__ == "__main__":
    main()

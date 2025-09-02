#!/usr/bin/env python3
"""
Test específico para 2021
"""

from engine.procesar_diputados_v2 import procesar_diputados_v2
from engine.recomposicion import parties_for

def test_2021():
    print("🔍 PROBANDO ESPECÍFICAMENTE 2021")
    print("=" * 40)
    
    try:
        partidos = parties_for(2021)
        print(f"Partidos para 2021: {partidos}")
        
        resultado = procesar_diputados_v2(
            path_parquet='data/computos_diputados_2021.parquet',
            partidos_base=partidos,
            anio=2021,
            path_siglado='data/siglado-diputados-2021.csv',
            sistema='rp',
            mr_seats=0,
            rp_seats=300,
            max_seats=300,
            seed=42,
            print_debug=True
        )
        
        print(f"Resultado: {resultado}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_2021()

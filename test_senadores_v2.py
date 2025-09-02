"""
Test procesar_senadores_v2 - Verificación de la nueva implementación
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from engine.procesar_senadores_v2 import procesar_senadores_v2

def test_senadores_v2():
    """Test de la nueva implementación de senadores"""
    print("=== TEST PROCESAR SENADORES V2 ===")
    
    # Rutas de archivos
    path_parquet_2024 = "data/computos_senado_2024.parquet"
    path_siglado_2024 = "data/siglado-senado-2024.csv"
    
    if not os.path.exists(path_parquet_2024):
        print(f"[ERROR] No existe: {path_parquet_2024}")
        return
    
    if not os.path.exists(path_siglado_2024):
        print(f"[ERROR] No existe: {path_siglado_2024}")
        return
    
    try:
        # Ejecutar procesamiento
        print(f"\n--- Procesando Senado 2024 ---")
        resultado = procesar_senadores_v2(
            path_parquet=path_parquet_2024,
            anio=2024,
            path_siglado=path_siglado_2024,
            partidos_base=["PAN","PRI","PRD","PVEM","PT","MC","MORENA"],
            max_seats=128,
            umbral=0.03
        )
        
        print(f"\n--- RESULTADOS SENADO 2024 ---")
        partidos = ["MORENA", "PAN", "PRI", "PRD", "PVEM", "PT", "MC"]
        
        print(f"{'Partido':<10} {'MR+PM':<8} {'RP':<6} {'Total':<8} {'Votos':<12}")
        print("-" * 50)
        
        total_mr_pm = 0
        total_rp = 0
        total_escanos = 0
        total_votos = 0
        
        for p in partidos:
            mr_pm = resultado['mr'].get(p, 0)
            rp = resultado['rp'].get(p, 0)
            total = resultado['tot'].get(p, 0)
            votos = resultado['votos'].get(p, 0)
            
            print(f"{p:<10} {mr_pm:<8} {rp:<6} {total:<8} {votos:<12,}")
            
            total_mr_pm += mr_pm
            total_rp += rp
            total_escanos += total
            total_votos += votos
        
        print("-" * 50)
        print(f"{'TOTALES':<10} {total_mr_pm:<8} {total_rp:<6} {total_escanos:<8} {total_votos:<12,}")
        
        print(f"\n--- VALIDACIONES ---")
        print(f"Total MR+PM: {total_mr_pm} (esperado: 96)")
        print(f"Total RP: {total_rp} (esperado: 32)")
        print(f"Total escaños: {total_escanos} (esperado: 128)")
        
        # Validaciones constitucionales
        if total_mr_pm == 96:
            print("✓ MR+PM correcto (64 MR + 32 PM = 96)")
        else:
            print(f"✗ MR+PM incorrecto: {total_mr_pm} ≠ 96")
            
        if total_rp == 32:
            print("✓ RP correcto")
        else:
            print(f"✗ RP incorrecto: {total_rp} ≠ 32")
            
        if total_escanos == 128:
            print("✓ Total escaños correcto")
        else:
            print(f"✗ Total escaños incorrecto: {total_escanos} ≠ 128")
        
        # Mostrar distribución por tipo
        print(f"\n--- DISTRIBUCIÓN POR TIPO ---")
        print(f"Mayoría Relativa + Primera Minoría: {total_mr_pm} escaños (75%)")
        print(f"Representación Proporcional: {total_rp} escaños (25%)")
        
        return resultado
        
    except Exception as e:
        print(f"[ERROR] test_senadores_v2: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    test_senadores_v2()

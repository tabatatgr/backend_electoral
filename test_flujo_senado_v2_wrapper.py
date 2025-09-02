"""
Test del flujo completo usando wrappers con senadores v2
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from engine.wrappers import run_simulacion

def test_flujo_senado_v2():
    """Test del flujo completo usando wrappers"""
    print("=== TEST FLUJO SENADO V2 CON WRAPPERS ===")
    
    try:
        # Usar el wrapper para procesar senado 2024
        print(f"\n--- Procesando Senado 2024 con wrapper ---")
        resultado = run_simulacion(
            anio=2024,
            camara="senado",
            modelo="vigente",
            umbral=0.03,
            recomposicion_rule="equal_residue_siglado"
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
            
        # Comparar con resultado anterior (debería ser diferente al bug anterior)
        if total_mr_pm > 0 and total_rp > 0:
            print("✓ ¡La implementación v2 está funcionando! (ya no asigna todo como RP)")
        else:
            print("✗ Algo sigue mal en la asignación")
        
        return resultado
        
    except Exception as e:
        print(f"[ERROR] test_flujo_senado_v2: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    test_flujo_senado_v2()

# ============================================================
# test_simple_diputados_v2.py
# ------------------------------------------------------------
# Prueba simple de la versión mejorada del procesador de diputados
# ============================================================

import numpy as np
from engine.procesar_diputados_v2 import LR_ties, aplicar_topes_nacionales, asignadip_v2

def test_lr_ties_simple():
    """Prueba básica del algoritmo LR_ties"""
    print("=== Prueba LR_ties ===")
    
    # Caso simple: 4 partidos, 10 escaños
    votos = np.array([1000.0, 800.0, 600.0, 400.0])
    escanos = 10
    
    resultado = LR_ties(votos, escanos, seed=42)
    print(f"Votos: {votos}")
    print(f"Escaños asignados: {resultado}")
    print(f"Total asignado: {np.sum(resultado)}")
    print(f"✅ Suma correcta: {np.sum(resultado) == escanos}")
    
    return resultado

def test_topes_simple():
    """Prueba básica de aplicación de topes"""
    print("\n=== Prueba Topes Nacionales ===")
    
    # Partido dominante que debe ser limitado
    s_mr = np.array([120, 80, 50, 50])    # MR
    s_rp = np.array([100, 50, 25, 25])    # RP inicial  
    v_nacional = np.array([0.4, 0.3, 0.2, 0.1])  # 40%, 30%, 20%, 10%
    S = 300
    
    print(f"MR: {s_mr}")
    print(f"RP inicial: {s_rp}")
    print(f"Votos nacionales: {v_nacional}")
    
    resultado = aplicar_topes_nacionales(s_mr, s_rp, v_nacional, S)
    
    print(f"RP después de topes: {resultado['s_rp']}")
    print(f"Total final: {resultado['s_tot']}")
    print(f"Suma total: {np.sum(resultado['s_tot'])}")
    print(f"✅ Suma correcta: {np.sum(resultado['s_tot']) == S}")
    
    # Verificar límites de sobrerrepresentación
    for i in range(len(s_mr)):
        prop_escanos = resultado['s_tot'][i] / S
        limite = v_nacional[i] + 0.08
        cumple = prop_escanos <= limite + 1e-6
        print(f"Partido {i}: {prop_escanos:.3f} <= {limite:.3f} ✅" if cumple else f"Partido {i}: {prop_escanos:.3f} > {limite:.3f} ❌")
    
    return resultado

def test_asignadip_completo():
    """Prueba completa del algoritmo principal"""
    print("\n=== Prueba Asignación Completa ===")
    
    # Datos de ejemplo (simulan elección)
    x = np.array([2000000, 1500000, 1000000, 800000, 200000])  # Votos por partido
    ssd = np.array([100, 80, 60, 40, 0])  # MR por partido
    
    print(f"Votos por partido: {x}")
    print(f"MR por partido: {ssd}")
    
    # Escenario 1: Sistema mixto normal
    resultado = asignadip_v2(
        x=x, ssd=ssd, 
        m=200, S=500,  # 200 RP, 500 total
        threshold=0.03,
        apply_caps=True,
        seed=42,
        print_debug=True
    )
    
    print(f"\nResultados Sistema Mixto:")
    print(f"MR: {resultado['seats'][0]}")
    print(f"RP: {resultado['seats'][1]}")
    print(f"Total: {resultado['seats'][2]}")
    print(f"Partidos >=3%: {resultado['meta']['ok_3pct']}")
    
    # Escenario 2: Plan A (solo RP)
    print(f"\n{'='*40}")
    print("PLAN A (Solo RP)")
    print(f"{'='*40}")
    
    resultado_plan_a = asignadip_v2(
        x=x, ssd=np.zeros(5),  # Sin MR
        m=500, S=500,  # Todo RP
        threshold=0.03,
        apply_caps=True,
        seed=42,
        print_debug=True
    )
    
    print(f"\nResultados Plan A:")
    print(f"MR: {resultado_plan_a['seats'][0]}")
    print(f"RP: {resultado_plan_a['seats'][1]}")
    print(f"Total: {resultado_plan_a['seats'][2]}")
    
    return resultado, resultado_plan_a

if __name__ == "__main__":
    print("🚀 Iniciando pruebas del procesador de diputados v2...")
    
    try:
        # Pruebas individuales
        test_lr_ties_simple()
        test_topes_simple()
        test_asignadip_completo()
        
        print("\n🎯 ¡Todas las pruebas completadas exitosamente!")
        
    except Exception as e:
        print(f"\n❌ Error en las pruebas: {e}")
        import traceback
        traceback.print_exc()

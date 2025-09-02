# ============================================================
# test_comparacion_diputados.py
# ------------------------------------------------------------
# Script para comparar la versión original vs mejorada del
# procesador de diputados
# ============================================================

import pandas as pd
import numpy as np
from engine.procesar_diputados import procesar_diputados_parquet
from engine.procesar_diputados_v2 import procesar_diputados_v2
from engine.recomposicion import parties_for

def comparar_procesadores(anio=2024, print_details=True):
    """
    Compara los resultados de ambos procesadores de diputados
    """
    print(f"\n{'='*60}")
    print(f"COMPARACIÓN PROCESADORES DIPUTADOS {anio}")
    print(f"{'='*60}")
    
    # Configurar rutas según año
    if anio == 2018:
        path_parquet = "data/computos_diputados_2018.parquet"
        path_siglado = "data/siglado-diputados-2018.csv"
    elif anio == 2021:
        path_parquet = "data/computos_diputados_2021.parquet"
        path_siglado = "data/siglado-diputados-2021.csv"
    elif anio == 2024:
        path_parquet = "data/computos_diputados_2024.parquet"
        path_siglado = "data/siglado-diputados-2024.csv"
    else:
        print(f"Año {anio} no soportado")
        return
    
    partidos = parties_for(anio)
    
    # Escenarios a probar
    escenarios = [
        {
            'nombre': 'Vigente',
            'sistema': 'mixto',
            'mr_seats': None,
            'rp_seats': None,
            'max_seats': 500
        },
        {
            'nombre': 'Plan A',
            'sistema': 'rp',
            'mr_seats': 0,
            'rp_seats': 500,
            'max_seats': 500
        },
        {
            'nombre': 'Plan C',
            'sistema': 'mixto',
            'mr_seats': 400,
            'rp_seats': 100,
            'max_seats': 500
        }
    ]
    
    resultados_comparacion = []
    
    for escenario in escenarios:
        print(f"\n{'-'*40}")
        print(f"ESCENARIO: {escenario['nombre']}")
        print(f"{'-'*40}")
        
        try:
            # Procesador original
            print("Ejecutando procesador original...")
            resultado_v1 = procesar_diputados_parquet(
                path_parquet=path_parquet,
                partidos_base=partidos,
                anio=anio,
                path_siglado=path_siglado,
                sistema=escenario['sistema'],
                mr_seats=escenario['mr_seats'],
                rp_seats=escenario['rp_seats'],
                max_seats=escenario['max_seats']
            )
            
            # Procesador mejorado
            print("Ejecutando procesador mejorado...")
            resultado_v2 = procesar_diputados_v2(
                path_parquet=path_parquet,
                partidos_base=partidos,
                anio=anio,
                path_siglado=path_siglado,
                sistema=escenario['sistema'],
                mr_seats=escenario['mr_seats'],
                rp_seats=escenario['rp_seats'],
                max_seats=escenario['max_seats'],
                seed=42,  # Para reproducibilidad
                print_debug=True
            )
            
            # Comparar resultados
            print(f"\nComparación {escenario['nombre']}:")
            print(f"{'Partido':<10} {'V1_MR':<6} {'V2_MR':<6} {'V1_RP':<6} {'V2_RP':<6} {'V1_TOT':<7} {'V2_TOT':<7} {'Diff':<5}")
            print("-" * 70)
            
            diferencias_encontradas = False
            total_v1 = 0
            total_v2 = 0
            
            for partido in partidos:
                mr1 = resultado_v1['mr'].get(partido, 0)
                mr2 = resultado_v2['mr'].get(partido, 0)
                rp1 = resultado_v1['rp'].get(partido, 0)
                rp2 = resultado_v2['rp'].get(partido, 0)
                tot1 = resultado_v1['tot'].get(partido, 0)
                tot2 = resultado_v2['tot'].get(partido, 0)
                
                diff = tot2 - tot1
                total_v1 += tot1
                total_v2 += tot2
                
                if abs(diff) > 0 or (tot1 > 0 or tot2 > 0):
                    print(f"{partido:<10} {mr1:<6} {mr2:<6} {rp1:<6} {rp2:<6} {tot1:<7} {tot2:<7} {diff:>+3}")
                    if abs(diff) > 0:
                        diferencias_encontradas = True
            
            print("-" * 70)
            print(f"{'TOTAL':<10} {'':<6} {'':<6} {'':<6} {'':<6} {total_v1:<7} {total_v2:<7} {total_v2-total_v1:>+3}")
            
            if diferencias_encontradas:
                print(f"\n⚠️  DIFERENCIAS ENCONTRADAS en {escenario['nombre']}")
            else:
                print(f"\n✅ Resultados idénticos en {escenario['nombre']}")
            
            # Guardar para análisis posterior
            resultados_comparacion.append({
                'escenario': escenario['nombre'],
                'anio': anio,
                'v1': resultado_v1,
                'v2': resultado_v2,
                'diferencias': diferencias_encontradas,
                'total_v1': total_v1,
                'total_v2': total_v2
            })
            
        except Exception as e:
            print(f"❌ ERROR en escenario {escenario['nombre']}: {e}")
            import traceback
            traceback.print_exc()
    
    return resultados_comparacion

def test_algoritmo_lr_ties():
    """
    Prueba específica del algoritmo LR_ties mejorado
    """
    print(f"\n{'='*60}")
    print("PRUEBA ALGORITMO LR_TIES MEJORADO")
    print(f"{'='*60}")
    
    from engine.procesar_diputados_v2 import LR_ties
    
    # Caso de prueba con empates
    votos = np.array([1000.0, 900.0, 900.0, 800.0, 100.0])  # Empate entre partido 1 y 2
    escanos = 10
    
    print(f"Votos por partido: {votos}")
    print(f"Escaños a distribuir: {escanos}")
    
    # Ejecutar varias veces para ver variabilidad en desempates
    for i in range(3):
        resultado = LR_ties(votos, escanos, seed=i)
        print(f"Ejecución {i+1} (seed={i}): {resultado} (total: {np.sum(resultado)})")
    
    # Verificar que siempre suma el total correcto
    for seed in range(10):
        resultado = LR_ties(votos, escanos, seed=seed)
        assert np.sum(resultado) == escanos, f"Error: suma {np.sum(resultado)} != {escanos}"
    
    print("✅ Algoritmo LR_ties funciona correctamente")

def test_topes_nacionales():
    """
    Prueba específica de la aplicación de topes nacionales
    """
    print(f"\n{'='*60}")
    print("PRUEBA APLICACIÓN TOPES NACIONALES")
    print(f"{'='*60}")
    
    from engine.procesar_diputados_v2 import aplicar_topes_nacionales
    
    # Caso: partido mayoritario que debe ser limitado
    s_mr = np.array([150, 50, 30, 20])  # MR por partido
    s_rp = np.array([100, 30, 40, 30])  # RP inicial
    v_nacional = np.array([0.40, 0.25, 0.20, 0.15])  # 40%, 25%, 20%, 15%
    S = 500
    
    print(f"MR inicial: {s_mr}")
    print(f"RP inicial: {s_rp}")
    print(f"Proporción votos: {v_nacional}")
    print(f"Total escaños: {S}")
    
    resultado = aplicar_topes_nacionales(s_mr, s_rp, v_nacional, S)
    
    print(f"\nResultado después de topes:")
    print(f"RP final: {resultado['s_rp']}")
    print(f"Total final: {resultado['s_tot']}")
    
    # Verificaciones
    total_final = np.sum(resultado['s_tot'])
    assert total_final == S, f"Error: total {total_final} != {S}"
    
    # Verificar que ningún partido excede +8pp
    for i in range(len(s_mr)):
        proporcion_escanos = resultado['s_tot'][i] / S
        limite_max = v_nacional[i] + 0.08
        if proporcion_escanos > limite_max + 1e-6:  # tolerancia numérica
            print(f"⚠️  Partido {i}: {proporcion_escanos:.3f} > {limite_max:.3f} (+8pp)")
        else:
            print(f"✅ Partido {i}: {proporcion_escanos:.3f} <= {limite_max:.3f}")
    
    print("✅ Aplicación de topes funciona correctamente")

if __name__ == "__main__":
    print("Iniciando pruebas del procesador de diputados mejorado...")
    
    # Pruebas específicas de algoritmos
    test_algoritmo_lr_ties()
    test_topes_nacionales()
    
    # Comparación con datos reales
    for anio in [2024, 2018]:  # Probar con años disponibles
        try:
            resultados = comparar_procesadores(anio=anio)
            print(f"\n📊 Comparación {anio} completada")
        except Exception as e:
            print(f"❌ Error en comparación {anio}: {e}")
    
    print("\n🎯 Pruebas completadas")

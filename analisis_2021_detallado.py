#!/usr/bin/env python3
"""
Análisis específico de diputados 2021 - Pipeline vs Resumen oficial
"""

import pandas as pd
import numpy as np

def analizar_2021():
    print("🔍 ANÁLISIS ESPECÍFICO DIPUTADOS 2021")
    print("=" * 50)
    
    # Cargar datos
    pipeline_v2 = pd.read_csv('resultados_pipeline_v2.csv')
    resumen_oficial = pd.read_parquet('data/resumen-modelos-votos-escanos-diputados.parquet')
    
    # Filtrar datos de 2021
    pipeline_2021 = pipeline_v2[pipeline_v2['anio'] == 2021].copy()
    resumen_2021 = resumen_oficial[resumen_oficial['anio'] == 2021].copy()
    
    print(f"📊 Pipeline 2021: {len(pipeline_2021)} registros")
    print(f"📊 Resumen 2021: {len(resumen_2021)} registros")
    print()
    
    # Verificar qué modelos hay en el resumen oficial
    print("🏷️ MODELOS EN RESUMEN OFICIAL 2021:")
    if len(resumen_2021) > 0:
        modelos_resumen = resumen_2021['modelo'].unique()
        for modelo in modelos_resumen:
            count = len(resumen_2021[resumen_2021['modelo'] == modelo])
            total_escanos = resumen_2021[resumen_2021['modelo'] == modelo]['total_escanos'].iloc[0] if count > 0 else 0
            print(f"  '{modelo}': {count} partidos, Total escaños: {total_escanos}")
            
        print(f"\n📋 TODOS LOS MODELOS ÚNICOS: {list(modelos_resumen)}")
    else:
        print("  ❌ No hay datos en resumen oficial para 2021")
    print()
    
    # Mapeo de escenarios - vamos a usar los nombres exactos
    mapeo_escenarios = {
        'Vigente': 'Vigente',
        'Plan A': 'Plan A', 
        'Plan C': 'Plan C'
    }
    
    # Analizar cada escenario
    for escenario_pipeline, modelo_resumen in mapeo_escenarios.items():
        print(f"🎯 ANÁLISIS {escenario_pipeline} (modelo: {modelo_resumen})")
        print("-" * 40)
        
        # Datos del pipeline
        pipeline_esc = pipeline_2021[pipeline_2021['escenario'] == escenario_pipeline].copy()
        
        if len(pipeline_esc) == 0:
            print(f"  ❌ No hay datos en pipeline para {escenario_pipeline}")
            continue
            
        # Datos del resumen oficial
        resumen_esc = resumen_2021[resumen_2021['modelo'] == modelo_resumen].copy()
        
        if len(resumen_esc) == 0:
            print(f"  ❌ No hay datos en resumen para modelo {modelo_resumen}")
            continue
        
        # Totales
        total_dip_pipeline = pipeline_esc['dip_total'].sum()
        total_escanos_resumen = resumen_esc['total_escanos'].iloc[0] if len(resumen_esc) > 0 else 0
        
        print(f"  📊 Total diputados:")
        print(f"     Pipeline: {total_dip_pipeline}")
        print(f"     Resumen:  {total_escanos_resumen}")
        
        if total_dip_pipeline != total_escanos_resumen:
            print(f"     ❌ DIFERENCIA: {total_dip_pipeline - total_escanos_resumen}")
        else:
            print(f"     ✅ Totales coinciden")
        print()
        
        # Comparación por partido
        print(f"  📋 COMPARACIÓN POR PARTIDO:")
        print(f"     {'Partido':<8} {'Pipeline':<8} {'Resumen':<8} {'Diff':<6}")
        print(f"     {'-'*8} {'-'*8} {'-'*8} {'-'*6}")
        
        # Obtener todos los partidos
        partidos_pipeline = set(pipeline_esc['partido'].unique())
        partidos_resumen = set(resumen_esc['partido'].unique())
        todos_partidos = sorted(partidos_pipeline.union(partidos_resumen))
        
        total_diff = 0
        for partido in todos_partidos:
            # Escaños en pipeline
            pip_data = pipeline_esc[pipeline_esc['partido'] == partido]
            escanos_pip = pip_data['dip_total'].sum() if len(pip_data) > 0 else 0
            
            # Escaños en resumen
            res_data = resumen_esc[resumen_esc['partido'] == partido]
            escanos_res = res_data['asientos_partido'].sum() if len(res_data) > 0 else 0
            
            diff = escanos_pip - escanos_res
            total_diff += abs(diff)
            
            status = "✅" if diff == 0 else "❌"
            print(f"     {partido:<8} {escanos_pip:<8} {escanos_res:<8.0f} {diff:+6.0f} {status}")
        
        print(f"     {'-'*8} {'-'*8} {'-'*8} {'-'*6}")
        print(f"     {'TOTAL':<8} {total_dip_pipeline:<8} {total_escanos_resumen:<8.0f} {total_dip_pipeline-total_escanos_resumen:+6.0f}")
        print(f"     Diferencia absoluta total: {total_diff:.0f}")
        print()

if __name__ == "__main__":
    analizar_2021()

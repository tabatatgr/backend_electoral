#!/usr/bin/env python3
"""
Comparación específica Plan C: Pipeline V1 vs V2
Identificar las diferencias exactas
"""

import pandas as pd

def comparar_plan_c_v1_v2():
    print("🔍 COMPARACIÓN PLAN C: Pipeline V1 vs V2")
    print("=" * 60)
    
    # Cargar ambos pipelines
    try:
        pipeline_v1 = pd.read_csv('resultados_pipeline.csv')
        pipeline_v2 = pd.read_csv('resultados_pipeline_v2.csv')
    except Exception as e:
        print(f"❌ Error cargando archivos: {e}")
        return
    
    print("📁 Archivos cargados exitosamente")
    print(f"   Pipeline V1: {len(pipeline_v1)} registros")
    print(f"   Pipeline V2: {len(pipeline_v2)} registros")
    print()
    
    # Analizar por año
    for anio in [2018, 2021, 2024]:
        print(f"📅 COMPARACIÓN {anio} - PLAN C")
        print("-" * 50)
        
        # Pipeline V1 - Plan C
        v1_data = pipeline_v1[
            (pipeline_v1['anio'] == anio) & 
            (pipeline_v1['esquema'] == 'plan_c') &
            (pipeline_v1['camara'] == 'diputados')
        ].copy()
        
        # Pipeline V2 - Plan C
        v2_data = pipeline_v2[
            (pipeline_v2['anio'] == anio) & 
            (pipeline_v2['escenario'] == 'Plan C')
        ].copy()
        
        if len(v1_data) == 0:
            print(f"   ❌ No hay datos V1 para {anio}")
        if len(v2_data) == 0:
            print(f"   ❌ No hay datos V2 para {anio}")
        if len(v1_data) == 0 or len(v2_data) == 0:
            continue
        
        # Totales
        v1_total_mr = v1_data['mr'].sum()
        v1_total_rp = v1_data['rp'].sum()
        v1_total = v1_data['escanos'].sum()
        
        v2_total_mr = v2_data['dip_mr'].sum()
        v2_total_rp = v2_data['dip_rp'].sum()
        v2_total = v2_data['dip_total'].sum()
        
        print(f"   📊 TOTALES:")
        print(f"      V1: {v1_total} total ({v1_total_mr} MR + {v1_total_rp} RP)")
        print(f"      V2: {v2_total} total ({v2_total_mr} MR + {v2_total_rp} RP)")
        
        if v1_total != v2_total:
            print(f"      ⚠️  DIFERENCIA EN TOTALES: {v2_total - v1_total}")
        
        print()
        
        # Comparación por partido
        print(f"   📋 COMPARACIÓN POR PARTIDO:")
        print(f"      {'Partido':<8} {'V1_MR':<5} {'V2_MR':<5} {'V1_RP':<5} {'V2_RP':<5} {'V1_Tot':<5} {'V2_Tot':<5} {'Diff':<5}")
        print(f"      {'-'*8} {'-'*5} {'-'*5} {'-'*5} {'-'*5} {'-'*5} {'-'*5} {'-'*5}")
        
        # Obtener todos los partidos (filtrar nans)
        partidos_v1 = set(v1_data['partido'].dropna().unique())
        partidos_v2 = set(v2_data['partido'].dropna().unique())
        todos_partidos = sorted([p for p in partidos_v1.union(partidos_v2) if pd.notna(p) and str(p) != 'nan'])
        
        diferencias_significativas = []
        
        for partido in todos_partidos:
            # Datos V1
            v1_partido = v1_data[v1_data['partido'] == partido]
            v1_mr = v1_partido['mr'].sum() if len(v1_partido) > 0 else 0
            v1_rp = v1_partido['rp'].sum() if len(v1_partido) > 0 else 0
            v1_tot = v1_partido['escanos'].sum() if len(v1_partido) > 0 else 0
            
            # Datos V2
            v2_partido = v2_data[v2_data['partido'] == partido]
            v2_mr = v2_partido['dip_mr'].sum() if len(v2_partido) > 0 else 0
            v2_rp = v2_partido['dip_rp'].sum() if len(v2_partido) > 0 else 0
            v2_tot = v2_partido['dip_total'].sum() if len(v2_partido) > 0 else 0
            
            diff = v2_tot - v1_tot
            
            if v1_tot > 0 or v2_tot > 0:  # Solo mostrar partidos con escaños
                print(f"      {partido:<8} {v1_mr:<5} {v2_mr:<5} {v1_rp:<5} {v2_rp:<5} {v1_tot:<5} {v2_tot:<5} {diff:+5}")
                
                if abs(diff) > 0:
                    diferencias_significativas.append((partido, diff))
        
        # Resumen de diferencias
        if diferencias_significativas:
            print(f"\n   ⚠️  DIFERENCIAS SIGNIFICATIVAS:")
            for partido, diff in diferencias_significativas:
                print(f"      {partido}: {diff:+d} escaños")
        else:
            print(f"\n   ✅ Los resultados son idénticos")
        
        # Verificar votos también
        print(f"\n   🗳️  COMPARACIÓN DE VOTOS:")
        v1_total_votos = v1_data['votos'].sum()
        v2_total_votos = v2_data['dip_votos'].sum()
        print(f"      V1 Total votos: {v1_total_votos:,}")
        print(f"      V2 Total votos: {v2_total_votos:,}")
        if v1_total_votos != v2_total_votos:
            print(f"      ⚠️  DIFERENCIA EN VOTOS: {v2_total_votos - v1_total_votos:,}")
        
        print("\n" + "="*60)

if __name__ == "__main__":
    comparar_plan_c_v1_v2()

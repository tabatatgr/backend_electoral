#!/usr/bin/env python3
"""
Verificar contra qué datos estamos comparando
"""

import pandas as pd
import numpy as np

def investigar_fuentes():
    print("🔍 INVESTIGACIÓN DE FUENTES DE DATOS")
    print("=" * 50)
    
    # Cargar todos los datos disponibles
    print("📁 ARCHIVOS DISPONIBLES:")
    
    try:
        resumen_dip = pd.read_parquet('data/resumen-modelos-votos-escanos-diputados.parquet')
        print(f"✅ resumen-modelos-votos-escanos-diputados.parquet: {len(resumen_dip)} registros")
        print(f"   Columnas: {list(resumen_dip.columns)}")
        print(f"   Años: {sorted(resumen_dip['anio'].unique())}")
        print()
    except Exception as e:
        print(f"❌ Error cargando resumen diputados: {e}")
    
    try:
        resumen_sen = pd.read_parquet('data/senado-resumen-modelos-votos-escanos.parquet')
        print(f"✅ senado-resumen-modelos-votos-escanos.parquet: {len(resumen_sen)} registros")
        print(f"   Columnas: {list(resumen_sen.columns)}")
        print(f"   Años: {sorted(resumen_sen['anio'].unique())}")
        print()
    except Exception as e:
        print(f"❌ Error cargando resumen senado: {e}")
    
    # Pipeline actual
    try:
        pipeline_v2 = pd.read_csv('resultados_pipeline_v2.csv')
        print(f"✅ resultados_pipeline_v2.csv: {len(pipeline_v2)} registros")
        print(f"   Columnas: {list(pipeline_v2.columns)}")
        print(f"   Años: {sorted(pipeline_v2['anio'].unique())}")
        print()
    except Exception as e:
        print(f"❌ Error cargando pipeline v2: {e}")
    
    # Pipeline original
    try:
        pipeline_v1 = pd.read_csv('resultados_pipeline.csv')
        print(f"✅ resultados_pipeline.csv: {len(pipeline_v1)} registros")
        print(f"   Columnas: {list(pipeline_v1.columns)}")
        print(f"   Años: {sorted(pipeline_v1['anio'].unique())}")
        print()
    except Exception as e:
        print(f"❌ Error cargando pipeline v1: {e}")
    
    print("🔍 ANÁLISIS DETALLADO 2021 - RESUMEN OFICIAL:")
    print("-" * 50)
    
    # Analizar resumen oficial 2021 en detalle
    resumen_2021 = resumen_dip[resumen_dip['anio'] == 2021].copy()
    
    for modelo in ['Vigente', 'Plan A', 'Plan C']:
        print(f"\n📊 MODELO: {modelo}")
        data_modelo = resumen_2021[resumen_2021['modelo'] == modelo].copy()
        
        if len(data_modelo) == 0:
            print(f"   ❌ No hay datos para {modelo}")
            continue
            
        print(f"   Partidos: {len(data_modelo)}")
        print(f"   Total escaños: {data_modelo['total_escanos'].iloc[0]}")
        
        # Convertir total_votos a número si es string
        total_votos = data_modelo['total_votos'].iloc[0]
        if isinstance(total_votos, str):
            try:
                total_votos = float(total_votos.replace(',', ''))
            except:
                total_votos = 0
        print(f"   Total votos: {total_votos:,.0f}")
        
        # Mostrar top partidos
        top_partidos = data_modelo.nlargest(5, 'asientos_partido')[['partido', 'asientos_partido', 'pct_votos', 'pct_escanos']]
        print(f"   Top 5 partidos:")
        for _, row in top_partidos.iterrows():
            print(f"     {row['partido']:<8}: {row['asientos_partido']:<3.0f} escaños ({row['pct_escanos']:<5.1f}%) | {row['pct_votos']:<5.1f}% votos")
    
    print("\n🔍 COMPARACIÓN CON PIPELINE V1 (ORIGINAL):")
    print("-" * 50)
    
    # Comparar con pipeline v1 también
    if 'pipeline_v1' in locals():
        pipeline_2021_v1 = pipeline_v1[pipeline_v1['anio'] == 2021].copy()
        
        print(f"Pipeline V1 2021: {len(pipeline_2021_v1)} registros")
        print(f"Columnas: {list(pipeline_2021_v1.columns)}")
        
        if 'esquema' in pipeline_2021_v1.columns:
            esquemas = pipeline_2021_v1['esquema'].unique()
            print(f"Esquemas disponibles: {list(esquemas)}")
            
            for esquema in esquemas:
                print(f"\n📊 PIPELINE V1 - {esquema.upper()}:")
                data_esc = pipeline_2021_v1[pipeline_2021_v1['esquema'] == esquema].copy()
                
                if len(data_esc) == 0:
                    print(f"   ❌ No hay datos para {esquema}")
                    continue
                    
                # Totales
                total_mr = data_esc['mr'].sum()
                total_rp = data_esc['rp'].sum() 
                total = data_esc['escanos'].sum()
                
                print(f"   Total: {total} ({total_mr} MR + {total_rp} RP)")
                
                # Top partidos
                top_partidos = data_esc.nlargest(5, 'escanos')[['partido', 'escanos', 'mr', 'rp']]
                print(f"   Top 5 partidos:")
                for _, row in top_partidos.iterrows():
                    print(f"     {row['partido']:<8}: {row['escanos']:<3} total ({row['mr']:<3} MR + {row['rp']:<3} RP)")

if __name__ == "__main__":
    investigar_fuentes()

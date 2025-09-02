#!/usr/bin/env python3
"""
Análisis de diferencias entre resumen oficial y pipeline v2
"""

import pandas as pd
import numpy as np

def main():
    print("🔍 ANÁLISIS DE DIFERENCIAS - PIPELINE VS RESUMEN OFICIAL")
    print("=" * 60)
    
    # Cargar datos
    pipeline_v2 = pd.read_csv('resultados_pipeline_v2.csv')
    resumen_oficial = pd.read_parquet('data/resumen-modelos-votos-escanos-diputados.parquet')
    
    print(f"📊 Pipeline v2: {len(pipeline_v2)} registros")
    print(f"📊 Resumen oficial: {len(resumen_oficial)} registros")
    print()
    
    # Verificar columnas disponibles
    print("🏷️ COLUMNAS DISPONIBLES:")
    print("Pipeline v2:", list(pipeline_v2.columns))
    print("Resumen oficial:", list(resumen_oficial.columns))
    print()
    
    # Análisis por año
    for anio in [2018, 2021, 2024]:
        print(f"📅 ANÁLISIS {anio}")
        print("-" * 30)
        
        # Datos del pipeline
        pipeline_anio = pipeline_v2[pipeline_v2['anio'] == anio]
        
        if anio in resumen_oficial['anio'].values:
            # Datos del resumen oficial
            resumen_anio = resumen_oficial[resumen_oficial['anio'] == anio]
            
            print(f"Pipeline {anio}: {len(pipeline_anio)} registros")
            print(f"Resumen {anio}: {len(resumen_anio)} registros")
            
            # Verificar totales por escenario
            for escenario in ['Vigente', 'Plan A', 'Plan C']:
                if escenario in ['Plan A', 'Plan C'] and anio == 2021:
                    # Solo analizar 2021 para estos escenarios
                    print(f"\n🎯 {escenario} - {anio}:")
                    
                    pipeline_esc = pipeline_anio[pipeline_anio['escenario'] == escenario]
                    
                    if len(pipeline_esc) > 0:
                        total_dip = pipeline_esc['dip_total'].sum()
                        total_sen = pipeline_esc['sen_total'].sum()
                        
                        print(f"  Pipeline: {total_dip} diputados, {total_sen} senadores")
                        
                        # Totales esperados
                        if escenario == 'Vigente':
                            expected_dip, expected_sen = 500, 128
                        else:  # Plan A o Plan C
                            expected_dip, expected_sen = 300, 96
                            
                        print(f"  Esperado: {expected_dip} diputados, {expected_sen} senadores")
                        
                        if total_dip != expected_dip or total_sen != expected_sen:
                            print(f"  ❌ PROBLEMA: Totales no cuadran")
                        else:
                            print(f"  ✅ Totales correctos")
                
                elif escenario == 'Vigente':
                    # Analizar vigente para todos los años
                    print(f"\n🎯 {escenario} - {anio}:")
                    
                    pipeline_esc = pipeline_anio[pipeline_anio['escenario'] == escenario]
                    
                    if len(pipeline_esc) > 0:
                        total_dip = pipeline_esc['dip_total'].sum()
                        total_sen = pipeline_esc['sen_total'].sum()
                        
                        print(f"  Pipeline: {total_dip} diputados, {total_sen} senadores")
                        print(f"  Esperado: 500 diputados, 128 senadores")
                        
                        if total_dip != 500 or total_sen != 128:
                            print(f"  ❌ PROBLEMA: Totales no cuadran")
                        else:
                            print(f"  ✅ Totales correctos")
                        
                        # Mostrar distribución por partido
                        print("  📋 Distribución por partido:")
                        for _, row in pipeline_esc.iterrows():
                            if row['dip_total'] > 0 or row['sen_total'] > 0:
                                print(f"    {row['partido']}: {row['dip_total']} dip, {row['sen_total']} sen")
        else:
            print(f"⚠️ No hay datos en resumen oficial para {anio}")
        
        print()

if __name__ == "__main__":
    main()

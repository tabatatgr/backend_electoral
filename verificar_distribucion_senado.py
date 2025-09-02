#!/usr/bin/env python3
"""
Verificar distribución específica de senadores por partido
"""

import pandas as pd

def verificar_distribucion_senado():
    print("🏛️ VERIFICACIÓN DISTRIBUCIÓN SENADO POR PARTIDO")
    print("=" * 60)
    
    # Cargar datos
    pipeline_v2 = pd.read_csv('resultados_pipeline_v2.csv')
    
    # Análisis por año
    for anio in [2018, 2024]:
        print(f"\n📅 AÑO {anio}")
        print("-" * 40)
        
        data_anio = pipeline_v2[pipeline_v2['anio'] == anio]
        
        for escenario in ['Vigente', 'Plan A', 'Plan C']:
            data_esc = data_anio[data_anio['escenario'] == escenario]
            
            if len(data_esc) == 0:
                continue
            
            total_sen = data_esc['sen_total'].sum()
            
            # Escaños esperados
            if escenario == 'Vigente':
                esperado = 128
            elif escenario == 'Plan A':
                esperado = 96
            elif escenario == 'Plan C':
                esperado = 64
            
            print(f"\n🎯 {escenario} - Total: {total_sen}/{esperado}")
            
            # Mostrar distribución detallada
            print(f"   Distribución por partido:")
            partidos_con_senadores = data_esc[data_esc['sen_total'] > 0].sort_values('sen_total', ascending=False)
            
            for _, row in partidos_con_senadores.iterrows():
                mr = row['sen_mr']
                pm = row['sen_pm'] 
                rp = row['sen_rp']
                total = row['sen_total']
                votos = row['sen_votos']
                
                print(f"     {row['partido']:<8}: {total:>2} sen ({mr} MR + {pm} PM + {rp} RP) | {votos:>9,} votos")
            
            # Verificar si hay partidos sin senadores pero con votos
            partidos_sin_senadores = data_esc[(data_esc['sen_total'] == 0) & (data_esc['sen_votos'] > 0)]
            if len(partidos_sin_senadores) > 0:
                print(f"   ⚠️  Partidos con votos pero sin senadores:")
                for _, row in partidos_sin_senadores.iterrows():
                    print(f"     {row['partido']:<8}: 0 sen | {row['sen_votos']:>9,} votos")
    
    print(f"\n🔍 COMPARACIÓN ENTRE ESCENARIOS (mismo año)")
    print("-" * 50)
    
    # Comparar distribuciones entre escenarios
    for anio in [2018, 2024]:
        print(f"\n📊 {anio} - Comparación por partido:")
        data_anio = pipeline_v2[pipeline_v2['anio'] == anio]
        
        # Obtener todos los partidos
        partidos = sorted(data_anio['partido'].unique())
        
        print(f"{'Partido':<8} {'Vigente':<8} {'Plan A':<8} {'Plan C':<8}")
        print("-" * 40)
        
        for partido in partidos:
            vigente = data_anio[(data_anio['escenario'] == 'Vigente') & (data_anio['partido'] == partido)]['sen_total'].iloc[0] if len(data_anio[(data_anio['escenario'] == 'Vigente') & (data_anio['partido'] == partido)]) > 0 else 0
            plan_a = data_anio[(data_anio['escenario'] == 'Plan A') & (data_anio['partido'] == partido)]['sen_total'].iloc[0] if len(data_anio[(data_anio['escenario'] == 'Plan A') & (data_anio['partido'] == partido)]) > 0 else 0
            plan_c = data_anio[(data_anio['escenario'] == 'Plan C') & (data_anio['partido'] == partido)]['sen_total'].iloc[0] if len(data_anio[(data_anio['escenario'] == 'Plan C') & (data_anio['partido'] == partido)]) > 0 else 0
            
            if vigente > 0 or plan_a > 0 or plan_c > 0:
                print(f"{partido:<8} {vigente:<8} {plan_a:<8} {plan_c:<8}")

if __name__ == "__main__":
    verificar_distribucion_senado()

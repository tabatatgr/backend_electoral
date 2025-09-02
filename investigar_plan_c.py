#!/usr/bin/env python3
"""
Investigación específica de Plan C - Mayoría Relativa Pura
Analizar por qué hay variaciones excesivas
"""

import pandas as pd

def investigar_plan_c():
    print("🔍 INVESTIGACIÓN PLAN C - MAYORÍA RELATIVA PURA")
    print("=" * 60)
    
    # Cargar pipeline v2
    pipeline_v2 = pd.read_csv('resultados_pipeline_v2.csv')
    
    # Filtrar solo Plan C
    plan_c_data = pipeline_v2[pipeline_v2['escenario'] == 'Plan C'].copy()
    
    print(f"📊 Registros Plan C: {len(plan_c_data)}")
    print()
    
    # Analizar por año
    for anio in [2018, 2021, 2024]:
        print(f"📅 PLAN C - AÑO {anio}")
        print("-" * 40)
        
        data_anio = plan_c_data[plan_c_data['anio'] == anio]
        
        if len(data_anio) == 0:
            print(f"   ❌ No hay datos para {anio}")
            continue
        
        # Verificar totales
        total_mr = data_anio['dip_mr'].sum()
        total_rp = data_anio['dip_rp'].sum()
        total_dip = data_anio['dip_total'].sum()
        
        print(f"   📊 TOTALES:")
        print(f"      MR: {total_mr} (debe ser 300)")
        print(f"      RP: {total_rp} (debe ser 0)")
        print(f"      Total: {total_dip} (debe ser 300)")
        
        # Verificar si es correcto
        mr_correcto = total_mr == 300
        rp_correcto = total_rp == 0
        total_correcto = total_dip == 300
        
        print(f"   ✅ MR correcto: {mr_correcto}")
        print(f"   ✅ RP correcto: {rp_correcto}")
        print(f"   ✅ Total correcto: {total_correcto}")
        
        if not (mr_correcto and rp_correcto and total_correcto):
            print(f"   ❌ PROBLEMA: Plan C no es MR puro")
        
        print()
        
        # Mostrar distribución por partido
        print(f"   📋 DISTRIBUCIÓN POR PARTIDO:")
        print(f"      {'Partido':<8} {'MR':<4} {'RP':<4} {'Total':<5} {'Votos':<10}")
        print(f"      {'-'*8} {'-'*4} {'-'*4} {'-'*5} {'-'*10}")
        
        # Ordenar por total de diputados
        data_sorted = data_anio.sort_values('dip_total', ascending=False)
        
        for _, row in data_sorted.iterrows():
            if row['dip_total'] > 0:  # Solo mostrar partidos con diputados
                partido = str(row['partido'])[:8]
                mr = int(row['dip_mr'])
                rp = int(row['dip_rp'])
                total = int(row['dip_total'])
                votos = int(row['dip_votos'])
                
                print(f"      {partido:<8} {mr:<4} {rp:<4} {total:<5} {votos:<10,}")
                
                # Verificar consistencia
                if rp > 0:
                    print(f"         ⚠️  PROBLEMA: Tiene {rp} RP (debería ser 0)")
                if mr != total:
                    print(f"         ⚠️  PROBLEMA: MR({mr}) ≠ Total({total})")
        
        print()
        
        # Estadísticas adicionales
        partidos_con_rp = len(data_anio[data_anio['dip_rp'] > 0])
        partidos_con_mr = len(data_anio[data_anio['dip_mr'] > 0])
        partidos_totales = len(data_anio[data_anio['dip_total'] > 0])
        
        print(f"   📈 ESTADÍSTICAS:")
        print(f"      Partidos con MR: {partidos_con_mr}")
        print(f"      Partidos con RP: {partidos_con_rp} (debería ser 0)")
        print(f"      Partidos con diputados: {partidos_totales}")
        
        # Verificar votos vs escaños
        total_votos = data_anio['dip_votos'].sum()
        print(f"      Total votos: {total_votos:,}")
        
        # Top 3 partidos por votos vs escaños
        print(f"\n   🏆 TOP 3 PARTIDOS (votos vs escaños):")
        top_votos = data_anio.nlargest(3, 'dip_votos')[['partido', 'dip_votos', 'dip_total']]
        for i, (_, row) in enumerate(top_votos.iterrows(), 1):
            pct_votos = (row['dip_votos'] / total_votos * 100) if total_votos > 0 else 0
            pct_escanos = (row['dip_total'] / 300 * 100) if row['dip_total'] > 0 else 0
            print(f"      {i}. {row['partido']}: {pct_votos:.1f}% votos → {row['dip_total']} escaños ({pct_escanos:.1f}%)")
        
        print("\n" + "="*50)

if __name__ == "__main__":
    investigar_plan_c()

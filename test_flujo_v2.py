# ============================================================
# test_flujo_v2.py - VERSIÓN MEJORADA
# ------------------------------------------------------------
# Pipeline de validación completo usando procesadores mejorados
# ============================================================

import pandas as pd
import os
from engine.procesar_diputados_v2 import procesar_diputados_v2
from engine.procesar_senadores_v2 import procesar_senadores_v2
from engine.recomposicion import parties_for

def ejecutar_pipeline_v2():
    """
    Ejecuta el pipeline completo con la versión mejorada del procesador de diputados
    """
    print("🚀 INICIANDO PIPELINE ELECTORAL V2 (VERSIÓN MEJORADA)")
    print("="*80)
    
    # Configuración de archivos
    archivos_config = {
        2018: {
            'diputados_parquet': 'data/computos_diputados_2018.parquet',
            'senado_parquet': 'data/computos_senado_2018.parquet',
            'siglado_diputados': 'data/siglado-diputados-2018.csv',
            'siglado_senado': 'data/siglado_senado_2018_corregido.csv'
        },
        2021: {
            'diputados_parquet': 'data/computos_diputados_2021.parquet',
            'senado_parquet': None,  # No hay datos de senado para 2021
            'siglado_diputados': 'data/siglado-diputados-2021.csv',
            'siglado_senado': None
        },
        2024: {
            'diputados_parquet': 'data/computos_diputados_2024.parquet',
            'senado_parquet': 'data/computos_senado_2024.parquet',
            'siglado_diputados': 'data/siglado-diputados-2024.csv',
            'siglado_senado': 'data/siglado-senado-2024.csv'
        }
    }
    
    # Escenarios electorales (PARÁMETROS CORRECTOS del test_flujo original)
    escenarios = [
        {
            'nombre': 'Vigente',
            'descripcion': 'Sistema electoral actual',
            'diputados': {'sistema': 'mixto', 'mr_seats': 300, 'rp_seats': 200, 'max_seats': 500},
            'senado': {'sistema': 'mixto', 'mr_seats': 96, 'rp_seats': 32, 'max_seats': 128}
        },
        {
            'nombre': 'Plan A',
            'descripcion': 'Representación proporcional pura',
            'diputados': {'sistema': 'rp', 'mr_seats': 0, 'rp_seats': 300, 'max_seats': 300},
            'senado': {'sistema': 'rp', 'mr_seats': 0, 'rp_seats': 96, 'max_seats': 96}
        },
        {
            'nombre': 'Plan C',
            'descripcion': 'Sistema de mayoría relativa puro',
            'diputados': {'sistema': 'mr', 'mr_seats': 300, 'rp_seats': 0, 'max_seats': 300},
            'senado': {'sistema': 'mr', 'mr_seats': 64, 'rp_seats': 0, 'max_seats': 64}
        }
    ]
    
    resultados_completos = []
    
    for anio in [2018, 2021, 2024]:
        print(f"\n📅 PROCESANDO AÑO {anio}")
        print("-" * 60)
        
        config = archivos_config[anio]
        partidos = parties_for(anio)
        
        for escenario in escenarios:
            print(f"\n🔄 Ejecutando escenario: {escenario['nombre']} - {escenario['descripcion']}")
            
            try:
                # === DIPUTADOS (VERSIÓN MEJORADA) ===
                print(f"   📊 Procesando diputados con versión mejorada...")
                dip_config = escenario['diputados']
                
                resultado_dip = procesar_diputados_v2(
                    path_parquet=config['diputados_parquet'],
                    partidos_base=partidos,
                    anio=anio,
                    path_siglado=config['siglado_diputados'],
                    sistema=dip_config['sistema'],
                    mr_seats=dip_config['mr_seats'],
                    rp_seats=dip_config['rp_seats'],
                    max_seats=dip_config['max_seats'],
                    seed=42,  # Para reproducibilidad
                    print_debug=False  # Cambiar a True para ver detalles
                )
                
                if not resultado_dip:
                    print(f"   ❌ Error procesando diputados {anio} - {escenario['nombre']}")
                    continue
                
                # === SENADO ===
                print(f"   🏛️  Procesando senado...")
                sen_config = escenario['senado']
                
                # Verificar si hay datos de senado para este año
                if config['senado_parquet'] is not None:
                    resultado_sen = procesar_senadores_v2(
                        path_parquet=config['senado_parquet'],
                        anio=anio,
                        path_siglado=config['siglado_senado'],
                        partidos_base=partidos,
                        max_seats=sen_config['max_seats'],
                        umbral=0.03,
                        sistema=sen_config['sistema'],
                        mr_seats=sen_config['mr_seats'],
                        rp_seats=sen_config['rp_seats']
                    )
                else:
                    # Año sin elección de senado (ej: 2021)
                    print(f"   ⚠️  No hay datos de senado para {anio}")
                    resultado_sen = {
                        'mr': {},
                        'rp': {},
                        'tot': {},
                        'votos': {},
                        'ok': {}
                    }
                
                if not resultado_sen:
                    print(f"   ❌ Error procesando senado {anio} - {escenario['nombre']}")
                    continue
                
                # === CONSOLIDAR RESULTADOS ===
                print(f"   ✅ Consolidando resultados...")
                
                for partido in partidos:
                    fila = {
                        'anio': anio,
                        'escenario': escenario['nombre'],
                        'partido': partido,
                        'dip_mr': resultado_dip['mr'].get(partido, 0),
                        'dip_rp': resultado_dip['rp'].get(partido, 0),
                        'dip_total': resultado_dip['tot'].get(partido, 0),
                        'sen_mr': resultado_sen['mr'].get(partido, 0),
                        'sen_pm': resultado_sen.get('pm', {}).get(partido, 0),
                        'sen_rp': resultado_sen['rp'].get(partido, 0),
                        'sen_total': resultado_sen['tot'].get(partido, 0),
                        'dip_votos': resultado_dip['votos'].get(partido, 0),
                        'sen_votos': resultado_sen['votos'].get(partido, 0),
                        'dip_ok_3pct': resultado_dip['ok'].get(partido, False),
                        'sen_ok_3pct': resultado_sen['ok'].get(partido, False)
                    }
                    resultados_completos.append(fila)
                
                # Mostrar resumen por escenario
                total_dip = sum(resultado_dip['tot'].values())
                total_sen = sum(resultado_sen['tot'].values())
                partidos_con_escanos = len([p for p in partidos if resultado_dip['tot'].get(p, 0) > 0 or resultado_sen['tot'].get(p, 0) > 0])
                
                print(f"   📈 Resumen: {total_dip} diputados, {total_sen} senadores, {partidos_con_escanos} partidos con representación")
                
                # Mostrar top 3 partidos
                top_dip = sorted([(p, resultado_dip['tot'][p]) for p in partidos], key=lambda x: x[1], reverse=True)[:3]
                print(f"   🏆 Top 3 diputados: {', '.join([f'{p}:{v}' for p, v in top_dip])}")
                
            except Exception as e:
                print(f"   ❌ Error en escenario {escenario['nombre']}: {e}")
                import traceback
                traceback.print_exc()
                continue
    
    # === EXPORTAR RESULTADOS ===
    if resultados_completos:
        print(f"\n💾 EXPORTANDO RESULTADOS...")
        df_resultados = pd.DataFrame(resultados_completos)
        
        # Ordenar por año, escenario, y total de escaños (diputados + senado)
        df_resultados['total_escanos'] = df_resultados['dip_total'] + df_resultados['sen_total']
        df_resultados = df_resultados.sort_values(['anio', 'escenario', 'total_escanos'], ascending=[True, True, False])
        
        # Guardar CSV
        output_file = 'resultados_pipeline_v2.csv'
        df_resultados.to_csv(output_file, index=False)
        print(f"   ✅ Resultados guardados en: {output_file}")
        
        # Mostrar estadísticas generales
        print(f"\n📊 ESTADÍSTICAS GENERALES:")
        print(f"   📝 Total de registros: {len(df_resultados)}")
        print(f"   🗳️  Años procesados: {sorted(df_resultados['anio'].unique())}")
        print(f"   🎯 Escenarios: {', '.join(df_resultados['escenario'].unique())}")
        print(f"   🏛️  Partidos únicos: {len(df_resultados['partido'].unique())}")
        
        # Resumen por escenario
        print(f"\n📈 RESUMEN POR ESCENARIO:")
        for escenario in df_resultados['escenario'].unique():
            esc_data = df_resultados[df_resultados['escenario'] == escenario]
            total_dip_2024 = esc_data[(esc_data['anio'] == 2024)]['dip_total'].sum()
            total_sen_2024 = esc_data[(esc_data['anio'] == 2024)]['sen_total'].sum()
            print(f"   {escenario:12} - 2024: {total_dip_2024:3d} dip, {total_sen_2024:3d} sen")
        
        # Comparación Plan A vs Vigente (ejemplo de mejora)
        print(f"\n🔍 COMPARACIÓN PLAN A vs VIGENTE (2024):")
        for plan in ['Vigente', 'Plan A']:
            plan_data = df_resultados[(df_resultados['anio'] == 2024) & (df_resultados['escenario'] == plan)]
            if len(plan_data) > 0:
                # Top 3 partidos
                top_3 = plan_data.nlargest(3, 'total_escanos')[['partido', 'dip_total', 'sen_total', 'total_escanos']]
                print(f"   {plan:8}:")
                for _, row in top_3.iterrows():
                    print(f"     {row['partido']:8}: {row['dip_total']:3d} dip + {row['sen_total']:3d} sen = {row['total_escanos']:3d} total")
        
        return df_resultados
    else:
        print("❌ No se generaron resultados")
        return None

def comparar_versiones(anio=2024, escenario='Plan A'):
    """
    Compara específicamente la versión original vs mejorada para un caso
    """
    print(f"\n🔬 COMPARACIÓN DETALLADA: {escenario} {anio}")
    print("="*60)
    
    from engine.procesar_diputados import procesar_diputados_parquet as procesar_v1
    
    # Configurar archivos
    if anio == 2024:
        path_parquet = 'data/computos_diputados_2024.parquet'
        path_siglado = 'data/siglado-diputados-2024.csv'
    else:
        path_parquet = 'data/computos_diputados_2018.parquet'
        path_siglado = 'data/siglado-diputados-2018.csv'
    
    partidos = parties_for(anio)
    
    # Configurar parámetros según escenario (PARÁMETROS CORRECTOS)
    if escenario == 'Plan A':
        params = {'sistema': 'rp', 'mr_seats': 0, 'rp_seats': 300, 'max_seats': 300}
    elif escenario == 'Vigente':
        params = {'sistema': 'mixto', 'mr_seats': 300, 'rp_seats': 200, 'max_seats': 500}
    else:  # Plan C
        params = {'sistema': 'mr', 'mr_seats': 300, 'rp_seats': 0, 'max_seats': 300}
    
    try:
        # Versión original
        print("🔄 Ejecutando versión original...")
        resultado_v1 = procesar_v1(
            path_parquet=path_parquet,
            partidos_base=partidos,
            anio=anio,
            path_siglado=path_siglado,
            **params
        )
        
        # Versión mejorada
        print("🔄 Ejecutando versión mejorada...")
        resultado_v2 = procesar_diputados_v2(
            path_parquet=path_parquet,
            partidos_base=partidos,
            anio=anio,
            path_siglado=path_siglado,
            seed=42,
            print_debug=True,
            **params
        )
        
        # Comparar resultados
        print(f"\n📊 COMPARACIÓN RESULTADOS:")
        print(f"{'Partido':<10} {'V1_MR':<6} {'V2_MR':<6} {'V1_RP':<6} {'V2_RP':<6} {'V1_TOT':<7} {'V2_TOT':<7} {'Diff':<6}")
        print("-" * 75)
        
        diferencias = []
        for partido in partidos:
            v1_mr = resultado_v1['mr'].get(partido, 0)
            v2_mr = resultado_v2['mr'].get(partido, 0)
            v1_rp = resultado_v1['rp'].get(partido, 0)
            v2_rp = resultado_v2['rp'].get(partido, 0)
            v1_tot = resultado_v1['tot'].get(partido, 0)
            v2_tot = resultado_v2['tot'].get(partido, 0)
            
            diff = v2_tot - v1_tot
            if abs(diff) > 0 or v1_tot > 0 or v2_tot > 0:
                print(f"{partido:<10} {v1_mr:<6} {v2_mr:<6} {v1_rp:<6} {v2_rp:<6} {v1_tot:<7} {v2_tot:<7} {diff:>+4}")
                if abs(diff) > 0:
                    diferencias.append((partido, diff))
        
        print("-" * 75)
        total_v1 = sum(resultado_v1['tot'].values())
        total_v2 = sum(resultado_v2['tot'].values())
        print(f"{'TOTAL':<10} {'':<6} {'':<6} {'':<6} {'':<6} {total_v1:<7} {total_v2:<7} {total_v2-total_v1:>+4}")
        
        if diferencias:
            print(f"\n⚠️  Se encontraron {len(diferencias)} diferencias:")
            for partido, diff in diferencias:
                print(f"   {partido}: {diff:+d} escaños")
        else:
            print(f"\n✅ Los resultados son idénticos")
        
        # Análisis de validez constitucional
        if escenario == 'Plan A':
            print(f"\n🏛️  VALIDACIÓN CONSTITUCIONAL PLAN A:")
            v2_mr_total = sum(resultado_v2['mr'].values())
            v2_rp_total = sum(resultado_v2['rp'].values())
            total_esperado = 300
            print(f"   MR asignados: {v2_mr_total} (debe ser 0)")
            print(f"   RP asignados: {v2_rp_total} (debe ser 300)")
            print(f"   Total: {v2_mr_total + v2_rp_total} (debe ser 300)")
            print(f"   ✅ Cumple Plan A: {v2_mr_total == 0 and v2_rp_total == 300}")
        elif escenario == 'Plan C':
            print(f"\n🏛️  VALIDACIÓN CONSTITUCIONAL PLAN C:")
            v2_mr_total = sum(resultado_v2['mr'].values())
            v2_rp_total = sum(resultado_v2['rp'].values())
            total_esperado = 300
            print(f"   MR asignados: {v2_mr_total} (debe ser 300)")
            print(f"   RP asignados: {v2_rp_total} (debe ser 0)")
            print(f"   Total: {v2_mr_total + v2_rp_total} (debe ser 300)")
            print(f"   ✅ Cumple Plan C: {v2_mr_total == 300 and v2_rp_total == 0}")
        
        return resultado_v1, resultado_v2
        
    except Exception as e:
        print(f"❌ Error en comparación: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    print("🚀 Iniciando pipeline electoral mejorado...")
    
    # Ejecutar pipeline completo
    resultados = ejecutar_pipeline_v2()
    
    # Comparación específica Plan A 2024
    if resultados is not None:
        print(f"\n" + "="*80)
        comparar_versiones(anio=2024, escenario='Plan A')
    
    print(f"\n🎯 Pipeline completado. Revisa resultados_pipeline_v2.csv para el análisis completo.")

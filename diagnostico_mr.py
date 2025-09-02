#!/usr/bin/env python3
"""
Diagnóstico específico de Mayoría Relativa
¿Qué está mal en el cálculo de MR?
"""

import pandas as pd

def diagnostico_mayoria_relativa():
    print("🔍 DIAGNÓSTICO: MAYORÍA RELATIVA")
    print("=" * 50)
    
    # Cargar datos de un ejemplo específico
    try:
        # Usar datos raw de 2024 como ejemplo
        computos = pd.read_parquet('data/computos_diputados_2024.parquet')
        print(f"✅ Datos raw cargados: {len(computos)} distritos")
        print(f"   Columnas: {list(computos.columns)}")
        print()
        
        # Mostrar algunos distritos de ejemplo
        print("📊 EJEMPLO: PRIMEROS 5 DISTRITOS")
        print("-" * 40)
        
        # Seleccionar columnas de partidos principales
        partidos_cols = ['MORENA', 'PAN', 'PRI', 'MC', 'PVEM', 'PT']
        sample_districts = computos.head(5)
        
        for idx, row in sample_districts.iterrows():
            entidad = row.get('ENTIDAD', 'Unknown')
            distrito = row.get('DISTRITO', idx)
            
            print(f"\n🏛️  {entidad} - Distrito {distrito}")
            
            # Mostrar votos por partido
            votos_distrito = {}
            for partido in partidos_cols:
                if partido in row:
                    votos = row[partido]
                    if pd.notna(votos) and votos > 0:
                        votos_distrito[partido] = int(votos)
            
            if votos_distrito:
                # Encontrar ganador
                ganador = max(votos_distrito, key=votos_distrito.get)
                total_votos = sum(votos_distrito.values())
                
                print(f"   Ganador: {ganador} ({votos_distrito[ganador]:,} votos)")
                print(f"   Total votos: {total_votos:,}")
                print(f"   Distribución:")
                
                for partido, votos in sorted(votos_distrito.items(), key=lambda x: x[1], reverse=True):
                    pct = (votos / total_votos * 100) if total_votos > 0 else 0
                    es_ganador = "👑" if partido == ganador else "  "
                    print(f"     {es_ganador} {partido}: {votos:,} ({pct:.1f}%)")
        
        print("\n" + "="*50)
        
        # Análisis agregado
        print("\n🎯 ANÁLISIS AGREGADO - TODOS LOS DISTRITOS")
        print("-" * 50)
        
        # Calcular ganadores por distrito
        ganadores = {}
        total_distritos = len(computos)
        
        for idx, row in computos.iterrows():
            votos_distrito = {}
            for partido in partidos_cols:
                if partido in row:
                    votos = row[partido]
                    if pd.notna(votos) and votos > 0:
                        votos_distrito[partido] = int(votos)
            
            if votos_distrito:
                ganador = max(votos_distrito, key=votos_distrito.get)
                ganadores[ganador] = ganadores.get(ganador, 0) + 1
        
        print(f"📊 DISTRITOS GANADOS (de {total_distritos} total):")
        for partido, distritos in sorted(ganadores.items(), key=lambda x: x[1], reverse=True):
            pct = (distritos / total_distritos * 100) if total_distritos > 0 else 0
            print(f"   {partido}: {distritos} distritos ({pct:.1f}%)")
        
        # Calcular votos totales también
        print(f"\n📊 VOTOS TOTALES NACIONALES:")
        votos_nacionales = {}
        for partido in partidos_cols:
            if partido in computos.columns:
                total = computos[partido].sum()
                if pd.notna(total) and total > 0:
                    votos_nacionales[partido] = int(total)
        
        total_votos_nac = sum(votos_nacionales.values())
        for partido, votos in sorted(votos_nacionales.items(), key=lambda x: x[1], reverse=True):
            pct = (votos / total_votos_nac * 100) if total_votos_nac > 0 else 0
            distritos = ganadores.get(partido, 0)
            eficiencia = (distritos / total_distritos * 100) - pct  # Diferencia entre % distritos y % votos
            
            print(f"   {partido}: {votos:,} votos ({pct:.1f}%) → {distritos} distritos | Eficiencia: {eficiencia:+.1f}pp")
        
        # Diagnostico
        print(f"\n🔍 DIAGNÓSTICO:")
        print("-" * 30)
        morena_votos_pct = (votos_nacionales.get('MORENA', 0) / total_votos_nac * 100) if total_votos_nac > 0 else 0
        morena_distritos_pct = (ganadores.get('MORENA', 0) / total_distritos * 100) if total_distritos > 0 else 0
        
        print(f"MORENA:")
        print(f"  Votos: {morena_votos_pct:.1f}% nacional")
        print(f"  Distritos: {morena_distritos_pct:.1f}% distritos")
        print(f"  Ventaja: {morena_distritos_pct - morena_votos_pct:+.1f} puntos porcentuales")
        
        if morena_distritos_pct - morena_votos_pct > 30:
            print(f"  ⚠️  PROBLEMA: Ventaja excesiva en distritos vs votos")
        elif morena_distritos_pct - morena_votos_pct > 15:
            print(f"  ⚠️  Ventaja significativa pero puede ser normal en MR")
        else:
            print(f"  ✅ Distribución razonable")
            
    except Exception as e:
        print(f"❌ Error en diagnóstico: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    diagnostico_mayoria_relativa()

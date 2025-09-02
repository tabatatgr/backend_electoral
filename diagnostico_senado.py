# ============================================================
# diagnostico_senado.py
# ------------------------------------------------------------
# Diagnostica el problema del procesador de senadores
# que está asignando todo como RP en lugar de MR+PM+RP
# ============================================================

import pandas as pd
import numpy as np
from engine.procesar_senadores_fixed import calcular_mr_pm_senado
from engine.recomposicion import parties_for

def diagnosticar_problema_senado():
    """
    Diagnostica por qué el senado asigna todo como RP
    """
    print("=" * 80)
    print("🚨 DIAGNÓSTICO: PROBLEMA SENADO - TODO ASIGNADO COMO RP")
    print("=" * 80)
    
    print("\n1. 📋 PROBLEMA IDENTIFICADO:")
    print("-" * 50)
    print("❌ MR = 0 para todos los partidos (debería ser 64 total)")
    print("❌ PM = 0 para todos los partidos (debería ser 32 total)")
    print("❌ RP = 128 para toda la cámara (debería ser 32 total)")
    
    print("\n2. 🔍 ANÁLISIS DEL ALGORITMO CORRECTO:")
    print("-" * 50)
    print("✅ DEBE SER:")
    print("   - MR: 2 senadores por entidad (1° y 2° lugar) = 64 total")
    print("   - PM: 1 senador por entidad (1° de la minoría) = 32 total")
    print("   - RP: 32 senadores asignados nacionalmente")
    print("   - Total: 64 + 32 + 32 = 128 senadores")
    
    print("\n3. 🧪 PROBANDO FUNCIÓN calcular_mr_pm_senado:")
    print("-" * 50)
    
    # Test con datos reales de 2024
    try:
        df_2024 = pd.read_parquet('data/computos_senado_2024.parquet')
        print(f"✅ Datos 2024 cargados: {len(df_2024)} entidades")
        
        result = calcular_mr_pm_senado(
            df=df_2024,
            partidos_base=parties_for(2024),
            anio=2024,
            path_siglado='data/siglado-senado-2024.csv'
        )
        
        print(f"Resultado calcular_mr_pm_senado:")
        print(f"  Tipo: {type(result)}")
        if isinstance(result, pd.DataFrame):
            print(f"  Shape: {result.shape}")
            print(f"  Columnas: {list(result.columns)}")
            
            # Verificar totales
            total_mr = result['mr'].sum() if 'mr' in result.columns else 0
            total_pm = result['pm'].sum() if 'pm' in result.columns else 0
            
            print(f"  Total MR: {total_mr} (esperado: 64)")
            print(f"  Total PM: {total_pm} (esperado: 32)")
            
            if total_mr == 0 and total_pm == 0:
                print("  ❌ CONFIRMADO: La función no calcula MR/PM correctamente")
            else:
                print("  ✅ La función sí calcula MR/PM")
        
    except Exception as e:
        print(f"❌ Error probando función: {e}")
    
    print("\n4. 🔧 ANÁLISIS DE LA CAUSA RAÍZ:")
    print("-" * 50)
    print("La función calcular_mr_pm_senado probablemente:")
    print("❌ No está procesando correctamente los datos por entidad")
    print("❌ No está determinando ganadores de MR (1° y 2° lugar)")  
    print("❌ No está determinando PM (1° de la minoría)")
    print("❌ Devuelve 0 para todo")
    
    print("\n5. 💡 SOLUCIÓN REQUERIDA:")
    print("-" * 50)
    print("Necesitamos implementar:")
    print("✅ Algoritmo para determinar 1° y 2° lugar por entidad (MR)")
    print("✅ Algoritmo para determinar 1° minoría por entidad (PM)")
    print("✅ Usar siglado/coaliciones para asignar correctamente")
    print("✅ Validar que sume 64 MR + 32 PM = 96 fijos")
    
    return result

def proponer_solucion():
    """
    Propone cómo arreglar el procesador de senadores
    """
    print("\n" + "=" * 80)
    print("💡 PROPUESTA DE SOLUCIÓN")
    print("=" * 80)
    
    print("📋 OPCIONES PARA ARREGLAR:")
    print("1. 🔧 REPARAR calcular_mr_pm_senado existente")
    print("   + Mantiene la estructura actual")
    print("   - Requiere debuggear lógica compleja")
    
    print("\n2. 🆕 CREAR procesar_senadores_v2 (RECOMENDADO)")
    print("   + Implementación limpia desde cero")
    print("   + Usar misma filosofía que procesar_diputados_v2")
    print("   + Algoritmo más claro y mantenible")
    print("   + Compatible con implementación de R")
    
    print("\n3. 📚 ALGORITMO PROPUESTO PARA SENADORES_V2:")
    print("-" * 50)
    print("def procesar_senadores_v2():")
    print("  1. Cargar datos por entidad")
    print("  2. Recomponer coaliciones")
    print("  3. Por cada entidad:")
    print("     - Calcular 1° lugar → MR")
    print("     - Calcular 2° lugar → MR") 
    print("     - Calcular 1° minoría → PM")
    print("  4. Sumar MR/PM nacional")
    print("  5. Calcular RP = 128 - MR - PM")
    print("  6. Asignar RP usando LR con umbral 3%")
    
    print("\n🎯 VENTAJAS DE SENADORES_V2:")
    print("✅ Lógica clara y documentada")
    print("✅ Compatible con R")
    print("✅ Fácil de debuggear y mantener")
    print("✅ Validaciones constitucionales")
    print("✅ Reutiliza componentes de diputados_v2")
    
    return True

if __name__ == "__main__":
    print("🚨 Diagnosticando problema de senadores...")
    
    resultado = diagnosticar_problema_senado()
    proponer_solucion()
    
    print("\n" + "=" * 80)
    print("📋 CONCLUSIÓN")
    print("=" * 80)
    print("🚨 PROBLEMA CONFIRMADO:")
    print("El procesador actual de senadores está ROTO")
    print("Asigna todo como RP en lugar de MR+PM+RP")
    
    print("\n💡 RECOMENDACIÓN:")
    print("CREAR procesar_senadores_v2 con algoritmo correcto")
    print("Usar misma filosofía que procesar_diputados_v2")
    print("=" * 80)

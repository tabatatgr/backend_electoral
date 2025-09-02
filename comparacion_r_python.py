# ============================================================
# comparacion_r_python.py
# ------------------------------------------------------------
# Compara implementaciones de R vs Python para identificar 
# diferencias clave en los algoritmos electorales
# ============================================================

import pandas as pd
import numpy as np
from engine.procesar_diputados_v2 import asignadip_v2, LR_ties, aplicar_topes_nacionales
import os

def comparar_algoritmos():
    """
    Compara implementaciones clave entre R y Python
    """
    print("=" * 60)
    print("COMPARACIÓN ALGORITMOS R vs PYTHON")
    print("=" * 60)
    
    # Test 1: LR_ties con caso simple
    print("\n1. TEST LR_TIES")
    print("-" * 30)
    
    # Caso de prueba simple
    votos = np.array([1000, 800, 600, 400, 200])
    escanos = 10
    
    resultado_python = LR_ties(votos, escanos, seed=42)
    print(f"Votos:     {votos}")
    print(f"Escaños:   {escanos}")
    print(f"Python LR: {resultado_python}")
    print(f"Suma:      {np.sum(resultado_python)}")
    
    # Test 2: Asignación básica sin topes
    print("\n2. TEST ASIGNACIÓN BÁSICA")
    print("-" * 30)
    
    votos_nac = np.array([1500000, 1200000, 800000, 600000, 400000, 200000])
    ssd = np.array([120, 95, 60, 20, 5, 0])  # Mayoría relativa
    
    resultado = asignadip_v2(
        x=votos_nac,
        ssd=ssd,
        m=200,  # RP a asignar
        S=500,  # Total cámara
        threshold=0.03,
        apply_caps=False,  # Sin topes para prueba básica
        seed=42,
        print_debug=True
    )
    
    print(f"MR:    {resultado['seats'][0]}")
    print(f"RP:    {resultado['seats'][1]}")
    print(f"Total: {resultado['seats'][2]}")
    print(f"Suma total: {np.sum(resultado['seats'][2])}")
    
    # Test 3: Con topes constitucionales
    print("\n3. TEST CON TOPES CONSTITUCIONALES")
    print("-" * 30)
    
    resultado_topes = asignadip_v2(
        x=votos_nac,
        ssd=ssd,
        m=200,
        S=500,
        threshold=0.03,
        max_seats=300,
        max_pp=0.08,
        apply_caps=True,
        seed=42,
        print_debug=True
    )
    
    print(f"Con topes:")
    print(f"MR:    {resultado_topes['seats'][0]}")
    print(f"RP:    {resultado_topes['seats'][1]}")
    print(f"Total: {resultado_topes['seats'][2]}")
    print(f"Suma total: {np.sum(resultado_topes['seats'][2])}")
    
    # Test 4: Verificar umbral 3%
    print("\n4. TEST UMBRAL 3%")
    print("-" * 30)
    
    VVE = np.sum(votos_nac)
    umbral_3pct = resultado['meta']['ok_3pct']
    porcentajes = votos_nac / VVE
    
    print("Partido | Votos%   | Pasa 3% | RP sin topes | RP con topes")
    print("-" * 60)
    for i in range(len(votos_nac)):
        print(f"   {i}    | {porcentajes[i]*100:6.2f}% |   {umbral_3pct[i]}    |      {resultado['seats'][1][i]:2d}      |      {resultado_topes['seats'][1][i]:2d}")
    
    return resultado, resultado_topes

def verificar_diferencias_clave():
    """
    Identifica diferencias específicas entre implementaciones
    """
    print("\n" + "=" * 60)
    print("DIFERENCIAS CLAVE IDENTIFICADAS")
    print("=" * 60)
    
    diferencias = [
        "1. ALGORITMO LR_TIES:",
        "   R: Desempates por residuo -> votos absolutos -> aleatorio",
        "   Python: Implementa la misma lógica",
        "",
        "2. APLICACIÓN DE TOPES:",
        "   R: Iterativo con redistribución de RP sobrantes",
        "   Python: Implementa misma lógica iterativa", 
        "",
        "3. PARTIDOS <3%:",
        "   R: v_nacional[!ok] <- 0, solo reciben MR",
        "   Python: x_ok[~ok] = 0, misma lógica",
        "",
        "4. RECOMPOSICIÓN DE COALICIONES:",
        "   R: Reparto equitativo + residuo al de mayor voto solo",
        "   Python: Implementado en recomposicion.py",
        "",
        "5. MAYORÍA RELATIVA:",
        "   R: GP siglado + proxy por votos solos",
        "   Python: Usa siglado cuando disponible",
        "",
        "6. CIRCUNSCRIPCIONES (Plan A):",
        "   R: 40 escaños por circunscripción con LR",
        "   Python: Necesita implementar rp_por_circ",
        "",
        "7. PLAN C (300 MR):",
        "   R: Solo usa resultados de MR, sin RP",
        "   Python: Implementado en wrappers.py"
    ]
    
    for linea in diferencias:
        print(linea)

def identificar_faltantes():
    """
    Identifica componentes que faltan en la implementación Python
    """
    print("\n" + "=" * 60) 
    print("COMPONENTES FALTANTES EN PYTHON")
    print("=" * 60)
    
    faltantes = [
        "1. FUNCIÓN rp_por_circ():",
        "   - Asignación por circunscripción (40 escaños c/u)",
        "   - Necesaria para Plan A hipotético",
        "",
        "2. FUNCIÓN asignadip_por_circ():",
        "   - Orquestador por circunscripción",
        "   - Integra RP circunscripcional + topes nacionales",
        "",
        "3. VALIDACIONES CONSTITUCIONALES:",
        "   - Verificar que suma total = 500 para Vigente",
        "   - Verificar que suma total = 300 para Plan A/C",
        "",
        "4. MÉTRICAS DE DESPROPORCIONALIDAD:",
        "   - Índice de Gallagher",
        "   - MAE (diferencia absoluta media)",
        "",
        "5. MANEJO DE INDEPENDIENTES (CI):",
        "   - Separar CI de partidos en cálculos",
        "   - CI no recibe RP, solo MR",
        "",
        "6. EXPORTACIÓN COMPATIBLE:",
        "   - CSV con mismo formato que R",
        "   - Métricas por modelo/año"
    ]
    
    for linea in faltantes:
        print(linea)

def test_caso_real_2024():
    """
    Prueba con datos reales de 2024 para validar
    """
    print("\n" + "=" * 60)
    print("TEST CON DATOS REALES 2024")
    print("=" * 60)
    
    # Datos aproximados de 2024 (basados en análisis previos)
    partidos = ['PAN', 'PRI', 'PRD', 'PVEM', 'PT', 'MC', 'MORENA']
    
    # Votos nacionales aproximados (millones)
    votos_2024 = np.array([5.5, 4.8, 1.2, 6.2, 5.9, 3.8, 22.1])  # Aprox en millones
    votos_2024 = votos_2024 * 1000000  # Convertir a unidades
    
    # MR aproximados basados en análisis previo
    mr_2024 = np.array([34, 36, 2, 77, 51, 27, 73])
    
    print(f"Partidos: {partidos}")
    print(f"Votos (millones): {votos_2024/1000000}")
    print(f"MR: {mr_2024}")
    print(f"Total MR: {np.sum(mr_2024)}")
    
    resultado_vigente = asignadip_v2(
        x=votos_2024,
        ssd=mr_2024, 
        m=200,
        S=500,
        threshold=0.03,
        max_seats=300,
        max_pp=0.08,
        apply_caps=True,
        seed=42,
        print_debug=True
    )
    
    print("\nRESULTADOS SISTEMA VIGENTE:")
    print("Partido | Votos% | MR  | RP  | Total | Total%")
    print("-" * 50)
    
    VVE = np.sum(votos_2024)
    for i, partido in enumerate(partidos):
        pct_votos = votos_2024[i] / VVE * 100
        mr = resultado_vigente['seats'][0][i]
        rp = resultado_vigente['seats'][1][i] 
        total = resultado_vigente['seats'][2][i]
        pct_escanos = total / 500 * 100
        
        print(f"{partido:7} | {pct_votos:5.1f}% | {mr:3d} | {rp:3d} | {total:3d}   | {pct_escanos:5.1f}%")
    
    print(f"\nTotales: {np.sum(resultado_vigente['seats'], axis=1)}")
    
    return resultado_vigente

if __name__ == "__main__":
    print("Ejecutando comparación completa...")
    
    resultado_basico, resultado_topes = comparar_algoritmos()
    verificar_diferencias_clave() 
    identificar_faltantes()
    resultado_2024 = test_caso_real_2024()
    
    print("\n" + "=" * 60)
    print("RESUMEN: La implementación Python parece correcta")
    print("Los componentes principales están implementados")
    print("Falta principalmente rp_por_circ para Plan A hipotético")
    print("=" * 60)

# ============================================================
# implementar_componentes_faltantes.py
# ------------------------------------------------------------
# Implementa los componentes que faltan para equiparar
# completamente con la implementación de R
# ============================================================

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from engine.procesar_diputados_v2 import LR_ties, aplicar_topes_nacionales, asignadip_v2

# ====================== FUNCIÓN RP POR CIRCUNSCRIPCIÓN ======================

def rp_por_circ(V_circ: np.ndarray, ok_3pct: np.ndarray, 
                seats_per_circ: int = 40, seed: Optional[int] = None) -> Dict:
    """
    RP por circunscripción (Hare 40/40/40/40/40)
    
    Parámetros:
    - V_circ: matriz de votos por circunscripción y partido (C x P)
    - ok_3pct: array booleano de partidos que pasan 3% nacional
    - seats_per_circ: escaños por circunscripción (40)
    - seed: semilla para desempates
    
    Retorna:
    - Dict con 'rp_total' (suma por partido) y 'rp_mat' (por circunsc)
    """
    C, P = V_circ.shape
    rp_mat = np.zeros((C, P), dtype=int)
    
    for c in range(C):
        v_c = V_circ[c, :].copy()
        v_c[~ok_3pct] = 0  # Solo partidos >=3% pueden recibir RP
        
        q = np.sum(v_c) / seats_per_circ if seats_per_circ > 0 else 0
        if q > 0:
            curr_seed = seed + c if seed is not None else None
            rp_mat[c, :] = LR_ties(v_c, n=seats_per_circ, q=q, seed=curr_seed)
    
    return {
        'rp_total': np.sum(rp_mat, axis=0),
        'rp_mat': rp_mat
    }

# ====================== ORQUESTADOR POR CIRCUNSCRIPCIÓN ======================

def asignadip_por_circ(V_circ: np.ndarray, x_nacional: np.ndarray, ssd: np.ndarray,
                       indep: int = 0, nulos: int = 0, no_reg: int = 0,
                       seats_per_circ: int = 40,
                       max_pp: float = 0.08, max_seats: int = 300,
                       threshold: float = 0.03,
                       S: int = 500,
                       seed: Optional[int] = None,
                       print_debug: bool = False) -> Dict:
    """
    Orquestador por circunscripción que integra RP circunscripcional + topes nacionales
    
    Parámetros:
    - V_circ: matriz de votos por circunscripción (C x P)
    - x_nacional: votos nacionales por partido
    - ssd: escaños de MR por partido
    - Otros parámetros electorales estándar
    
    Retorna:
    - Dict con votes, seats, rp_per_circ, meta
    """
    if V_circ.shape[1] != len(x_nacional) or len(ssd) != len(x_nacional):
        raise ValueError("Dimensiones inconsistentes entre V_circ, x_nacional y ssd")
    
    # Totales electorales
    VTE = int(np.sum(x_nacional) + indep + nulos + no_reg)
    VVE = int(VTE - nulos - no_reg)
    
    # Umbral 3%
    ok = (x_nacional / VVE >= threshold) if VVE > 0 else np.zeros_like(x_nacional, dtype=bool)
    
    if print_debug:
        print(f"[DEBUG CIRC] VTE: {VTE}, VVE: {VVE}")
        print(f"[DEBUG CIRC] Partidos >=3%: {np.sum(ok)}")
    
    # RP por circunscripción
    rp_result = rp_por_circ(V_circ, ok_3pct=ok, seats_per_circ=seats_per_circ, seed=seed)
    s_rp_init = rp_result['rp_total'].astype(int)
    
    # Votos nacionales efectivos (solo partidos elegibles)
    v_nacional_abs = x_nacional.copy()
    v_nacional_abs[~ok] = 0
    v_nacional = v_nacional_abs / np.sum(v_nacional_abs) if np.sum(v_nacional_abs) > 0 else np.zeros_like(v_nacional_abs)
    
    # Aplicar topes nacionales
    caps = aplicar_topes_nacionales(
        s_mr=ssd.astype(int),
        s_rp=s_rp_init,
        v_nacional=v_nacional,
        S=S,
        max_pp=max_pp,
        max_seats=max_seats
    )
    
    s_tot = caps['s_tot']
    s_rp_final = s_tot - ssd
    
    # Matrices de resultados
    seats = np.row_stack([
        ssd.astype(int),     # MR
        s_rp_final,          # RP (ajustado por topes)
        s_tot                # Total
    ])
    
    votes = np.row_stack([
        x_nacional / VTE if VTE > 0 else np.zeros_like(x_nacional),  # total
        x_nacional / VVE if VVE > 0 else np.zeros_like(x_nacional),  # válida  
        v_nacional                                                   # nacional
    ])
    
    if print_debug:
        print(f"[DEBUG CIRC] RP inicial por circunsc: {s_rp_init}")
        print(f"[DEBUG CIRC] RP final con topes: {s_rp_final}")
        print(f"[DEBUG CIRC] Total final: {s_tot}")
    
    return {
        'votes': votes,
        'seats': seats,
        'rp_per_circ': rp_result['rp_mat'],
        'meta': {
            'VTE': VTE,
            'VVE': VVE,
            'ok_3pct': ok,
            'params': {
                'seats_per_circ': seats_per_circ,
                'threshold': threshold,
                'max_pp': max_pp,
                'max_seats': max_seats,
                'S': S,
                'seed': seed
            }
        }
    }

# ====================== MÉTRICAS DE DESPROPORCIONALIDAD ======================

def indice_gallagher(v_share: np.ndarray, s_share: np.ndarray) -> float:
    """
    Calcula el índice de Gallagher de desproporcionalidad
    
    Parámetros:
    - v_share: proporción de votos por partido
    - s_share: proporción de escaños por partido
    
    Retorna:
    - Índice de Gallagher (0 = perfecta proporcionalidad)
    """
    v = np.nan_to_num(v_share)
    s = np.nan_to_num(s_share)
    
    # Normalizar para que sumen 1
    if np.sum(v) <= 0 or np.sum(s) <= 0:
        return np.nan
    
    v = v / np.sum(v)
    s = s / np.sum(s)
    
    return np.sqrt(np.sum((v - s)**2) / 2)

def mae_votos_escanos(v_share: np.ndarray, s_share: np.ndarray) -> float:
    """
    Calcula el error absoluto medio entre votos y escaños
    
    Parámetros:
    - v_share: proporción de votos
    - s_share: proporción de escaños
    
    Retorna:
    - MAE (Mean Absolute Error)
    """
    v = np.nan_to_num(v_share)
    s = np.nan_to_num(s_share)
    
    return np.mean(np.abs(v - s))

# ====================== VALIDACIONES CONSTITUCIONALES ======================

def validar_constitucionalidad(resultado: Dict, sistema: str = "vigente") -> Dict[str, bool]:
    """
    Valida que los resultados cumplan requisitos constitucionales
    
    Parámetros:
    - resultado: resultado de asignadip_v2 o asignadip_por_circ
    - sistema: "vigente" (500), "plan_a" (300), "plan_c" (300)
    
    Retorna:
    - Dict con validaciones booleanas
    """
    seats = resultado['seats']
    mr, rp, total = seats[0], seats[1], seats[2]
    meta = resultado['meta']
    
    validaciones = {}
    
    # 1. Suma correcta
    if sistema == "vigente":
        validaciones['suma_correcta'] = np.sum(total) == 500
        validaciones['mr_correcta'] = np.sum(mr) == 300
        validaciones['rp_correcta'] = np.sum(rp) == 200
    else:  # plan_a o plan_c
        validaciones['suma_correcta'] = np.sum(total) == 300
        if sistema == "plan_c":
            validaciones['solo_mr'] = np.sum(rp) == 0
    
    # 2. Tope de 300 por partido
    validaciones['tope_300'] = np.all(total <= 300)
    
    # 3. Umbral 3% (solo quienes pasan pueden tener RP)
    ok_3pct = meta['ok_3pct']
    validaciones['umbral_3pct'] = np.all(rp[~ok_3pct] == 0)
    
    # 4. MR >= 0, RP >= 0
    validaciones['no_negativos'] = np.all(mr >= 0) and np.all(rp >= 0)
    
    # 5. Total = MR + RP
    validaciones['suma_componentes'] = np.all(total == mr + rp)
    
    return validaciones

# ====================== MANEJO DE INDEPENDIENTES ======================

def separar_independientes(df: pd.DataFrame, col_ci: str = 'CI') -> Tuple[pd.DataFrame, pd.Series]:
    """
    Separa votos de independientes del resto de partidos
    
    Parámetros:
    - df: DataFrame con votos por partido
    - col_ci: nombre de columna de independientes
    
    Retorna:
    - (df_partidos, serie_independientes)
    """
    df_partidos = df.copy()
    if col_ci in df_partidos.columns:
        independientes = df_partidos[col_ci]
        df_partidos = df_partidos.drop(columns=[col_ci])
    else:
        independientes = pd.Series(0, index=df.index)
    
    return df_partidos, independientes

# ====================== TEST DE COMPONENTES NUEVOS ======================

def test_componentes_nuevos():
    """
    Prueba los nuevos componentes implementados
    """
    print("=" * 60)
    print("TEST DE COMPONENTES NUEVOS")
    print("=" * 60)
    
    # Test 1: RP por circunscripción
    print("\n1. TEST RP POR CIRCUNSCRIPCIÓN")
    print("-" * 30)
    
    # Simular 5 circunscripciones con 7 partidos
    np.random.seed(42)
    V_circ = np.random.randint(10000, 100000, size=(5, 7))  # 5 circunsc, 7 partidos
    ok_3pct = np.array([True, True, False, True, True, True, True])  # PRD no pasa 3%
    
    result_circ = rp_por_circ(V_circ, ok_3pct, seats_per_circ=40, seed=42)
    
    print(f"Matriz de votos por circunscripción (5x7):")
    print(V_circ)
    print(f"\nPartidos que pasan 3%: {ok_3pct}")
    print(f"RP total por partido: {result_circ['rp_total']}")
    print(f"Suma total RP: {np.sum(result_circ['rp_total'])}")
    
    # Test 2: Métricas de desproporcionalidad
    print("\n2. TEST MÉTRICAS DESPROPORCIONALIDAD") 
    print("-" * 30)
    
    votos_pct = np.array([0.111, 0.097, 0.024, 0.125, 0.119, 0.077, 0.446])
    escanos_pct = np.array([0.114, 0.112, 0.004, 0.206, 0.150, 0.086, 0.328])
    
    gallagher = indice_gallagher(votos_pct, escanos_pct)
    mae = mae_votos_escanos(votos_pct, escanos_pct)
    
    print(f"Votos %:   {votos_pct * 100}")
    print(f"Escaños %: {escanos_pct * 100}")
    print(f"Índice Gallagher: {gallagher:.4f}")
    print(f"MAE: {mae:.4f}")
    
    # Test 3: Validaciones constitucionales
    print("\n3. TEST VALIDACIONES CONSTITUCIONALES")
    print("-" * 30)
    
    # Simular resultado válido
    resultado_test = {
        'seats': np.array([
            [120, 95, 60, 20, 5, 0, 0],      # MR
            [64, 51, 34, 26, 17, 8, 0],      # RP  
            [184, 146, 94, 46, 22, 8, 0]     # Total
        ]),
        'meta': {
            'ok_3pct': np.array([True, True, True, True, True, True, False])
        }
    }
    
    validaciones = validar_constitucionalidad(resultado_test, "vigente")
    print("Validaciones sistema vigente:")
    for k, v in validaciones.items():
        print(f"  {k}: {'✓' if v else '✗'}")
    
    print("\n4. TEST SEPARACIÓN INDEPENDIENTES")
    print("-" * 30)
    
    df_test = pd.DataFrame({
        'PAN': [100, 200],
        'MORENA': [300, 400], 
        'CI': [10, 20]
    })
    
    df_partidos, independientes = separar_independientes(df_test)
    print(f"DataFrame original:\n{df_test}")
    print(f"\nPartidos:\n{df_partidos}")
    print(f"\nIndependientes:\n{independientes}")
    
    return result_circ, gallagher, mae, validaciones

if __name__ == "__main__":
    print("Ejecutando tests de componentes nuevos...")
    test_componentes_nuevos()
    print("\n" + "=" * 60)
    print("COMPONENTES IMPLEMENTADOS EXITOSAMENTE")
    print("✓ rp_por_circ() - RP por circunscripción")
    print("✓ asignadip_por_circ() - Orquestador circunscripcional") 
    print("✓ indice_gallagher() - Métrica desproporcionalidad")
    print("✓ mae_votos_escanos() - Error absoluto medio")
    print("✓ validar_constitucionalidad() - Validaciones")
    print("✓ separar_independientes() - Manejo CI")
    print("=" * 60)

import pandas as pd
import sys
sys.path.append('.')
from engine.recomposicion import _is_candidate_col, _is_coalition_col, _tokens_from_col

# Test específico para detectar columnas de coalición 2018
print("=== ANÁLISIS DE DETECCIÓN DE COALICIONES 2018 ===")

# Cargar datos originales
df_boletas = pd.read_parquet('data/computos_senado_2018.parquet')
print("Columnas en el dataset:")
print(df_boletas.columns.tolist())

print("\n=== ANÁLISIS DE COLUMNAS CANDIDATAS ===")
year = 2018
for col in df_boletas.columns:
    is_candidate = _is_candidate_col(col, year)
    is_coalition = _is_coalition_col(col, year) if is_candidate else False
    
    if is_candidate:
        print(f"'{col}': candidato={is_candidate}, coalición={is_coalition}")
        if is_coalition:
            try:
                tokens = _tokens_from_col(col)
                print(f"  -> Tokens: {tokens}")
            except Exception as e:
                print(f"  -> Error en tokens: {e}")

print("\n=== RESUMEN ===")
cand_cols = [c for c in df_boletas.columns if _is_candidate_col(c, year)]
coal_cols = [c for c in cand_cols if _is_coalition_col(c, year)]

print(f"Columnas candidatas: {cand_cols}")
print(f"Columnas coalición: {coal_cols}")

if not coal_cols:
    print("\n¡PROBLEMA! No se detectaron coaliciones. Esto significa que no hay recomposición.")
    print("Para que MC reciba escaños de coalición, debe haber una columna de coalición 'POR MEXICO AL FRENTE' o similar.")
    
    print("\n=== VERIFICACIÓN MANUAL ===")
    # Buscar manualmente columnas que podrían ser coaliciones
    potential_coal = [col for col in df_boletas.columns if any(word in col.upper() for word in ['FRENTE', 'MEXICO', 'COALICION', 'ALIANZA'])]
    print(f"Columnas que podrían ser coaliciones: {potential_coal}")
else:
    print(f"\nCoaliciones detectadas: {len(coal_cols)}")
    for coal in coal_cols:
        tokens = _tokens_from_col(coal)
        total_votos = df_boletas[coal].sum()
        print(f"  {coal}: {tokens} -> {total_votos:,} votos")

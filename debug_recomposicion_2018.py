import pandas as pd
import sys
sys.path.append('.')
from engine.recomposicion import recompose_coalitions

# Test específico de recomposición para 2018
print("=== ANÁLISIS DE RECOMPOSICIÓN 2018 ===")

# Cargar datos originales
df_boletas = pd.read_parquet('data/computos_senado_2018.parquet')
print("Datos originales:")
print(f"Shape: {df_boletas.shape}")
print(f"Columnas: {df_boletas.columns.tolist()}")

# Ver una muestra de votos de MC por entidad antes de recomposición
print("\n=== VOTOS MC ANTES DE RECOMPOSICIÓN ===")
muestra_mc = df_boletas[['ENTIDAD', 'MC']].head(10)
print(muestra_mc.to_string(index=False))

# Aplicar recomposición
recomposed = recompose_coalitions(
    df=df_boletas,
    year=2018,
    chamber="senado", 
    rule="equal_residue_siglado",
    siglado_path='data/siglado_senado_2018_corregido.csv'
)

print("\n=== DATOS DESPUÉS DE RECOMPOSICIÓN ===")
print(f"Shape: {recomposed.shape}")
print(f"Columnas: {recomposed.columns.tolist()}")

# Ver la misma muestra después de recomposición
print("\n=== VOTOS MC DESPUÉS DE RECOMPOSICIÓN ===")
if 'MC' in recomposed.columns:
    muestra_mc_recomp = recomposed[['ENTIDAD', 'MC']].head(10)
    print(muestra_mc_recomp.to_string(index=False))
else:
    print("MC no está en las columnas después de recomposición")
    print("Columnas disponibles:", recomposed.columns.tolist())

# Ver totales nacionales
print("\n=== TOTALES NACIONALES MC ===")
print(f"MC antes: {df_boletas['MC'].sum():,}")
if 'MC' in recomposed.columns:
    print(f"MC después: {recomposed['MC'].sum():,}")
else:
    print("MC no disponible después de recomposición")

# Ver si hay alguna columna de coalición
coalicion_cols = [col for col in recomposed.columns if 'POR MEXICO' in col or 'FRENTE' in col]
if coalicion_cols:
    print(f"\n=== COLUMNAS DE COALICIÓN ENCONTRADAS ===")
    for col in coalicion_cols:
        print(f"{col}: {recomposed[col].sum():,}")

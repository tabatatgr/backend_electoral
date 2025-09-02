import pandas as pd
import sys
sys.path.append('.')
from engine.procesar_senadores_v2 import procesar_senadores_v2

# Test específico para MC 2018
print("=== ANÁLISIS ESPECÍFICO MC 2018 ===")

# Ejecutar el pipeline para 2018 con siglado
resultado = procesar_senadores_v2(
    path_parquet='data/computos_senado_2018.parquet',
    anio=2018,
    path_siglado='data/siglado_senado_2018_corregido.csv',
    sistema='mixto',
    mr_seats=64,
    rp_seats=32
)

print("\n=== ESTRUCTURA DEL RESULTADO ===")
print(f"Tipo: {type(resultado)}")
if isinstance(resultado, dict):
    print(f"Claves: {list(resultado.keys())}")
    for key, value in resultado.items():
        print(f"{key}: {type(value)} - {value}")
else:
    print(f"Columnas: {resultado.columns.tolist()}")
    print(f"Shape: {resultado.shape}")

print("\n=== ESCAÑOS PARA MC ===")
if isinstance(resultado, dict):
    print(f"MC total: {resultado.get('MC', 0)} escaños")
    
    # Mostrar resultado completo por categoría
    print("\n=== RESULTADO COMPLETO ===")
    if 'tot' in resultado:
        print("Escaños totales:")
        for partido, escanos in sorted(resultado['tot'].items(), key=lambda x: x[1], reverse=True):
            print(f"  {partido}: {escanos} escaños")
    else:
        print("Resultado sin estructura 'tot'")
        print(resultado)
else:
    # Código original para DataFrame
    if 'PARTIDO' in resultado.columns:
        mc_resultados = resultado[resultado['PARTIDO'] == 'MC']
    elif 'partido' in resultado.columns:
        mc_resultados = resultado[resultado['partido'] == 'MC']
    else:
        print("No se encontró columna de partido. Primeras filas:")
        print(resultado.head())
        mc_resultados = None

    if mc_resultados is not None:
        print(mc_resultados.to_string(index=False))

print("\n=== RESUMEN POR PARTIDO ===")
if isinstance(resultado, dict) and 'tot' in resultado:
    print("Resultado es un diccionario con los totales por partido:")
    for partido, escanos in sorted(resultado['tot'].items(), key=lambda x: x[1], reverse=True):
        print(f"{partido}: {escanos} escaños")
else:
    if 'PARTIDO' in resultado.columns:
        resumen = resultado.groupby('PARTIDO').agg({
            'VOTOS': 'sum',
            'ESCANOS': 'sum'
        }).reset_index()
    elif 'partido' in resultado.columns:
        resumen = resultado.groupby('partido').agg({
            'votos': 'sum',
            'escanos': 'sum'
        }).reset_index()
    else:
        print("Columnas disponibles:", resultado.columns.tolist())
        resumen = None

    if resumen is not None:
        resumen = resumen.sort_values(resumen.columns[-1], ascending=False)  # ordenar por escaños
        print(resumen.to_string(index=False))

print("\n=== VERIFICACIÓN ARCHIVO SIGLADO ===")
siglado = pd.read_csv('data/siglado_senado_2018_corregido.csv')
mc_en_siglado = siglado[siglado['GRUPO_PARLAMENTARIO'] == 'MC']
print(f"Escaños de MC en siglado: {len(mc_en_siglado)}")
print(mc_en_siglado[['ENTIDAD', 'FORMULA', 'GRUPO_PARLAMENTARIO']].to_string(index=False))

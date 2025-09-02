import pandas as pd
import sys
sys.path.append('.')
from engine.recomposicion import normalize_entidad_ascii

def extraer_coaliciones_de_siglado(siglado_path):
    """
    Extrae las coaliciones del archivo siglado y devuelve un diccionario
    con la estructura: {'COALICION_NAME': ['PARTIDO1', 'PARTIDO2', ...]}
    """
    try:
        siglado = pd.read_csv(siglado_path, encoding='utf-8')
        print(f"[DEBUG] Leyendo siglado: {siglado_path}")
        print(f"[DEBUG] Columnas: {siglado.columns.tolist()}")
        
        # Verificar que tenga las columnas necesarias
        required_cols = ['COALICION', 'PARTIDO_ORIGEN']
        for col in required_cols:
            if col not in siglado.columns:
                print(f"[WARNING] Columna {col} no encontrada en siglado")
                return {}
        
        # Extraer coaliciones únicas y sus partidos
        coaliciones = {}
        
        # Agrupar por coalición y obtener partidos únicos
        for coalicion_name in siglado['COALICION'].unique():
            if pd.isna(coalicion_name) or coalicion_name.strip() == '':
                continue
                
            partidos_en_coalicion = siglado[siglado['COALICION'] == coalicion_name]['PARTIDO_ORIGEN'].unique()
            partidos_limpios = [p for p in partidos_en_coalicion if pd.notna(p) and p.strip() != '']
            
            if len(partidos_limpios) > 1:  # Solo considerar verdaderas coaliciones (más de 1 partido)
                coaliciones[coalicion_name] = sorted(partidos_limpios)
                print(f"[DEBUG] Coalición detectada: {coalicion_name} = {partidos_limpios}")
        
        return coaliciones
        
    except Exception as e:
        print(f"[ERROR] Error leyendo siglado {siglado_path}: {e}")
        return {}

def agregar_columnas_coalicion(df, coaliciones):
    """
    Agrega columnas de coalición al DataFrame sumando los votos de los partidos miembros
    """
    df_modificado = df.copy()
    
    for coalicion_name, partidos in coaliciones.items():
        # Limpiar nombre de coalición para usar como columna
        col_name = coalicion_name.replace(' ', '_').replace('É', 'E').replace('Á', 'A')
        
        # Verificar que todos los partidos existan en el DataFrame
        partidos_disponibles = [p for p in partidos if p in df.columns]
        partidos_faltantes = [p for p in partidos if p not in df.columns]
        
        if partidos_faltantes:
            print(f"[WARNING] Partidos faltantes en {coalicion_name}: {partidos_faltantes}")
        
        if len(partidos_disponibles) >= 2:  # Solo crear coalición si hay al menos 2 partidos
            # Sumar votos de los partidos de la coalición
            df_modificado[col_name] = df_modificado[partidos_disponibles].sum(axis=1)
            print(f"[DEBUG] Columna coalición creada: {col_name} = suma de {partidos_disponibles}")
            print(f"[DEBUG] Total votos coalición {col_name}: {df_modificado[col_name].sum():,}")
        else:
            print(f"[WARNING] No se pudo crear coalición {coalicion_name}: solo {len(partidos_disponibles)} partidos disponibles")
    
    return df_modificado

# Test con datos de 2018
print("=== TEST: EXTRACCIÓN Y CREACIÓN DE COALICIONES 2018 ===")

# 1. Extraer coaliciones del siglado
coaliciones_2018 = extraer_coaliciones_de_siglado('data/siglado_senado_2018_corregido.csv')
print(f"\nCoaliciones detectadas en 2018: {coaliciones_2018}")

# 2. Cargar datos de senado 2018
df_senado_2018 = pd.read_parquet('data/computos_senado_2018.parquet')
print(f"\nDatos originales senado 2018:")
print(f"Shape: {df_senado_2018.shape}")
print(f"Columnas partidos: {[col for col in df_senado_2018.columns if col in ['PAN', 'PRD', 'MC', 'MORENA', 'PT', 'PES', 'PRI', 'PVEM', 'NA']]}")

# 3. Agregar columnas de coalición
df_con_coaliciones = agregar_columnas_coalicion(df_senado_2018, coaliciones_2018)
print(f"\nDatos con coaliciones:")
print(f"Shape: {df_con_coaliciones.shape}")
print(f"Nuevas columnas: {[col for col in df_con_coaliciones.columns if col not in df_senado_2018.columns]}")

# 4. Verificar que ahora MC puede beneficiarse de coalición
print(f"\n=== COMPARACIÓN VOTOS MC ===")
mc_individual = df_senado_2018['MC'].sum()
print(f"MC individual: {mc_individual:,} votos")

for col in df_con_coaliciones.columns:
    if 'MEXICO' in col or 'FRENTE' in col:
        coalicion_votos = df_con_coaliciones[col].sum()
        print(f"Coalición {col}: {coalicion_votos:,} votos")
        print(f"  -> MC ganaría con {coalicion_votos:,} vs {mc_individual:,} (diferencia: {coalicion_votos - mc_individual:,})")

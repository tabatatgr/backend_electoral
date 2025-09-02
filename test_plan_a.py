# Test específico Plan A
from engine.procesar_diputados_v2 import procesar_diputados_v2
from engine.recomposicion import parties_for

print("🔍 PRUEBA ESPECÍFICA PLAN A 2024")
print("="*50)

resultado = procesar_diputados_v2(
    path_parquet='data/computos_diputados_2024.parquet',
    partidos_base=parties_for(2024),
    anio=2024,
    path_siglado='data/siglado-diputados-2024.csv',
    sistema='rp',  # Plan A
    mr_seats=0,
    rp_seats=500,
    max_seats=500,
    seed=42,
    print_debug=True
)

print(f"\n📊 RESULTADOS PLAN A:")
total_mr = sum(resultado['mr'].values())
total_rp = sum(resultado['rp'].values())
total_tot = sum(resultado['tot'].values())

print(f"MR Total: {total_mr} (debe ser 0)")
print(f"RP Total: {total_rp} (debe ser 500)")
print(f"Total: {total_tot} (debe ser 500)")

print(f"\n✅ Plan A correcto: {total_mr == 0 and total_rp == 500}")

# Mostrar por partido
for partido in parties_for(2024):
    mr = resultado['mr'].get(partido, 0)
    rp = resultado['rp'].get(partido, 0)
    tot = resultado['tot'].get(partido, 0)
    if tot > 0:
        print(f"{partido:8}: MR={mr:3d}, RP={rp:3d}, Total={tot:3d}")

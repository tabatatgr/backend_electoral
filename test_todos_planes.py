# Test específico de todos los planes
from engine.procesar_diputados_v2 import procesar_diputados_v2
from engine.recomposicion import parties_for

def test_plan(nombre, params, expected_mr_total, expected_rp_total):
    print(f"\n🔍 PRUEBA {nombre}")
    print("="*50)
    
    resultado = procesar_diputados_v2(
        path_parquet='data/computos_diputados_2024.parquet',
        partidos_base=parties_for(2024),
        anio=2024,
        path_siglado='data/siglado-diputados-2024.csv',
        seed=42,
        print_debug=True,
        **params
    )
    
    total_mr = sum(resultado['mr'].values())
    total_rp = sum(resultado['rp'].values())
    total_tot = sum(resultado['tot'].values())
    expected_total = expected_mr_total + expected_rp_total
    
    print(f"\n📊 RESULTADOS {nombre}:")
    print(f"MR Total: {total_mr} (esperado: {expected_mr_total})")
    print(f"RP Total: {total_rp} (esperado: {expected_rp_total})")
    print(f"Total: {total_tot} (esperado: {expected_total})")
    
    cumple = (total_mr == expected_mr_total and total_rp == expected_rp_total and total_tot == expected_total)
    print(f"✅ Cumple especificación: {cumple}")
    
    if not cumple:
        print("❌ ERROR: No cumple la especificación del plan")
    
    return resultado, cumple

# Definir los planes (PARÁMETROS CORRECTOS según test_flujo original)
planes = [
    {
        'nombre': 'VIGENTE',
        'params': {'sistema': 'mixto', 'mr_seats': 300, 'rp_seats': 200, 'max_seats': 500},
        'expected_mr': 300,
        'expected_rp': 200
    },
    {
        'nombre': 'PLAN A',
        'params': {'sistema': 'rp', 'mr_seats': 0, 'rp_seats': 300, 'max_seats': 300},
        'expected_mr': 0,
        'expected_rp': 300
    },
    {
        'nombre': 'PLAN C', 
        'params': {'sistema': 'mr', 'mr_seats': 300, 'rp_seats': 0, 'max_seats': 300},
        'expected_mr': 300,
        'expected_rp': 0
    }
]

print("🚀 VALIDACIÓN DE TODOS LOS PLANES ELECTORALES")
print("="*80)

resultados = {}
todo_correcto = True

for plan in planes:
    resultado, cumple = test_plan(
        plan['nombre'], 
        plan['params'], 
        plan['expected_mr'], 
        plan['expected_rp']
    )
    resultados[plan['nombre']] = resultado
    if not cumple:
        todo_correcto = False

print(f"\n🎯 RESUMEN FINAL:")
print("="*50)
if todo_correcto:
    print("✅ TODOS LOS PLANES FUNCIONAN CORRECTAMENTE")
else:
    print("❌ ALGUNOS PLANES TIENEN PROBLEMAS")

# Mostrar distribución por partido para cada plan
print(f"\n📊 DISTRIBUCIÓN POR PARTIDO:")
for plan_nombre, resultado in resultados.items():
    print(f"\n{plan_nombre}:")
    for partido in parties_for(2024):
        mr = resultado['mr'].get(partido, 0)
        rp = resultado['rp'].get(partido, 0)
        tot = resultado['tot'].get(partido, 0)
        if tot > 0:
            print(f"  {partido:8}: MR={mr:3d}, RP={rp:3d}, Total={tot:3d}")

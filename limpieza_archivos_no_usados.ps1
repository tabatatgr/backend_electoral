# Script PowerShell para borrar archivos no esenciales del backend electoral
# Revisa la lista antes de ejecutar. Borra solo si estás seguro.

$archivos = @(
    'analisis_codigo_r_vs_python.py',
    'analisis_detallado_plan_c.py',
    'analisis_diferencias_r_python.py',
    'calcular_senado_vigente_2024.py',
    'comparar_senado_real.py',
    'debug_magnitud_233.py',
    'diagnosticar_distribucion_coaliciones.py',
    'distribucion_coaliciones_ine.py',
    'distribucion_coaliciones_ine_wrapper.py',
    'investigar_misterio_mc.py',
    'metodos_r_exactos.py',
    'resumen_final.py',
    'verificar_condicion_plan_c.py',
    'verificar_diputados_vigente_real.py',
    'verificar_empates_mr.py',
    'verificar_metodos_r.py',
    'demo_sliders_frontend.html',
    'GUIA_FRONTEND_SLIDERS.md',
    'VALIDACION_SLIDERS_MR_RP.md',
    'main.py',
    'engine/main.py'
)

foreach ($f in $archivos) {
    $path = Join-Path $PSScriptRoot $f
    if (Test-Path $path) {
        Remove-Item $path -Force
        Write-Host "Borrado: $f"
    } else {
        Write-Host "No existe: $f"
    }
}

# Borra __pycache__
if (Test-Path "$PSScriptRoot/__pycache__") {
    Remove-Item "$PSScriptRoot/__pycache__" -Recurse -Force
    Write-Host "Borrado: __pycache__"
}
if (Test-Path "$PSScriptRoot/engine/__pycache__") {
    Remove-Item "$PSScriptRoot/engine/__pycache__" -Recurse -Force
    Write-Host "Borrado: engine/__pycache__"
}

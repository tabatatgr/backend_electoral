# Script PowerShell para borrar todos los archivos de test en el backend electoral
# Revisa la lista antes de ejecutar. Borra solo si estás seguro.

$tests = @(
    'test_bug_magnitud_fix.py',
    'test_comparacion_completa.py',
    'test_endpoint.py',
    'test_endpoint_final.py',
    'test_escalado_extremo.py',
    'test_final.py',
    'test_fix_coaliciones_completo.py',
    'test_flujo_usuario.py',
    'test_impacto_validaciones.py',
    'test_import.py',
    'test_imports.py',
    'test_peticion_exacta.py',
    'test_plan_c_dinamico.py',
    'test_plan_c_dinamico_final.py',
    'test_plan_c_final.py',
    'test_plan_c_senado.py',
    'test_rapido_mc_2018.py',
    'test_senado_comparativo.py',
    'test_server.py',
    'test_simple.py',
    'test_tope_automatico.py',
    'test_tope_escanos.py',
    'test_tope_http.py',
    'test_validaciones_inteligentes.py',
    'test_validation.py'
)

foreach ($f in $tests) {
    $path = Join-Path $PSScriptRoot $f
    if (Test-Path $path) {
        Remove-Item $path -Force
        Write-Host "Borrado: $f"
    } else {
        Write-Host "No existe: $f"
    }
}

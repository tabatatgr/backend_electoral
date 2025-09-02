# Análisis MC 2018

# Votos 2018 Diputados según resultados
votos_dip = {
    'MORENA': 20972791,
    'PAN': 10096299, 
    'PRI': 9310368,
    'PRD': 2967821,
    'PVEM': 2695313,
    'PT': 2211553,
    'MC': 100106,
    'PES': 230321,
    'NA': 34611
}

# Votos 2018 Senado según resultados  
votos_sen = {
    'MORENA': 21741037,
    'PAN': 10165244,
    'PRI': 9112625, 
    'PRD': 3163824,
    'PVEM': 2623767,
    'PT': 2595279,
    'MC': 258125,
    'PES': 626393,
    'NA': 89844
}

total_dip = sum(votos_dip.values())
total_sen = sum(votos_sen.values())

print('=== ANÁLISIS MC 2018 ===')
print(f'Votos MC Diputados: {votos_dip["MC"]:,}')
print(f'Total votos Diputados: {total_dip:,}')
print(f'Porcentaje MC Diputados: {(votos_dip["MC"]/total_dip)*100:.3f}%')
print(f'¿Pasa 3% Diputados?: {"SÍ" if (votos_dip["MC"]/total_dip) >= 0.03 else "NO"}')
print()
print(f'Votos MC Senado: {votos_sen["MC"]:,}')
print(f'Total votos Senado: {total_sen:,}')
print(f'Porcentaje MC Senado: {(votos_sen["MC"]/total_sen)*100:.3f}%')
print(f'¿Pasa 3% Senado?: {"SÍ" if (votos_sen["MC"]/total_sen) >= 0.03 else "NO"}')
print()
print('=== COMPARACIÓN CON OTROS PARTIDOS ===')
print('Partidos que SÍ obtuvieron escaños:')
for partido in ['PRD', 'PVEM', 'PT']:
    pct_dip = (votos_dip[partido]/total_dip)*100
    pct_sen = (votos_sen[partido]/total_sen)*100
    print(f'{partido}: {pct_dip:.3f}% dip, {pct_sen:.3f}% sen')
    
print()
print('=== VERIFICACIÓN DE DATOS REALES ===')
print('Revisemos los datos originales de MC en 2018...')

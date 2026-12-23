import os
import glob
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Detectar automáticamente la carpeta donde está este script
carpeta_script = os.path.dirname(os.path.abspath(__file__))
print(f"Buscando archivos CSV en: {carpeta_script}\n")

materiales = {
    0: "Agua (Z_ef ≈ 7.4)",
    1: "Aluminio (Z = 13)",
    2: "Cobre (Z = 29)",
    3: "Molibdeno (Z = 42)",
    4: "Tungsteno (Z = 74)"
}

datos_por_run = {}

# 1. Cargar y unir todos los hilos (_t0, _t1...) de cada Run
for run_id, nombre in materiales.items():
    # Busca en la carpeta del script y en subcarpetas por si acaso
    patron = os.path.join(carpeta_script, "**", f"bremsstrahlung_run{run_id}_nt_Fotones_t*.csv")
    archivos = glob.glob(patron, recursive=True)
    
    if not archivos:
        print(f"⚠️ AVISO: No se encontraron archivos para {nombre} (Run {run_id})")
        continue
        
    lista_df = [pd.read_csv(f, comment='#', names=['EventID', 'Energia_keV', 'Theta_deg', 'Proceso']) for f in archivos]
    df = pd.concat(lista_df, ignore_index=True)
    datos_por_run[run_id] = df
    
    solo_brem = df[df['Proceso'] == 'eBrem']
    print(f"--- {nombre} ({len(archivos)} hilos cargados) ---")
    print(f"Total fotones detectados: {len(df)} | Solo Bremsstrahlung (eBrem): {len(solo_brem)}")
    print(f"Energía media eBrem: {solo_brem['Energia_keV'].mean():.2f} keV\n")

# Detener el script si no se cargó ningún dato para evitar gráficas en blanco
if not datos_por_run:
    print("❌ ERROR: No se cargó ningún archivo CSV. Verifica la carpeta donde Geant4 guardó los resultados.")
    exit()
# 2. GRÁFICA 1: Espectro de energía al aumentar Z
plt.figure(figsize=(10, 6))
for run_id, df in datos_por_run.items():
    plt.hist(df['Energia_keV'], bins=60, range=(0, 30), histtype='step', linewidth=2, label=materiales[run_id])

plt.title("Espectro de Rayos X (Bremsstrahlung + Característicos) a 30 keV según Z")
plt.xlabel("Energía del fotón [keV]")
plt.ylabel("Número de fotones (por 500.000 e-)")
plt.legend()
plt.grid(alpha=0.3)
plt.savefig(os.path.join(carpeta_script, "1_espectro_energia_Z.png"), dpi=300)

# 3. GRÁFICA 2: Distribución angular
plt.figure(figsize=(10, 6))
for run_id, df in datos_por_run.items():
    solo_brem = df[df['Proceso'] == 'eBrem']
    plt.hist(solo_brem['Theta_deg'], bins=36, range=(0, 180), histtype='step', linewidth=2, label=materiales[run_id])

plt.title("Distribución Angular de los fotones de Bremsstrahlung")
plt.xlabel("Ángulo polar θ respecto al haz [grados]")
plt.ylabel("Número de fotones")
plt.legend()
plt.grid(alpha=0.3)
plt.savefig(os.path.join(carpeta_script, "2_distribucion_angular.png"), dpi=300)

# 4. GRÁFICA 3: Relación entre estrechez del haz (colimación) e intensidad (para Tungsteno, Run 4)
if 4 in datos_por_run:
    df_w = datos_por_run[4]
    apertura = 180.0 - df_w['Theta_deg']
    angulos_colimador = np.linspace(5, 90, 18)
    intensidades = [np.sum(apertura <= ang) for ang in angulos_colimador]
    energias_medias = [df_w[apertura <= ang]['Energia_keV'].mean() for ang in angulos_colimador]

    fig, ax1 = plt.subplots(figsize=(10, 6))
    ax1.plot(angulos_colimador, intensidades, 'o-', color='tab:blue', linewidth=2, label='Intensidad (Nº fotones)')
    ax1.set_xlabel("Semi-ángulo de apertura del haz / colimador Δθ [grados] (0° = más narrow)")
    ax1.set_ylabel("Intensidad total (fotones captados)", color='tab:blue')
    ax1.grid(alpha=0.3)

    ax2 = ax1.twinx()
    ax2.plot(angulos_colimador, energias_medias, 's--', color='tab:red', linewidth=2, label='Energía media [keV]')
    ax2.set_ylabel("Energía media del haz [keV]", color='tab:red')

    plt.title("Relación entre estrechez del haz (narrow), Intensidad y Energía Media (Tungsteno)")
    fig.tight_layout()
    plt.savefig(os.path.join(carpeta_script, "3_narrow_vs_intensidad.png"), dpi=300)

plt.show()
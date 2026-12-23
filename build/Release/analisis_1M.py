import glob
import os
import numpy as np


def cargar_datos_run(carpeta_build, run_idx):
  patron = os.path.join(
      carpeta_build, f"bremsstrahlung_run{run_idx}_nt_Fotones_t*.csv"
  )
  archivos = sorted(glob.glob(patron))

  if not archivos:
    raise FileNotFoundError(
        f"No se encontraron archivos con el patrón:\n  {patron}"
    )

  bloques_hilos = []
  for ruta_archivo in archivos:
    # ndmin=2 garantiza 2D incluso si un hilo tiene una sola fila de datos
    datos_hilo = np.genfromtxt(
        ruta_archivo, delimiter=",", comments="#", dtype=str, ndmin=2
    )
    if datos_hilo.size > 0:
      bloques_hilos.append(datos_hilo)

  if not bloques_hilos:
    return np.empty((0, 4), dtype=str), archivos

  return np.vstack(bloques_hilos), archivos


def analizar_bremsstrahlung(carpeta_build, run_idx=0, proceso_objetivo="eBrem"):
  datos, archivos = cargar_datos_run(carpeta_build, run_idx)

  print(f"Run {run_idx} -> Archivos leídos ({len(archivos)}):")
  for a in archivos:
    print(f"  - {os.path.basename(a)}")

  if len(datos) == 0:
    print("No hay filas de fotones registradas en este run.")
    return

  # Columnas del ntuple:
  # 0: EventID (int)
  # 1: Energia_keV (double)
  # 2: Theta_deg (double)
  # 3: Proceso (string)
  energias = datos[:, 1].astype(float)
  angulos = datos[:, 2].astype(float)
  procesos = datos[:, 3]

  mascara_brem = procesos == proceso_objetivo
  energias_brem = energias[mascara_brem]
  angulos_brem = angulos[mascara_brem]

  umbrales_angulares = [10, 30, 60, 90]

  print("\n--- Energías medias (keV) para fotones de Bremsstrahlung ---")
  for ang_max in umbrales_angulares:
    sub_e = energias_brem[angulos_brem < ang_max]
    media_e = np.mean(sub_e) if len(sub_e) > 0 else np.nan
    print(f"Theta < {ang_max:2d}° : {media_e}")

  print("\n--- Conteos angulares acumulados para fotones de Bremsstrahlung ---")
  conteos = []
  for ang_max in umbrales_angulares:
    c = int(np.sum(angulos_brem < ang_max))
    conteos.append(c)
    print(f"Theta < {ang_max:2d}° : {c}")

  return energias_brem, angulos_brem, conteos


if __name__ == "__main__":
  carpeta_script = os.path.dirname(os.path.abspath(__file__))
  print(f"Buscando archivos CSV en: {carpeta_script}\n")

  run_idx = 0
  carpeta_build = (
      r"C:\Users\Propietario\Documents\INNOVA_PHYSICS\Simulaciones\PrimerasObservacionesBremsstrahlung\build"
  )

  # Fallback por si ejecutas el script teniendo los CSV en build\Release o junto al script
  if not glob.glob(
      os.path.join(carpeta_build, f"bremsstrahlung_run{run_idx}_nt_Fotones_t*.csv")
  ):
    for candidata in [
        os.path.join(carpeta_build, "Release"),
        carpeta_script,
    ]:
      if glob.glob(
          os.path.join(candidata, f"bremsstrahlung_run{run_idx}_nt_Fotones_t*.csv")
      ):
        carpeta_build = candidata
        break

  analizar_bremsstrahlung(carpeta_build, run_idx=run_idx, proceso_objetivo="eBrem")
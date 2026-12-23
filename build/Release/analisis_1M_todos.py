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


def analizar_bremsstrahlung(
    carpeta_build,
    run_idx=4,
    proceso_objetivo="eBrem",
    umbrales_angulares=(10, 30, 60, 90),
):
  datos, archivos = cargar_datos_run(carpeta_build, run_idx)

  print("=" * 65)
  print(f"RUN {run_idx} -> Archivos leídos ({len(archivos)}):")
  for a in archivos:
    print(f"  - {os.path.basename(a)}")

  if len(datos) == 0:
    print("No hay filas de fotones registradas en este run.")
    return None

  # Columnas del ntuple:
  # 0: EventID (int)
  # 1: Energia_keV (double)
  # 2: Theta_deg (double)
  # 3: Proceso (string)
  event_ids = datos[:, 0].astype(int)
  energias = datos[:, 1].astype(float)
  angulos = datos[:, 2].astype(float)
  procesos = datos[:, 3]

  print(f"\nFilas totales en el run: {len(datos)}")
  print(
      f"EventID mín / máx: {event_ids.min()} / {event_ids.max()} "
      f"(eventos primarios únicos registrados: {len(np.unique(event_ids))})"
  )

  procesos_unicos, conteos_procesos = np.unique(procesos, return_counts=True)
  print("Desglose por proceso (todos los ángulos):")
  for proc, cnt in zip(procesos_unicos, conteos_procesos):
    print(f"  * {proc}: {cnt}")

  mascara_brem = procesos == proceso_objetivo
  energias_brem = energias[mascara_brem]
  angulos_brem = angulos[mascara_brem]

  total_brem_todos = len(angulos_brem)
  total_brem_menor_90 = int(np.sum(angulos_brem < 90))
  media_brem_todos = (
      float(np.mean(energias_brem)) if total_brem_todos > 0 else np.nan
  )

  print(f"\nTotal fotones '{proceso_objetivo}' (todos los ángulos): {total_brem_todos}")
  print(f"Total fotones '{proceso_objetivo}' (Theta < 90°):       {total_brem_menor_90}")
  print(f"Energía media '{proceso_objetivo}' (todos los ángulos): {media_brem_todos}")

  print(f"\n--- Energías medias (keV) para '{proceso_objetivo}' ---")
  medias_por_umbral = {}
  for ang_max in umbrales_angulares:
    sub_e = energias_brem[angulos_brem < ang_max]
    media_e = float(np.mean(sub_e)) if len(sub_e) > 0 else np.nan
    medias_por_umbral[ang_max] = media_e
    print(f"  Theta < {ang_max:2d}° : {media_e}")

  print(f"\n--- Conteos angulares acumulados para '{proceso_objetivo}' ---")
  conteos_por_umbral = {}
  for ang_max in umbrales_angulares:
    c = int(np.sum(angulos_brem < ang_max))
    conteos_por_umbral[ang_max] = c
    print(f"  Theta < {ang_max:2d}° : {c}")

  return {
      "run": run_idx,
      "n_archivos": len(archivos),
      "total_filas": len(datos),
      "brem_total": total_brem_todos,
      "brem_media_total": media_brem_todos,
      "conteos": conteos_por_umbral,
      "energias_medias": medias_por_umbral,
  }


def resolver_carpeta_csv(carpeta_base, runs):
  for r in runs:
    if glob.glob(
        os.path.join(carpeta_base, f"bremsstrahlung_run{r}_nt_Fotones_t*.csv")
    ):
      return carpeta_base

  carpeta_release = os.path.join(carpeta_base, "Release")
  for r in runs:
    if glob.glob(
        os.path.join(
            carpeta_release, f"bremsstrahlung_run{r}_nt_Fotones_t*.csv"
        )
    ):
      return carpeta_release

  return carpeta_base


if __name__ == "__main__":
  carpeta_build = (
      r"C:\Users\Propietario\Documents\INNOVA_PHYSICS\Simulaciones\PrimerasObservacionesBremsstrahlung\build"
  )
  runs_a_analizar = [0, 1, 2, 3, 4]
  umbrales = (10, 30, 60, 90)

  carpeta_csv = resolver_carpeta_csv(carpeta_build, runs_a_analizar)
  resumen = []

  for r in runs_a_analizar:
    try:
      info = analizar_bremsstrahlung(
          carpeta_csv,
          run_idx=r,
          proceso_objetivo="eBrem",
          umbrales_angulares=umbrales,
      )
      if info is not None:
        resumen.append(info)
    except FileNotFoundError as exc:
      print("=" * 65)
      print(f"RUN {r} -> Omitido ({exc})")

  if resumen:
    print("\n" + "=" * 65)
    print("RESUMEN COMPARATIVO (eBrem)")
    for item in resumen:
      c = item["conteos"]
      e = item["energias_medias"]
      print(
          f"Run {item['run']} | Total eBrem: {item['brem_total']} | "
          f"Conteos (<10,<30,<60,<90): ({c[10]}, {c[30]}, {c[60]}, {c[90]}) | "
          f"E_media keV (<10,<30,<60,<90): "
          f"({e[10]:.4f}, {e[30]:.4f}, {e[60]:.4f}, {e[90]:.4f})"
      )
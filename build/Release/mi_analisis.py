import numpy as np
import os
carpeta = (
    r"C:\Users\Propietario\Documents\INNOVA_PHYSICS\Simulaciones\PrimerasObservacionesBremsstrahlung\build"
)
#pd.read_csv(..., comment='#', names=[...])
ruta = os.path.join(carpeta, "bremsstrahlung_run4_nt_Fotones_t0.csv")
datos = np.genfromtxt(ruta, delimiter=",", comments="#", dtype=str, ndmin=2)
#Columna 0: EventID
#Columna 1: Energia_keV
#Columna 2: Theta_deg
#Columna 3: Proceso

energias = datos[:, 1].astype(float) #Se coge toda la columna 1 de datos y se pasa a tipo float
angulos = datos[:, 2].astype(float)
procesos = datos[:, 3]

solo_brem = (procesos == "eBrem")
#Escribo una condicion y solo con ponerla dentro de los corchetes del vector
#columna de los angulos, ya se hace el filtrado
angulos_brem = angulos[solo_brem]
num_angulos_brem = len(angulos_brem)
brem_10 = np.sum(angulos_brem < 10)
brem_30 = np.sum(angulos_brem < 30)
brem_60 = np.sum(angulos_brem < 60)
brem_90 = np.sum(angulos_brem < 90)

print (brem_10)
print (brem_30)
print (brem_60)
print (brem_90)
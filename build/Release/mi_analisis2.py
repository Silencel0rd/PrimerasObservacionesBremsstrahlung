import glob
import os
import numpy as np
carpeta = (
    r"C:\Users\Propietario\Documents\INNOVA_PHYSICS\Simulaciones\PrimerasObservacionesBremsstrahlung\build"
)
archivos = glob.glob(os.path.join(carpeta, "bremsstrahlung_run4_nt_Fotones_t*.csv"))

lista_hilos = []
for archivo in archivos: #en cada vuelta, la variable archivo toma la ruta del siguiente CSV
    datos_hilo = np.genfromtxt(archivo, delimiter = ",", comments = "#", dtype = str, ndmin = 2) #fuerza a que el resultado tenga siempre 2 dimensiones (filas y columnas), evitando fallos si un hilo solo tuvo 1 fotón
    if datos_hilo.size > 0: #comprueba que el archivo no esté vacío (por si algún hilo tuvo 0 fotones)
        lista_hilos.append(datos_hilo) #añade esa mini-tabla al final de lista_hilos

datos = np.vstack(lista_hilos)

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

#Filtrado de energia:
energias_brem = energias[solo_brem]
print(np.mean(energias_brem[angulos_brem < 10]))
print(np.mean(energias_brem[angulos_brem < 30]))
print(np.mean(energias_brem[angulos_brem < 60]))
print(np.mean(energias_brem[angulos_brem < 90]))

print (brem_10)
print (brem_30)
print (brem_60)
print (brem_90)
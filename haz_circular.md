# Generación Aleatoria Uniforme de un Haz Circular en Geant4

**Fundamento matemático, intuición geométrica e implementación en C++**  
*Proyecto: Estudio de Bremsstrahlung — INNOVA PHYSICS*

---

## 1. Planteamiento matemático base

Área círculo = $\pi R^2$

Debe haber la misma densidad de electrones para un radio $r_1$ que para un radio $r_2$, para ello

$$P(\text{caer dentro de } r) = \frac{\text{Área de radio } r}{\text{Área de radio total } R} = \frac{\pi r^2}{\pi R^2} = \frac{r^2}{R^2}$$

Es decir, probabilidad de que esté en el área dentro del radio $r$, con $0 \le r \le R$.

Nosotros queremos aleatorizar $P$, pero queremos saber el valor de $r$:

$$P = U_{\mathrm{rand}} = \frac{\pi r^2}{\pi R^2} = \frac{r^2}{R^2} \longrightarrow U_{\mathrm{rand}} \cdot R^2 = r^2 \longrightarrow r = \sqrt{U_{\mathrm{rand}} \cdot R^2} = \sqrt{U_{\mathrm{rand}}} \cdot R$$

## 2. ¿Por qué no funciona $r = R \cdot U_{\mathrm{rand}}$?

La función `G4UniformRand()` actúa como una ruleta que devuelve un número decimal cualquiera $U_{\mathrm{rand}}$ entre $0$ y $1$, donde todos los valores tienen exactamente la misma probabilidad de salir.

- **Para el ángulo $\phi$:** Basta con hacer: $\phi = 2\pi \cdot U_{\mathrm{rand}}$.
- **Para el radio $r$:** Anillos concéntricos de igual grosor **no tienen la misma superficie**. Un anillo cerca del borde tiene un perímetro mucho mayor que uno pegado al centro, por lo que abarca mucha más área.<br>
  Si generáramos las posiciones con **$r = R \cdot U_{\mathrm{rand}}$** tendremos mayor densidad en el centro del círculo, entonces la aleatorización no sería uniforme.

## 3. Esquema gráfico del sorteo aleatorio

![Representación del sorteo aleatorio en coordenadas polares (r, phi) y su conversión a coordenadas cartesianas (x0, y0) dentro del círculo de radio R = 2 mm.](aleat.png)

*Figura 1: Representación del sorteo aleatorio en coordenadas polares $(r, \phi)$ y su conversión a coordenadas cartesianas $(x_0, y_0)$ dentro del círculo de radio $R = 2\text{ mm}$.*

## 4. Explicación línea por línea del código C++ en Geant4

Dentro de `PrimaryGeneratorAction::GeneratePrimaries(G4Event* anEvent)`, el bloque encargado de sortear una posición aleatoria uniforme en el círculo para cada electrón es el siguiente:

```cpp
void PrimaryGeneratorAction::GeneratePrimaries(G4Event* anEvent) {
    // 1. Definimos el radio del haz (2 mm = diametro de 4 mm)
    G4double radioMax = 2.0 * mm;

    // 2. Sorteamos coordenadas aleatorias uniformes dentro de un circulo
    G4double r = radioMax * std::sqrt(G4UniformRand());
    G4double phi = 2.0 * 3.14159265359 * G4UniformRand();

    G4double x0 = r * std::cos(phi);
    G4double y0 = r * std::sin(phi);

    // 3. Asignamos la nueva posicion antes de disparar cada electron
    fParticleGun->SetParticlePosition(G4ThreeVector(x0, y0, -12.0 * cm));
    fParticleGun->GeneratePrimaryVertex(anEvent);
}
```

- **`G4double radioMax = 2.0 * mm;`**<br>
  Declara una variable decimal (`G4double`) con el radio máximo del haz circular ($R = 2\text{ mm}$). Multiplicar por `mm` convierte automáticamente el valor a las unidades internas de Geant4.
- **`G4double r = radioMax * std::sqrt(G4UniformRand());`**<br>
  Para obtener `r` correspondiente a $U_{\mathrm{rand}} \in [0,1]$.
- **`G4double phi = 2.0 * 3.14159265359 * G4UniformRand();`**<br>
  Usa otro `G4UniformRand()` para obtener la dirección angular $\phi$.
- **`G4double x0 = r * std::cos(phi);` y `G4double y0 = r * std::sin(phi);`**<br>
  Transforma las coordenadas polares $(r, \phi)$ en coordenadas cartesianas $(x_0, y_0)$, que son las que necesita Geant4 para ubicar el punto de salida en el plano transversal al haz.
- **`fParticleGun->SetParticlePosition(G4ThreeVector(x0, y0, -12.0 * cm));`**<br>
  Coloca el cañón de partículas en la nueva posición $(x_0, y_0)$ sorteada, a una profundidad $z = -12\text{ cm}$.
- **`fParticleGun->GeneratePrimaryVertex(anEvent);`**<br>
  Ejecuta el disparo: introduce el electrón recién configurado en el evento actual `anEvent` para que Geant4 inicie su seguimiento físico.

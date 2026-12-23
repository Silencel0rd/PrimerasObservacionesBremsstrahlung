\documentclass[11pt, a4paper]{article}
\usepackage[margin=2.2cm]{geometry}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[spanish, es-noshorthands, es-nodecimaldot]{babel}
\usepackage{enumitem}
\setlist[itemize]{label=-}
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{booktabs}
\usepackage{graphicx}
\usepackage{float}
\usepackage{xcolor}
\usepackage{listings}
\usepackage{hyperref}

\definecolor{accent}{RGB}{24, 90, 157}
\definecolor{softbg}{RGB}{244, 247, 251}
\definecolor{codegray}{RGB}{90, 98, 106}

\lstset{
    language=C++,
    basicstyle=\ttfamily\footnotesize,
    backgroundcolor=\color{softbg},
    frame=single,
    rulecolor=\color{accent!40},
    keywordstyle=\color{accent}\bfseries,
    commentstyle=\color{codegray}\itshape,
    breaklines=true,
    showstringspaces=false,
    tabsize=4,
    xleftmargin=0.2cm,
    xrightmargin=0.2cm,
    aboveskip=6pt,
    belowskip=6pt
}

\begin{document}

\begin{center}
    {\LARGE\bfseries\color{accent} Generación Aleatoria Uniforme de un Haz Circular en Geant4}\\[6pt]
    {\large Fundamento matemático, intuición geométrica e implementación en C++}\\[4pt]
    {\small\color{codegray} Proyecto: Estudio de Bremsstrahlung --- INNOVA PHYSICS}
\end{center}
\noindent\textcolor{accent}{\rule{\textwidth}{1.2pt}}
\vspace{8pt}

\section{Planteamiento matemático base}

Área círculo = \(\pi R^2\)

Debe haber la misma densidad de electrones para un radio \(r_1\) que para un radio \(r_2\), para ello
\[
  P(\text{caer dentro de } r) = \frac{\text{Área de radio } r}{\text{Área de radio total } R} = \frac{\pi r^2}{\pi R^2} = \frac{r^2}{R^2}
\]
Es decir, probabilidad de que esté en el área dentro del radio \(r\), con \(0 \le r \le R\).

Nosotros queremos aleatorizar \(P\), pero queremos saber el valor de \(r\):
\[
  P = U_{\mathrm{rand}} = \frac{\pi r^2}{\pi R^2} = \frac{r^2}{R^2} \longrightarrow U_{\mathrm{rand}} \cdot R^2 = r^2 \longrightarrow r = \sqrt{U_{\mathrm{rand}} \cdot R^2} = \sqrt{U_{\mathrm{rand}}} \cdot R
\]

\section{¿Por qué no funciona \texorpdfstring{$r = R \cdot U_{\mathrm{rand}}$}{r = R * Urand}?}

La función \texttt{G4UniformRand()} actúa como una ruleta que devuelve un número decimal cualquiera \(U_{\mathrm{rand}}\) entre \(0\) y \(1\), donde todos los valores tienen exactamente la misma probabilidad de salir.

\begin{itemize}
    \item \textbf{Para el ángulo \(\phi\):} Basta con hacer: \(\phi = 2\pi \cdot U_{\mathrm{rand}}\).
    \item \textbf{Para el radio \(r\):} Anillos concéntricos de igual grosor \textbf{no tienen la misma superficie}. Un anillo cerca del borde tiene un perímetro mucho mayor que uno pegado al centro, por lo que abarca mucha más área.
    \\{Si generaramos las posiciones con \textbf{$r = R \cdot U_{\mathrm{rand}}$}} tendremos mayor densidad en el centro del círculo, entonces la aleatorización no sería uniforme.
\end{itemize} 

\newpage
\section{Esquema gráfico del sorteo aleatorio}

\begin{figure}[H]
    \centering
    \includegraphics[width=0.78\textwidth]{aleat.png}
    \caption{Representación del sorteo aleatorio en coordenadas polares $(r, \phi)$ y su conversión a coordenadas cartesianas $(x_0, y_0)$ dentro del círculo de radio $R = 2\text{ mm}$.}
\end{figure}

\section{Explicación línea por línea del código C++ en Geant4}

Dentro de \texttt{PrimaryGeneratorAction::GeneratePrimaries(G4Event* anEvent)}, el bloque encargado de sortear una posición aleatoria uniforme en el círculo para cada electrón es el siguiente:

\medskip
\noindent\begin{minipage}{\textwidth}
\begin{lstlisting}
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
\end{lstlisting}
\end{minipage}
\medskip

\begin{itemize}
    \item \texttt{G4double radioMax = 2.0 * mm;}\\
    Declara una variable decimal (\texttt{G4double}) con el radio máximo del haz circular (\(R = 2\text{ mm}\)). Multiplicar por \texttt{mm} convierte automáticamente el valor a las unidades internas de Geant4.

    \item \texttt{G4double r = radioMax * std::sqrt(G4UniformRand());}\\
    Para obtener \texttt{r} correspondiente a \(U_{\mathrm{rand}} \in [0,1]\).

    \item \texttt{G4double phi = 2.0 * 3.14159265359 * G4UniformRand();}\\
    Usa otro \texttt{G4UniformRand()} para obtener la dirección angular \(\phi\).

    \item \texttt{G4double x0 = r * std::cos(phi);} \quad y \quad \texttt{G4double y0 = r * std::sin(phi);}\\
    Transforma las coordenadas polares \((r, \phi)\) en coordenadas cartesianas \((x_0, y_0)\), que son las que necesita Geant4 para ubicar el punto de salida en el plano transversal al haz.

    \item \texttt{fParticleGun->SetParticlePosition(G4ThreeVector(x0, y0, -12.0 * cm));}\\
    Coloca el cañón de partículas en la nueva posición \((x_0, y_0)\) sorteada, a una profundidad \(z = -12\text{ cm}\).

    \item \texttt{fParticleGun->GeneratePrimaryVertex(anEvent);}\\
    Ejecuta el disparo: introduce el electrón recién configurado en el evento actual \texttt{anEvent} para que Geant4 inicie su seguimiento físico.
\end{itemize}

\end{document}

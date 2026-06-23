"""
Generación de figuras de perfiles de velocidad de entrada a rampas de emergencia.

Trabajo académico para conocer los cálculos de la velocidad de entrada a rampas
de frenado de emergencia de vehículos pesados, en relación con la norma mexicana.

Por cada rampa se producen dos figuras: una con el modelo de tracción de Rakha
(pesos brutos de 16 t y 27.5 t) y otra con las tres ecuaciones de balance de
energía (Eq. 5, 6 y 7). El color distingue la velocidad de operación inicial y el
estilo de línea distingue la formulación. Cada figura incluye la línea de
referencia de 140 km/h y la leyenda en una franja por debajo del eje horizontal.
"""

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from pathlib import Path

# ---- Rutas ----
BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "speed_profiles_long.csv"
GEOM = BASE / "data" / "ramp_geometry.csv"
OUT = BASE / "figures"
OUT.mkdir(exist_ok=True)

UMBRAL = 140  # km/h, referencia normativa

PALETA = ["#C8252C", "#1a1a1a", "#1f6BB8"]  # V0 baja, media, alta

ESTILO = {
    "Rakha_16t": "-",      # vacío, sólida
    "Rakha_27.5t": "--",   # cargado, punteada
    "Eq5": "-",            # con fricción, sólida
    "Eq6": "-",            # con fricción, sólida
    "Eq7": "--",           # sin fricción, punteada
}
NOMBRE = {
    "Rakha_16t": "16 t",
    "Rakha_27.5t": "27.5 t",
    "Eq5": "Eq. (5)",
    "Eq6": "Eq. (6)",
    "Eq7": "Eq. (7)",
}

df = pd.read_csv(DATA)
geom = pd.read_csv(GEOM).set_index("ramp")


def dibujar(ramp, modelos, nombre_archivo):
    """Dibuja un perfil para una rampa y un grupo de modelos."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sub = df[(df["ramp"] == ramp) & (df["model"].isin(modelos))]

    v0s = sorted(sub["V0_kmh"].unique())
    color_v0 = {v0: PALETA[i] for i, v0 in enumerate(v0s)}

    for modelo in modelos:
        for v0 in v0s:
            curva = sub[(sub["model"] == modelo) & (sub["V0_kmh"] == v0)]
            curva = curva.sort_values("distance_m")
            ax.plot(curva["distance_m"], curva["speed_kmh"],
                    color=color_v0[v0], linestyle=ESTILO[modelo],
                    linewidth=1.4, alpha=0.9)

    xmax = geom.loc[ramp, "length_m"]
    ax.set_xlim(0, xmax)
    ax.axhline(UMBRAL, color="gray", linestyle=":", linewidth=1.1)
    # Etiqueta del umbral situada justo por debajo de la línea para no salir del área
    y0, y1 = ax.get_ylim()
    offset = (y1 - y0) * 0.02
    ax.text(xmax * 0.99, UMBRAL - offset, "140 km/h (NOM-036)",
            color="gray", fontsize=8, ha="right", va="top")

    ax.set_xlabel("Distance (m)")
    ax.set_ylabel("Speed (km/h)")

    ax.set_facecolor("#F0F0F0")
    ax.grid(True, color="white", linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)

    manijas = []
    for modelo in modelos:
        for v0 in v0s:
            manijas.append(Line2D([0], [0], color=color_v0[v0],
                                  linestyle=ESTILO[modelo], linewidth=1.6,
                                  label=f"{NOMBRE[modelo]}, V\u2080={v0}"))
    ncol = len(v0s)
    fig.legend(handles=manijas, loc="lower center", ncol=ncol,
               frameon=False, fontsize=8, bbox_to_anchor=(0.5, -0.04),
               columnspacing=1.5, handlelength=2.2)
    fig.subplots_adjust(bottom=0.30)

    fig.savefig(OUT / nombre_archivo, dpi=300, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


RAMPAS = ["57D-a", "57D-b", "14D-a", "14D-b", "14D-c"]
RAKHA = ["Rakha_16t", "Rakha_27.5t"]
ENERGIA = ["Eq5", "Eq6", "Eq7"]

num = 8
for ramp in RAMPAS:
    dibujar(ramp, RAKHA, f"Figura_{num:02d}_{ramp}_Rakha.png")
    num += 1
    dibujar(ramp, ENERGIA, f"Figura_{num:02d}_{ramp}_energia.png")
    num += 1

print(f"Figuras generadas en: {OUT}")

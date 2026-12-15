
from pathlib import Path
from time import perf_counter
from statistics import median
import multiprocessing
import json

import cupy as cp
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from src.generacion_datos import generar
from src.procesamiento import procesar
from src.procesamiento_gpu import procesar_gpu
from src.benchmark import ejecutar


def main():

    raiz = Path(__file__).resolve().parent
    destino = raiz / "outputs_gpu"
    destino.mkdir(exist_ok=True)

    tamanos = (1000, 10000, 100000)
    intensidad = 150
    repeticiones = 3

    print("=" * 60)
    print("TALLER 2 - GRUPO 7")
    print("COMPARACION CPU Y GPU")
    print("=" * 60)

    propiedades = cp.cuda.runtime.getDeviceProperties(0)

    nombre_gpu = propiedades["name"]

    if isinstance(nombre_gpu, bytes):
        nombre_gpu = nombre_gpu.decode()

    print("GPU:", nombre_gpu)

    df = generar()

    columnas = [
        "promedio",
        "creditos_inscritos",
        "creditos_aprobados",
        "asistencia",
        "interacciones_aula_virtual"
    ]

    print("\nEjecutando pruebas CPU...", flush=True)

    tabla_cpu = ejecutar(
        df,
        destino / "cpu_referencia",
        tamanos=tamanos,
        trabajadores=(2, 4),
        repeticiones=repeticiones,
        intensidad=intensidad
    )

    tabla_cpu["configuracion"] = tabla_cpu["procesos"].map(
        lambda p: "CPU Secuencial" if p == 1
        else f"CPU Paralelo ({p})"
    )

    resultados = []
    validaciones = []
    mediciones = []

    print("\nInicializando GPU...", flush=True)

    # Calentamiento fuera de la medición
    procesar_gpu(
        df.iloc[:1000][columnas].to_numpy().tolist(),
        intensidad
    )

    for n in tamanos:

        print(f"\nProcesando {n:,} registros en GPU")

        bloque = (
            df.iloc[:n][columnas]
            .to_numpy()
            .tolist()
        )

        referencia = np.asarray(
            procesar(bloque, intensidad)
        )

        tiempos = []

        for r in range(repeticiones):

            cp.cuda.Stream.null.synchronize()

            inicio = perf_counter()

            resultado = procesar_gpu(
                bloque,
                intensidad
            )

            tiempo = perf_counter() - inicio

            error = float(
                np.max(np.abs(referencia - resultado))
            )

            consistente = np.allclose(
                referencia,
                resultado,
                rtol=0,
                atol=1e-12
            )

            if not consistente:
                raise RuntimeError(
                    "Resultados CPU y GPU inconsistentes"
                )

            tiempos.append(tiempo)

            mediciones.append({
                "registros": n,
                "repeticion": r + 1,
                "segundos": tiempo
            })

            validaciones.append({
                "registros": n,
                "repeticion": r + 1,
                "consistente": bool(consistente),
                "error_maximo": error
            })

            print(
                f"Prueba {r + 1}: {tiempo:.6f} s",
                flush=True
            )

        tiempo_gpu = median(tiempos)

        tiempo_cpu = tabla_cpu.loc[
            (tabla_cpu["registros"] == n)
            & (tabla_cpu["procesos"] == 1),
            "segundos"
        ].iloc[0]

        resultados.append({
            "metodo": "Paralelo GPU",
            "configuracion": "GPU CUDA",
            "registros": n,
            "segundos": tiempo_gpu,
            "speedup": tiempo_cpu / tiempo_gpu,
            "diferencia_segundos": tiempo_cpu - tiempo_gpu
        })

    tabla_gpu = pd.DataFrame(resultados)

    columnas_finales = [
        "registros",
        "configuracion",
        "segundos",
        "speedup",
        "diferencia_segundos"
    ]

    tabla = pd.concat(
        [
            tabla_cpu[columnas_finales],
            tabla_gpu[columnas_finales]
        ],
        ignore_index=True
    )

    tabla = tabla.sort_values("registros", kind="stable")

    tabla.to_csv(
        destino / "comparacion_cpu_gpu.csv",
        index=False
    )

    pd.DataFrame(validaciones).to_csv(
        destino / "validacion_gpu.csv",
        index=False
    )

    pd.DataFrame(mediciones).to_csv(
        destino / "mediciones_gpu.csv",
        index=False
    )

    informacion = {
        "gpu": nombre_gpu,
        "memoria_gpu_mib": round(
            propiedades["totalGlobalMem"] / 1024**2, 2
        ),
        "version_cupy": cp.__version__,
        "cuda_runtime": cp.cuda.runtime.runtimeGetVersion(),
        "cuda_driver": cp.cuda.runtime.driverGetVersion(),
        "intensidad": intensidad,
        "repeticiones": repeticiones,
        "incluye_transferencias": True
    }

    (destino / "caracteristicas_gpu.json").write_text(
        json.dumps(informacion, indent=4),
        encoding="utf-8"
    )

    orden = [
        "CPU Secuencial",
        "CPU Paralelo (2)",
        "CPU Paralelo (4)",
        "GPU CUDA"
    ]

    for metrica, titulo, archivo in [
        (
            "segundos",
            "Comparacion de tiempos CPU y GPU",
            "comparacion_cpu_gpu.png"
        ),
        (
            "speedup",
            "Factor de aceleracion CPU y GPU",
            "speedup_gpu.png"
        )
    ]:

        grafica = tabla.pivot(
            index="registros",
            columns="configuracion",
            values=metrica
        )

        grafica = grafica.reindex(
            columns=[c for c in orden if c in grafica.columns]
        )

        ax = grafica.plot(
            kind="bar",
            figsize=(11, 6),
            color=["#64748b", "#2563eb", "#38bdf8", "#16a34a"],
            rot=0
        )

        ax.set_title(titulo)
        ax.set_xlabel("Cantidad de registros")
        ax.set_ylabel(
            "Tiempo (s)" if metrica == "segundos"
            else "Speedup"
        )

        if metrica == "speedup":
            ax.axhline(1, linestyle="--", color="gray")

        plt.tight_layout()
        plt.savefig(destino / archivo, dpi=200)
        plt.close()

    print("\n" + "=" * 60)
    print("RESULTADOS FINALES")
    print("=" * 60)

    print(tabla.round(6).to_string(index=False))

    print("\nTodas las validaciones GPU fueron correctas.")
    print("Archivos guardados en outputs_gpu/")


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()

# ejecutar.py
# Crear este archivo en la raíz del proyecto.

from pathlib import Path
import multiprocessing
import sys

import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager


def mostrar_avance(cell, cell_index, **kwargs):
    if cell.cell_type == "code":
        print(f"Ejecutando celda {cell_index + 1}...", flush=True)


def main():
    raiz = Path(__file__).resolve().parent

    notebook = (
        raiz / "notebooks" /
        "comparacion_secuencial_paralela.ipynb"
    )

    outputs = raiz / "outputs"
    outputs.mkdir(exist_ok=True)

    archivo_final = outputs / "analisis_ejecutado.ipynb"

    print("=" * 55)
    print("TALLER PRACTICO 2 - GRUPO 7")
    print("Procesamiento secuencial y paralelo")
    print("=" * 55)
    print("Iniciando ejecución del proyecto...")

    try:
        nb = nbformat.read(notebook, as_version=4)

        kernel = KernelManager(kernel_name="python3")
        kernel.kernel_spec.argv[0] = sys.executable

        cliente = NotebookClient(
            nb,
            timeout=1800,
            kernel_name="python3",
            km=kernel,
            resources={
                "metadata": {"path": str(raiz)}
            },
            on_cell_start=mostrar_avance
        )

        cliente.execute()

        nbformat.write(nb, archivo_final)

        print("\n" + "=" * 55)
        print("PROYECTO EJECUTADO CORRECTAMENTE")
        print("=" * 55)

        print("\nArchivos generados:")

        for archivo in sorted(outputs.iterdir()):
            print(f" - {archivo.name}")

        print("\nRESULTADOS DEL EXPERIMENTO:")

        import pandas as pd

        tabla = pd.read_csv(
            outputs / "comparacion_tiempos.csv"
        )

        print(tabla.round(4).to_string(index=False))

        print("\nValidación de resultados:")

        validacion = pd.read_csv(
            outputs / "validacion_resultados.csv"
        )

        print(
            "Resultados consistentes:",
            validacion["consistente"].all()
        )

        print("\nProceso finalizado correctamente.")

    except Exception as error:
        print(f"\nERROR: {error}")
        sys.exit(1)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()

import cupy as cp


def procesar_gpu(bloque, repeticiones=150):

    datos = cp.asarray(bloque, dtype=cp.float64)

    promedio = datos[:, 0]
    inscritos = datos[:, 1]
    aprobados = datos[:, 2]
    asistencia = datos[:, 3]
    interacciones = datos[:, 4]

    riesgo = 100 * (
        0.4 * (1 - promedio / 10)
        + 0.3 * (1 - aprobados / inscritos)
        + 0.2 * (1 - asistencia / 100)
        + 0.1 * (1 - cp.minimum(interacciones / 100, 1))
    )

    x = riesgo / 100

    for _ in range(repeticiones):
        x = (cp.sin(x) + 1) / 2

    resultado = cp.stack((riesgo, x), axis=1)

    cp.cuda.Stream.null.synchronize()

    return cp.asnumpy(resultado)

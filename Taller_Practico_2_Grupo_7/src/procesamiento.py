import math

def procesar(bloque, repeticiones):
    salida=[]
    for promedio, inscritos, aprobados, asistencia, interacciones in bloque:
        riesgo=100*(.4*(1-promedio/10)+.3*(1-aprobados/inscritos)+.2*(1-asistencia/100)+.1*(1-min(interacciones/100,1)))
        x=riesgo/100
        for _ in range(repeticiones):
            x=(math.sin(x)+1)/2
        salida.append((riesgo,x))
    return salida

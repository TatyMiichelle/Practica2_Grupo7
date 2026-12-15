import numpy as np
import pandas as pd

def generar(n=100000, semilla=42):
    r=np.random.default_rng(semilla)
    inscritos=r.integers(12,31,n)
    return pd.DataFrame({'estudiante_id':np.arange(1,n+1),'periodo':r.choice(['2025-I','2025-II','2026-I','2026-II'],n),'carrera':r.choice(['Administración','Derecho','Economía','Enfermería','Ingeniería de Software'],n),'creditos_inscritos':inscritos,'creditos_aprobados':(inscritos*r.uniform(.3,1,n)).astype(int),'promedio':r.uniform(0,10,n).round(2),'asistencia':r.uniform(0,100,n).round(2),'interacciones_aula_virtual':r.integers(0,151,n)})

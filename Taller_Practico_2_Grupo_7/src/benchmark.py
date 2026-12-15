from concurrent.futures import ProcessPoolExecutor
from time import perf_counter
from statistics import median
from pathlib import Path
import os, platform, json, hashlib, sys
import numpy as np
import pandas as pd
from src.procesamiento import procesar

def ejecutar(df, destino, tamanos=(1000,10000,100000), trabajadores=(2,4), repeticiones=3, intensidad=150):
    destino=Path(destino); destino.mkdir(parents=True,exist_ok=True)
    disponibles=os.cpu_count() or 1
    if hasattr(os,'sched_getaffinity'): disponibles=len(os.sched_getaffinity(0))
    trabajadores=[p for p in trabajadores if 1<p<=disponibles]
    if not trabajadores: raise RuntimeError('Se requieren al menos dos CPU lógicas disponibles para la comparación propuesta.')
    filas=[]; resumen=[]; validaciones=[]
    for n in tamanos:
        bloque=df.iloc[:n][['promedio','creditos_inscritos','creditos_aprobados','asistencia','interacciones_aula_virtual']].to_numpy().tolist()
        referencia=procesar(bloque,intensidad)
        tiempos={p:[] for p in [1]+trabajadores}
        for r in range(repeticiones):
            orden=[1]+trabajadores
            if r%2: orden=orden[::-1]
            for p in orden:
                inicio=perf_counter()
                if p==1: resultado=procesar(bloque,intensidad)
                else:
                    partes=[bloque[i*n//p:(i+1)*n//p] for i in range(p)]
                    with ProcessPoolExecutor(max_workers=p) as pool:
                        resultado=[x for parte in pool.map(procesar,partes,[intensidad]*p) for x in parte]
                tiempo=perf_counter()-inicio
                error=float(np.max(np.abs(np.asarray(resultado)-np.asarray(referencia))))
                ok=len(resultado)==n and np.allclose(resultado,referencia,rtol=0,atol=1e-12)
                assert ok, 'Resultados inconsistentes'
                huella=hashlib.sha256(np.asarray(resultado,dtype='<f8').tobytes()).hexdigest()
                filas.append(dict(registros=n,procesos=p,repeticion=r+1,segundos=tiempo))
                validaciones.append(dict(registros=n,procesos=p,repeticion=r+1,consistente=bool(ok),error_maximo=error,sha256=huella))
                tiempos[p].append(tiempo)
        base=median(tiempos[1])
        for p,ts in tiempos.items():
            t=median(ts); s=base/t
            resumen.append(dict(metodo='Secuencial' if p==1 else 'Paralelo CPU',registros=n,procesos=p,segundos=t,diferencia_segundos=base-t,speedup=s,eficiencia_pct=100*s/p,observacion='Referencia' if p==1 else ('Mejora medida' if s>1.05 else 'Mejora marginal' if s>=.95 else 'Mayor tiempo')))
    tabla=pd.DataFrame(resumen)
    tabla.to_csv(destino/'comparacion_tiempos.csv',index=False)
    pd.DataFrame(filas).to_csv(destino/'resultados_repeticiones.csv',index=False)
    pd.DataFrame(validaciones).to_csv(destino/'validacion_resultados.csv',index=False)
    (destino/'caracteristicas_entorno.json').write_text(json.dumps(dict(sistema=platform.platform(),procesador=platform.processor() or platform.machine(),cpu_logicas=disponibles,python=sys.version,numpy=np.__version__,pandas=pd.__version__,intensidad=intensidad,repeticiones=repeticiones,sha256_datos=hashlib.sha256(df.to_csv(index=False).encode()).hexdigest()),indent=2),encoding='utf-8')
    return tabla

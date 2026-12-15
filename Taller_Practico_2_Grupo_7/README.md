# Taller práctico 2 — Grupo 7
Lorraine Gavilanes, Irene Lozano y Tatiana Tipán.

## Windows (PowerShell)
Desde la raíz del proyecto:
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m jupyter notebook
```
Abrir notebooks/comparacion_secuencial_paralela.ipynb y ejecutar las celdas en orden. Mantener ENTORNO="local". Si Jupyter usa otro kernel, seleccionar el entorno creado. Guardar el notebook ejecutado.

## EC2 (opcional)
Crear un repositorio privado y subir el proyecto sin credenciales. Clonar mediante acceso autorizado (SSH si ya está configurado). Desde la raíz:
```bash
lscpu
free -h
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```
Si venv no está disponible, usar el entorno Python autorizado existente o Docker; no modificar IAM. Copiar el notebook como notebooks/comparacion_aws.ipynb y cambiar ENTORNO a "aws" en esa copia. Ejecutar:
```bash
.venv/bin/python -m jupyter nbconvert --to notebook --execute notebooks/comparacion_aws.ipynb --output analisis_ejecutado.ipynb --output-dir outputs_aws --ExecutePreprocessor.timeout=1800
```
Conservar los CSV y JSON de outputs_aws. Si S3 no permite escritura, conservar resultados en GitHub mediante acceso autorizado. No contratar recursos adicionales. Detener EC2 al terminar si corresponde y está autorizado.

## Evidencias
Capturar entorno, datos, piloto, tabla final, validación, gráficas y repositorio. Comparar SHA256 de datos y resultados por tamaño entre entornos; diferencias de hardware impiden atribuir mejoras exclusivamente a cloud. Registrar CPU, RAM, tipo de instancia y condiciones de carga. Completar conclusión e informe de 1–2 páginas después de medir. No publicar llaves PEM ni credenciales.

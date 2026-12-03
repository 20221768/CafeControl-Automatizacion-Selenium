# CaféControl - Automatización con Selenium y Python

## Requisitos
- Python 3.10 o superior.
- Google Chrome actualizado.
- Conexión a Internet la primera vez para instalar dependencias.

## 1. Instalar dependencias
Abre una terminal en esta carpeta y ejecuta:

```bash
python -m venv .venv
```

En Windows:
```bash
.venv\Scripts\activate
```

En macOS/Linux:
```bash
source .venv/bin/activate
```

Luego:
```bash
pip install -r requirements.txt
```



## 2. Iniciar la aplicación
Desde la carpeta principal del proyecto, abre otra terminal y ejecuta:

```bash
python -m http.server 8000
```

La aplicación estará disponible en:
http://127.0.0.1:8000/index.html

Manténer esa terminal abierta mientras se ejecutan las pruebas.

## 3. Ejecutar las pruebas
En la terminal donde está activado el entorno virtual:

```bash
pytest --html=reporte_cafecontrol.html --self-contained-html

----------------------------- o usar -------------------------------

pytest -v --html=reporte_cafecontrol.html --self-contained-html
```



## 4. Evidencias
- Las capturas PNG se guardan automáticamente en `evidencias/`.
- El reporte HTML se genera como `reporte_cafecontrol.html` e incluye las capturas asociadas a cada escenario.

## 5. Notas

- El proyecto base usa almacenamiento del navegador y credenciales de demostración. 
- Los nombres de las pruebas corresponden a HU-01 hasta HU-05 documentadas en Jira.

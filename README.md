# Papi CLI · Papiweb

Presentación web estática de Papi CLI y cliente de chat local en Python para OpenRouter.

## Sitio web en GitHub Pages

La página de inicio es `index.html` y utiliza la intro y los GIF que están en este repositorio.
Para publicarla:

1. Sube los archivos del proyecto a la rama `main`.
2. En GitHub, abre **Settings → Pages**.
3. En **Build and deployment**, elige **Deploy from a branch**, la rama `main` y la carpeta `/(root)`, y guarda.

GitHub Pages solo sirve la página estática. No ejecuta Python ni realiza llamadas a OpenRouter.
La clave API no debe incluirse en HTML ni subirse al repositorio.

## Ejecutar la CLI localmente

Requiere Python, las dependencias del proyecto y una clave de OpenRouter configurada en el equipo local.
Instala las dependencias, incluido el cliente OpenAI usado para conectar con OpenRouter, desde la raíz del proyecto:

```bash
python -m pip install -r requirements.txt
```

En macOS/Linux, define la clave y ejecuta:

```bash
export OPENROUTER_API_KEY="TU_CLAVE"
python router.py
```

En Windows PowerShell:

```powershell
$env:OPENROUTER_API_KEY = "TU_CLAVE"
python router.py
```

Al iniciar, la CLI abre la intro Papiweb y espera mensajes en la terminal. Escribe `salir` para
terminar, `/intro` para volver a abrir la intro, `/model` para cambiar de modelo o `/save` para
guardar la última respuesta.

No publiques `openrouterenv.txt`: es un archivo local opcional que la CLI puede leer como
alternativa a la variable de entorno.

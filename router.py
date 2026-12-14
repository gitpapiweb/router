# Papiweb desarrollos informáticos
from openai import OpenAI
import atexit
import ctypes
import importlib.util
import os
import subprocess
import sys
from ctypes import wintypes
from datetime import datetime
from pathlib import Path
import re

directorio_script = Path(__file__).resolve().parent
intro_path = directorio_script / "papiweb-intro.html"
intro_launcher = directorio_script / "intro_window.py"
archivo_env = directorio_script / "openrouterenv.txt"
intro_process = None


def cargar_api_key():
    api_key = os.getenv("OPENROUTER_API_KEY")
    if api_key and api_key.strip():
        return api_key.strip()

    if archivo_env.is_file():
        for linea in archivo_env.read_text(encoding="utf-8-sig").splitlines():
            linea = linea.strip()
            if not linea or linea.startswith("#") or "=" not in linea:
                continue

            nombre, valor = linea.split("=", 1)
            nombre = nombre.strip()
            if nombre.startswith("$env:"):
                nombre = nombre[5:].strip()
            if nombre != "OPENROUTER_API_KEY":
                continue

            valor = valor.strip()
            if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
                valor = valor[1:-1]
            if valor:
                return valor

    return None


def tamano_y_posicion_intro():
    ancho, alto = 380, 340
    x = y = None

    if os.name == "nt":
        rectangulo = wintypes.RECT()
        ventana_consola = ctypes.windll.kernel32.GetConsoleWindow()
        if (
            not ventana_consola
            or not ctypes.windll.user32.IsWindowVisible(ventana_consola)
        ):
            ventana_consola = ctypes.windll.user32.GetForegroundWindow()
        if (
            ventana_consola
            and ctypes.windll.user32.IsWindowVisible(ventana_consola)
            and ctypes.windll.user32.GetWindowRect(
                ventana_consola, ctypes.byref(rectangulo)
            )
        ):
            ancho_consola = rectangulo.right - rectangulo.left
            alto_consola = rectangulo.bottom - rectangulo.top
            ancho = min(420, max(300, ancho_consola // 3))
            alto = min(380, max(280, int(alto_consola * 0.44)))
            x = rectangulo.right - ancho - 20
            y = rectangulo.top + 40

    return ancho, alto, x, y


def abrir_intro():
    global intro_process

    if not intro_path.is_file():
        print(f"\nNo se encontró la intro: {intro_path}\n")
        return

    if not intro_launcher.is_file():
        print(f"\nNo se encontró el lanzador de la intro: {intro_launcher}\n")
        return

    if importlib.util.find_spec("webview") is None:
        print("\nFalta pywebview. Instálalo con: pip install -r requirements.txt\n")
        return

    if intro_process is not None and intro_process.poll() is None:
        return

    ancho, alto, x, y = tamano_y_posicion_intro()
    argumentos = [
        sys.executable,
        str(intro_launcher),
        str(intro_path),
        str(ancho),
        str(alto),
        "" if x is None else str(x),
        "" if y is None else str(y),
    ]
    opciones = {"cwd": str(directorio_script)}
    if os.name == "nt":
        opciones["creationflags"] = subprocess.CREATE_NO_WINDOW
    intro_process = subprocess.Popen(argumentos, **opciones)


def cerrar_intro():
    if intro_process is not None and intro_process.poll() is None:
        intro_process.terminate()


atexit.register(cerrar_intro)


abrir_intro()

# 1. Configuración de la API
api_key = cargar_api_key()
if not api_key:
    raise RuntimeError(
        "No se encontró OPENROUTER_API_KEY en el entorno ni en "
        f"{archivo_env.name}."
    )

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
)

# 2. Inicializamos el historial con las instrucciones del sistema
historial = [
    {"role": "system", "content": "Eres un asistente útil, amable y directo."}
]

opciones_modelo = {
    "1": "meta/muse-ember-1.1:free",
    "2": "nvidia/nemotron-3-ultra-550b-a55b",
}
alias_modelo = {
    "meta/muse-ember-1.1": opciones_modelo["1"],
}
modelo_actual = opciones_modelo["1"]


def resolver_modelo(seleccion):
    seleccion = seleccion.strip()
    if seleccion in opciones_modelo:
        return opciones_modelo[seleccion]
    if seleccion in opciones_modelo.values():
        return seleccion
    return alias_modelo.get(seleccion.lower())


carpeta_salida = Path("generated_code")
carpeta_salida.mkdir(exist_ok=True)

ultima_respuesta = None


def extension_por_lenguaje(lenguaje):
    extensiones = {
        "python": ".py", "py": ".py",
        "javascript": ".js", "js": ".js",
        "typescript": ".ts", "ts": ".ts",
        "html": ".html", "css": ".css", "json": ".json",
        "java": ".java", "cpp": ".cpp", "c": ".c",
        "csharp": ".cs", "cs": ".cs", "go": ".go",
        "rust": ".rs", "bash": ".sh", "sh": ".sh",
        "sql": ".sql", "powershell": ".ps1",
    }
    return extensiones.get(lenguaje.lower(), ".txt")


def guardar_bloques(respuesta):
    bloques = re.findall(
        r"```([^\n`]*)\n(.*?)```",
        respuesta,
        flags=re.DOTALL,
    )
    guardados = []
    marca_tiempo = datetime.now().strftime("%Y%m%d_%H%M%S")

    for indice, (lenguaje, codigo) in enumerate(bloques, start=1):
        extension = extension_por_lenguaje(lenguaje.strip())
        nombre = f"{marca_tiempo}_{indice}{extension}"
        ruta = carpeta_salida / nombre
        ruta.write_text(codigo.rstrip() + "\n", encoding="utf-8")
        guardados.append(str(ruta))

    return guardados


print("Chat iniciado. Escribe 'salir' o 'exit' para terminar.")
print("Escribe '/save' para guardar la última respuesta completa.")
print("Escribe '/intro' para volver a abrir la intro Papiweb.\n")
print(f"Modelo inicial: {modelo_actual}. Escribe '/model' para cambiarlo.\n")

# 3. Bucle continuo de conversación
while True:
    # Pedir entrada al usuario
    usuario_input = input("Tú: ")

    # Condición de salida
    if usuario_input.strip().lower() in ["salir", "exit", "quit"]:
        print("¡Hasta luego!")
        break

    if usuario_input.strip().lower() == "/save":
        if ultima_respuesta is None:
            print("\nAún no hay una respuesta para guardar.\n")
            continue

        marca_tiempo = datetime.now().strftime("%Y%m%d_%H%M%S")
        ruta = carpeta_salida / f"respuesta_{marca_tiempo}.txt"
        ruta.write_text(ultima_respuesta + "\n", encoding="utf-8")
        print(f"\nRespuesta completa guardada en: {ruta}\n")
        continue

    if usuario_input.strip().lower() == "/intro":
        abrir_intro()
        continue

    if not usuario_input.strip():
        continue

    partes_comando = usuario_input.strip().split(maxsplit=1)
    if partes_comando[0].lower() == "/model":
        print("\nModelos disponibles:")
        for numero, identificador in opciones_modelo.items():
            print(f"{numero}. {identificador}")
        seleccion = (
            partes_comando[1].strip()
            if len(partes_comando) > 1
            else input("Elige 1 o 2: ").strip()
        )
        nuevo_modelo = resolver_modelo(seleccion)
        if nuevo_modelo:
            modelo_actual = nuevo_modelo
            print(f"Modelo seleccionado: {modelo_actual}\n")
        else:
            print("Selección no válida; el modelo actual sigue siendo "
                  f"{modelo_actual}.\n")
        continue

    # Guardar tu mensaje en el historial
    historial.append({"role": "user", "content": usuario_input})

    try:
        # Enviar TODO el historial a la API para que tenga memoria
        response = client.chat.completions.create(
            model=modelo_actual,
            messages=historial,
            temperature=0.7
        )

        # Extraer la respuesta de la IA
        respuesta_ia = response.choices[0].message.content
        ultima_respuesta = respuesta_ia
        print(f"\nIA: {respuesta_ia}\n")

        archivos_guardados = guardar_bloques(respuesta_ia)
        if archivos_guardados:
            print("Bloques de código guardados:")
            for archivo in archivos_guardados:
                print(f"- {archivo}")
            print()

        # Guardar la respuesta de la IA en el historial para el siguiente turno
        historial.append({"role": "assistant", "content": respuesta_ia})

    except Exception as e:
        print(f"\n[Error al conectar con la API]: {e}\n")
        # Si hubo un error, borramos tu último mensaje del historial para no desincronizarlo
        historial.pop()
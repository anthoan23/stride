"""Descarga la imagen principal de cada par cosechado a data/images/.

Cada archivo se guarda como images/{product_template_id}.jpg (la ruta que
la BD ya referencia en producto_imagen con orden 0). Omite los que ya
existen, reintenta los fallos y deja data/imagenes_fallidas.txt con lo que
quedó pendiente para reintentar.
"""

import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

CATALOGO = Path("data/goat_catalogo.jsonl")
IMAGENES = Path("data/images")
FALLIDOS = Path("data/imagenes_fallidas.txt")


def descargar(tarea):
    template_id, url = tarea
    destino = IMAGENES / f"{template_id}.jpg"
    if destino.exists() and destino.stat().st_size > 0:
        return None
    for _ in range(3):
        try:
            peticion = urllib.request.Request(
                url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(peticion, timeout=30) as r:
                datos = r.read()
            if len(datos) > 500:
                destino.write_bytes(datos)
                return None
        except Exception:
            pass
    return template_id


def main():
    IMAGENES.mkdir(parents=True, exist_ok=True)
    tareas = []
    for linea in CATALOGO.read_text(encoding="utf-8").splitlines():
        if not linea.strip():
            continue
        f = json.loads(linea)
        url = f.get("main_picture_url") or f.get("grid_picture_url")
        if url and f.get("template_id") is not None:
            tareas.append((f["template_id"], url))
    print(f"tareas de descarga: {len(tareas)}")

    fallidos = []
    done = 0
    with ThreadPoolExecutor(max_workers=24) as pool:
        futuros = {pool.submit(descargar, t): t for t in tareas}
        for futuro in as_completed(futuros):
            resultado = futuro.result()
            done += 1
            if resultado:
                fallidos.append(resultado)
            if done % 1000 == 0:
                print(f"  {done}/{len(tareas)} procesados, "
                      f"{len(fallidos)} fallidos")
    FALLIDOS.write_text("\n".join(map(str, fallidos)), encoding="utf-8")
    print(f"COMPLETO: {len(tareas) - len(fallidos)} imágenes en {IMAGENES} "
          f"| fallidas: {len(fallidos)} → {FALLIDOS}")


if __name__ == "__main__":
    main()

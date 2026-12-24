"""Convierte el HTML de Stitch 'resultados' en la plantilla buscar.html.

Cablea a datos reales: sidebar con grupos (categoría, color, marca,
material, precio, género), chips de filtros activos, select de orden,
grid de productos y paginación.
"""

import re
from pathlib import Path

ORIGEN = Path("data/stitch_ref/resultados.html")
DESTINO = Path("backend/app/templates/buscar.html")

t = ORIGEN.read_text(encoding="utf-8")

# ── 1. Navegación ──
t = t.replace('href="#">Inicio', 'href="/">Inicio')
t = t.replace('href="#">Buscar', 'href="/buscar"')
t = t.replace('href="#guardados"', 'href="/guardados"')
t = t.replace('href="#quiz"', 'href="/quiz"')
t = t.replace('href="#">', 'href="/catalogo"')

# ── 2. Title block ──
t = re.sub(
    r'(<h1 class="font-display-lg text-\[72px\][^>]*>)[\s\S]*?(</h1>)',
    r'\1        Resultados para\n'
    '        <span class="italic text-primary font-medium">“{{ texto }}”</span>\n        \\2',
    t, count=1)
t = re.sub(
    r'(<p class="font-body-sm text-body-sm text-on-surface-variant">\s*)[^<{]*(</p>)',
    r'\1<strong class="text-on-surface">{{ total }}</strong> pares encontrados\n      \\2',
    t, count=1)

# ── 3. Search bar → formulario ──
t = t.replace('placeholder="Busca por modelo, marca o estilo..." type="text"/>',
              'name="q" value="{{ texto }}" placeholder="Busca por modelo, marca o estilo..." type="text"/>')
t = t.replace(
    '<div class="bg-surface-container-lowest border border-outline-variant/70 rounded-lg p-2 flex items-center gap-2">',
    '<form action="/buscar" method="get" class="bg-surface-container-lowest border '
    'border-outline-variant/70 rounded-lg p-2 flex items-center gap-2">', 1)
t = re.sub(
    r'(placeholder:text-outline" type="text"/>\s*</div>\s*<button[^>]*>\s*Buscar\s*</button>\s*</div>)',
    r'\1\n</form>', t, count=1)


def grupo(nombre_html: str, opciones_jinja: str) -> None:
    """Sustituye el bloque de opciones de un grupo del sidebar por Jinja."""
    global t
    patron = (
        r'(<button class="w-full flex items-center justify-between mb-3 group" '
        r'onclick="toggleGroup\(this\)" type="button">\s*<span class="[^"]*">'
        + nombre_html + r'[\s\S]*?</button>\s*)<div class="space-y-2\.5">[\s\S]*?</div>'
    )
    t = re.sub(patron, r'\1' + opciones_jinja, t, count=1)


grupo("Categoría", '''<div class="space-y-2.5">
{% for nombre, n in categorias %}
<a class="flex items-center justify-between cursor-pointer {{ 'opacity-50' if not n }}" href="{{ filtros | dictmerge({'categoria': nombre if filtros.get('categoria') != nombre else None, 'pagina': None}) }}">
<span class="flex items-center gap-2.5">
<span class="w-4 h-4 rounded inline-block {{ 'bg-primary' if filtros.get('categoria') == nombre else 'border border-outline-variant' }}"></span>
<span class="font-body-sm text-body-sm {{ 'text-on-surface font-medium' if filtros.get('categoria') == nombre else 'text-on-surface-variant' }}">{{ nombre }}</span>
</span>
<span class="font-label-sm text-label-sm text-on-surface-variant">{{ n }}</span>
</a>
{% endfor %}
</div>''')

grupo("Color", '''<div class="space-y-2.5">
{% for nombre, hexa, n in colores %}
<a class="flex items-center justify-between cursor-pointer {{ 'opacity-50' if not n }}" href="{{ filtros | dictmerge({'color': nombre if filtros.get('color') != nombre else None, 'pagina': None}) }}">
<span class="flex items-center gap-2.5">
<span class="w-4 h-4 rounded inline-block border border-outline-variant" style="background: {{ hexa }}; {{ 'outline: 2px solid #98421c; outline-offset: 1px;' if filtros.get('color') == nombre }}"></span>
<span class="font-body-sm text-body-sm {{ 'text-on-surface font-medium' if filtros.get('color') == nombre else 'text-on-surface-variant' }}">{{ nombre | capitalize }}</span>
</span>
<span class="font-label-sm text-label-sm text-on-surface-variant">{{ n }}</span>
</a>
{% endfor %}
</div>''')

grupo("Marca", '''<div class="space-y-2.5">
{% for nombre, n in marcas %}
<a class="flex items-center justify-between cursor-pointer {{ 'opacity-50' if not n }}" href="{{ filtros | dictmerge({'marca': nombre if filtros.get('marca') != nombre else None, 'pagina': None}) }}">
<span class="flex items-center gap-2.5">
<span class="w-4 h-4 rounded inline-block {{ 'bg-primary' if filtros.get('marca') == nombre else 'border border-outline-variant' }}"></span>
<span class="font-body-sm text-body-sm {{ 'text-on-surface font-medium' if filtros.get('marca') == nombre else 'text-on-surface-variant' }}">{{ nombre }}</span>
</span>
<span class="font-label-sm text-label-sm text-on-surface-variant">{{ n }}</span>
</a>
{% endfor %}
</div>''')

grupo("Material", '''<div class="space-y-2.5">
{% for nombre, n in materiales %}
<a class="flex items-center justify-between cursor-pointer {{ 'opacity-50' if not n }}" href="{{ filtros | dictmerge({'material': nombre if filtros.get('material') != nombre else None, 'pagina': None}) }}">
<span class="flex items-center gap-2.5">
<span class="w-4 h-4 rounded inline-block {{ 'bg-primary' if filtros.get('material') == nombre else 'border border-outline-variant' }}"></span>
<span class="font-body-sm text-body-sm {{ 'text-on-surface font-medium' if filtros.get('material') == nombre else 'text-on-surface-variant' }}">{{ nombre | capitalize }}</span>
</span>
<span class="font-label-sm text-label-sm text-on-surface-variant">{{ n }}</span>
</a>
{% endfor %}
</div>''')

grupo("Precio", '''<form action="/buscar" method="get" class="flex items-center gap-2">
{% for clave, valor in filtros.items() if clave not in ('precio_max', 'pagina') %}
<input type="hidden" name="{{ clave }}" value="{{ valor }}"/>
{% endfor %}
<input name="precio_max" type="number" min="1" value="{{ filtros.get('precio_max', '') }}"
placeholder="200" class="flex-1 py-2 px-3 bg-surface border border-outline-variant/60
rounded-lg font-body-sm text-body-sm focus:outline-none focus:border-primary-container"/>
<button type="submit" class="px-3 py-2 rounded-lg bg-on-surface text-surface font-label-md
text-label-md hover:bg-primary-container transition-colors">Ir</button>
</form>''')

grupo("Género", '''<div class="space-y-2.5">
{% for nombre, n in generos %}
<a class="flex items-center justify-between cursor-pointer {{ 'opacity-50' if not n }}" href="{{ filtros | dictmerge({'genero': nombre if filtros.get('genero') != nombre else None, 'pagina': None}) }}">
<span class="flex items-center gap-2.5">
<span class="w-4 h-4 rounded inline-block {{ 'bg-primary' if filtros.get('genero') == nombre else 'border border-outline-variant' }}"></span>
<span class="font-body-sm text-body-sm {{ 'text-on-surface font-medium' if filtros.get('genero') == nombre else 'text-on-surface-variant' }}">{{ nombre }}</span>
</span>
<span class="font-label-sm text-label-sm text-on-surface-variant">{{ n }}</span>
</a>
{% endfor %}
</div>''')

# ── Chips activos reales ──
chips = '''<div class="flex flex-wrap items-center gap-2 mb-5">
{% for clave, etiqueta in [('categoria', 'Categoría'), ('color', 'Color'), ('marca', 'Marca'), ('material', 'Material'), ('genero', 'Género'), ('etiqueta', 'Estilo')] %}
{% if filtros.get(clave) %}
{% set sin_este = filtros | dictmerge({clave: None, 'pagina': None}) %}
<span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-surface-container-lowest border border-outline-variant/70 font-label-md text-label-md text-on-surface">
{{ etiqueta }}: {{ filtros.get(clave) }}
<a aria-label="Quitar filtro" class="text-on-surface-variant hover:text-primary ml-0.5" href="{{ sin_este }}">×</a>
</span>
{% endif %}
{% endfor %}
{% if filtros.get('precio_max') %}
{% set sin_precio = filtros | dictmerge({'precio_max': None, 'pagina': None}) %}
<span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-surface-container-lowest border border-outline-variant/70 font-label-md text-label-md text-on-surface">
Precio ≤ {{ filtros.get('precio_max') }} €
<a aria-label="Quitar filtro" class="text-on-surface-variant hover:text-primary ml-0.5" href="{{ sin_precio }}">×</a>
</span>
{% endif %}
</div>'''
t = re.sub(
    r'(<div class="flex flex-wrap items-center gap-2 mb-5">)[\s\S]*?(</div>\s*<!-- Sort Row)',
    r'\1' + chips + r'\n\2', t, count=1)

# ── Sort row ──
sort_row = '''<div class="flex items-center justify-between pb-4 mb-6 border-b border-outline-variant/50">
<span class="font-body-sm text-body-sm text-on-surface-variant">{{ total }} pares</span>
<form action="/buscar" method="get" class="flex items-center gap-2">
<input type="hidden" name="q" value="{{ texto }}"/>
{% for clave, valor in filtros.items() if clave not in ('orden', 'pagina') %}
<input type="hidden" name="{{ clave }}" value="{{ valor }}"/>
{% endfor %}
<select name="orden" onchange="this.submit()" class="inline-flex px-3.5 py-1.5 bg-surface-container-lowest
border border-outline-variant/70 rounded-lg font-label-md text-label-md text-on-surface
focus:outline-none focus:border-primary-container">
{% for valor, texto in [('nombre', 'A–Z'), ('precio-asc', 'Precio ↑'), ('precio-desc', 'Precio ↓'), ('nuevos', 'Más nuevos')] %}
<option value="{{ valor }}" {{ 'selected' if filtros.get('orden', 'nombre') == valor }}>Ordenar por: {{ texto }}</option>
{% endfor %}
</select>
<noscript><button type="submit" class="px-3.5 py-1.5 rounded-lg bg-on-surface text-surface font-label-md text-label-md">Aplicar</button></noscript>
</form>
</div>'''
t = re.sub(
    r'(<div class="flex items-center justify-between pb-4 mb-6 border-b border-outline-variant/50">)[\s\S]*?(</div>\s*<!-- Product Grid)',
    sort_row + r'\n\2', t, count=1)

# ── Grid con productos reales ──
card = '''<article class="group bg-surface-container-lowest border border-outline-variant/60 rounded-xl p-4 flex flex-col hover:border-primary/60 transition-colors">
<div class="relative aspect-square bg-surface-container-low rounded-lg mb-4 flex items-center justify-center overflow-hidden">
{% if p.imagen %}
<img alt="{{ p.nombre }}" loading="lazy" class="w-full h-full object-cover transition-transform duration-300 group-hover:scale-[1.03]" src="/imagen/{{ p.imagen }}"/>
{% else %}
<span class="material-symbols-outlined text-[40px] text-outline-variant">image</span>
{% endif %}
</div>
<p class="font-label-sm text-label-sm tracking-[0.08em] text-on-surface-variant mb-1">{{ p.marca | upper }}</p>
<h2 class="font-headline-sm text-headline-sm text-on-surface mb-1 truncate">
<a href="/producto/{{ p.id }}">{{ p.nombre }}</a>
</h2>
<p class="font-body-sm text-body-sm text-on-surface-variant mb-4">{{ p.colorway }}{% if p.material %} · {{ p.material }}{% endif %}</p>
<div class="flex items-baseline justify-between pt-3 border-t border-outline-variant/35">
<span class="font-label-lg text-label-lg text-on-surface">{{ '%.2f'|format(p.precio) }} €</span>
<span class="font-label-sm text-label-sm text-outline">{{ p.categoria }}</span>
</div>
</article>'''
t = re.sub(
    r'(<!-- Product Grid: 4 columns x 3 rows \(12 cards\) -->\s*<div class="grid grid-cols-4 gap-6">)[\s\S]*?(</div>\s*</div>\s*</div>\s*</main>)',
    r'\1\n{% for p in productos %}\n' + card + '\n{% endfor %}\n\\2', t, count=1)

# ── Paginación ──
paginacion = '''{% if paginas > 1 %}
<nav class="mt-12 flex flex-col items-center gap-3">
<div class="flex flex-wrap items-center gap-2 justify-center">
{% if pagina > 1 %}
{% set a = {'q': texto, 'pagina': pagina - 1} %}
<a class="inline-flex items-center gap-2.5 px-5 py-2.5 border border-outline-variant/80 rounded-lg font-label-lg text-label-lg text-on-surface hover:border-primary hover:text-primary transition-colors duration-200" href="{{ a }}">← Anterior</a>
{% endif %}
{% for n in range(1, paginas + 1) if n <= 2 or n > paginas - 2 or (n >= pagina - 2 and n <= pagina + 2) %}
{% if n == pagina %}
<span class="w-10 h-10 grid place-items-center rounded-lg bg-on-surface text-surface font-label-md text-label-md font-semibold">{{ n }}</span>
{% else %}
{% set a = {'q': texto, 'pagina': n} %}
<a class="w-10 h-10 grid place-items-center rounded-lg font-label-md text-label-md border border-outline-variant/60 hover:border-primary hover:text-primary transition-colors" href="{{ a }}">{{ n }}</a>
{% endif %}
{% endfor %}
{% if pagina < paginas %}
{% set a = {'q': texto, 'pagina': pagina + 1} %}
<a class="inline-flex items-center gap-2.5 px-7 py-3 border border-outline-variant/80 rounded-lg font-label-lg text-label-lg text-on-surface hover:border-primary hover:text-primary transition-colors duration-200" href="{{ a }}">
<span>Siguiente</span>
<span class="material-symbols-outlined text-[18px]">arrow_forward</span>
</a>
{% endif %}
</div>
<span class="font-body-sm text-body-sm text-on-surface-variant">Mostrando {{ productos | length }} de {{ total }} pares</span>
</nav>
{% endif %}'''
t = re.sub(
    r'(<!-- Bottom Pagination / Load More -->\s*<div class="mt-12 flex flex-col items-center gap-3">)[\s\S]*?(</div>\s*</div>\s*</div>\s*</main>)',
    r'\1\n' + paginacion + r'\n\2', t, count=1)

# ── Créditos ──
t = t.replace("StockX vía Packet", "Datos de GOAT")

DESTINO.write_text(t, encoding="utf-8")
print(f"buscar.html escrito: {len(t)} chars")
print("checks: categorias=" + str("{% for nombre, n in categorias %}" in t),
      "productos=" + str("{% for p in productos %}" in t),
      "paginacion=" + str("Mostrando {{ productos | length }}" in t))

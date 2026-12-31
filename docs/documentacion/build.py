#!/usr/bin/env python
"""
Genera docs/documentacion/index.html, la documentación del proyecto en un solo archivo HTML.

Qué sale del código (siempre al día):
  - modelo de datos: tablas, columnas, claves y restricciones, leídas de los modelos de Django;
  - diagrama entidad-relación;
  - referencia de la API, leída del esquema OpenAPI que genera la propia API;
  - cifras (tablas, endpoints, versiones).
Qué es texto escrito a mano: las secciones de docs/documentacion/src/*.html y el registro de cambios
(docs/documentacion/changelog.json).

Uso (desde la raíz del repositorio):
    apps/api/.venv/bin/python docs/documentacion/build.py
"""
from __future__ import annotations

import html
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
API_DIR = ROOT / "apps" / "api"

# --------------------------------------------------------------------------- Django
sys.path.insert(0, str(API_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
os.environ["DJANGO_DEBUG"] = "true"  # la documentación también describe las herramientas de desarrollo
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")  # no se conecta a ninguna base de datos

import django  # noqa: E402

django.setup()

from django.apps import apps  # noqa: E402
from django.utils import translation  # noqa: E402

translation.activate("es-mx")

PROJECT_APPS = [
    ("access", "Acceso"),
    ("fleet", "Flota"),
    ("trips", "Recorridos"),
    ("tracking", "Seguimiento"),
    ("content", "Contenido ambiental"),
]

esc = html.escape


def inline_code(text: str) -> str:
    """Escapa el texto y convierte `así` en <code>así</code>."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(text))


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


# --------------------------------------------------------------------------- modelo de datos
PG_TYPES = {
    "BigAutoField": "bigint", "AutoField": "integer", "BigIntegerField": "bigint", "IntegerField": "integer",
    "PositiveIntegerField": "integer", "PositiveSmallIntegerField": "smallint", "SmallIntegerField": "smallint",
    "BooleanField": "boolean", "DateField": "date", "DateTimeField": "timestamptz", "TimeField": "time",
    "FloatField": "double precision", "TextField": "text", "ForeignKey": "bigint", "OneToOneField": "bigint",
}

CONSTRAINT_NOTES = {
    "zone_coordinates_both_or_none": "Latitud y longitud se llenan las dos o ninguna.",
    "zone_coordinates_in_range": "Coordenadas dentro de rango (latitud ±90, longitud ±180).",
    "route_zone_unique_zone": "Una zona aparece una sola vez en una ruta.",
    "route_zone_unique_order": "El orden es único dentro de la ruta. Diferida: permite reordenar en una transacción.",
    "route_zone_minutes_positive": "Los minutos promedio son mayores que cero.",
    "schedule_unique_route_weekday": "Un solo horario por ruta y día de la semana.",
    "schedule_end_after_start": "La hora de fin es posterior a la de inicio.",
    "assignment_unique_unit_date": "Una unidad tiene una sola asignación por día.",
    "assignment_unique_operator_date": "Un operador tiene una sola asignación por día.",
    "trip_unique_unit_date": "Un recorrido por unidad y día.",
    "trip_one_open_per_unit": "Una unidad no puede tener dos recorridos abiertos (activo o en pausa) a la vez.",
    "trip_finished_after_started": "El fin del recorrido no puede ser anterior a su inicio.",
    "position_unique_trip_time": "Reenviar un lote de posiciones no las duplica.",
    "position_in_range": "Coordenadas dentro de rango.",
    "dropoff_coordinates_both_or_none": "Latitud y longitud se llenan las dos o ninguna.",
    "trips_date_status_idx": "Acelera las consultas del tablero (recorridos de un día por estado).",
    "positions_recorded_at_idx": "Acelera el borrado por antigüedad.",
}


def db_type(field) -> str:
    internal = field.get_internal_type()
    if internal in ("CharField", "SlugField", "EmailField"):
        return f"varchar({field.max_length})"
    if internal == "DecimalField":
        return f"numeric({field.max_digits},{field.decimal_places})"
    return PG_TYPES.get(internal, internal)


def model_info():
    """Lista de tablas del proyecto con sus columnas y restricciones."""
    result = []
    for label, module_name in PROJECT_APPS:
        for model in apps.get_app_config(label).get_models():
            meta = model._meta
            columns = []
            for f in meta.concrete_fields:
                key = []
                if f.primary_key:
                    key.append("PK")
                if f.is_relation:
                    target = f.related_model._meta
                    key.append(f"FK → {target.db_table}.{target.pk.column} ({f.remote_field.on_delete.__name__})")
                elif f.unique and not f.primary_key:
                    key.append("único")
                desc = str(f.verbose_name).capitalize() if not f.primary_key else "Identificador"
                if f.help_text:
                    desc += f". {str(f.help_text)}"
                columns.append({
                    "name": f.column, "type": db_type(f), "null": f.null, "key": key, "desc": desc,
                    "is_fk": f.is_relation, "ref": f.related_model._meta.db_table if f.is_relation else None,
                    "is_pk": f.primary_key,
                })
            cons = []
            for c in meta.constraints:
                if c.__class__.__name__ == "UniqueConstraint":
                    kind = "ÚNICA" + (" parcial" if c.condition is not None else "")
                    detail = ", ".join(c.fields)
                else:
                    kind, detail = "CHECK", ""
                cons.append({"name": c.name, "kind": kind, "detail": detail, "note": CONSTRAINT_NOTES.get(c.name, "")})
            for idx in meta.indexes:
                cons.append({"name": idx.name, "kind": "ÍNDICE", "detail": ", ".join(idx.fields),
                             "note": CONSTRAINT_NOTES.get(idx.name, "")})
            doc = (model.__doc__ or "").strip().split("\n")[0] if model.__doc__ else ""
            if doc.startswith(model.__name__ + "("):
                doc = ""
            result.append({
                "module": module_name, "label": label, "name": model.__name__, "table": meta.db_table,
                "doc": doc, "columns": columns, "constraints": cons,
            })
    return result


def render_model_section(models) -> str:
    out = []
    for label, module_name in PROJECT_APPS:
        mine = [m for m in models if m["label"] == label]
        out.append(f'<h3 id="datos-{label}">Módulo {esc(module_name)}</h3>')
        for m in mine:
            out.append(f'<div class="table-card" id="tabla-{m["table"]}">')
            out.append(f'<h4><code>{m["table"]}</code></h4>')
            if m["doc"]:
                out.append(f'<p class="muted">{inline_code(m["doc"])}</p>')
            out.append('<table><thead><tr><th>Columna</th><th>Tipo</th><th>Nulo</th><th>Clave</th><th>Descripción</th></tr></thead><tbody>')
            for c in m["columns"]:
                key = "<br>".join(esc(k) for k in c["key"])
                out.append(
                    f'<tr><td><code>{esc(c["name"])}</code></td><td><code>{esc(c["type"])}</code></td>'
                    f'<td>{"sí" if c["null"] else "no"}</td><td>{key}</td><td>{esc(c["desc"])}</td></tr>'
                )
            out.append("</tbody></table>")
            if m["constraints"]:
                out.append('<table class="compact"><thead><tr><th>Restricción o índice</th><th>Tipo</th><th>Campos</th><th>Qué garantiza</th></tr></thead><tbody>')
                for c in m["constraints"]:
                    out.append(
                        f'<tr><td><code>{esc(c["name"])}</code></td><td>{esc(c["kind"])}</td>'
                        f'<td>{esc(c["detail"])}</td><td>{esc(c["note"])}</td></tr>'
                    )
                out.append("</tbody></table>")
            out.append("</div>")
    return "\n".join(out)


def render_er(models) -> str:
    """Diagrama entidad-relación en SVG. Las tablas de contenido no se relacionan con las demás y se omiten."""
    by_table = {m["table"]: m for m in models if m["label"] != "content"}
    grid = [
        ["auth_tokens"],
        ["users", "routes", "units", "zones"],
        ["assignments", "schedules", "trips", "route_zones"],
        ["trip_progress", "incidents", "positions", "last_positions"],
    ]
    # Una tabla nueva sin lugar asignado se agrega en filas extra, para no romper la generación.
    placed = {t for row in grid for t in row}
    extra = [t for t in by_table if t not in placed]
    for i in range(0, len(extra), 4):
        grid.append(extra[i:i + 4])
    BOX_W, ROW_H, HEAD_H, PAD, GAP_X, GAP_Y, MARGIN = 250, 17, 28, 8, 60, 50, 20
    heights = {t: HEAD_H + ROW_H * len(by_table[t]["columns"]) + PAD for t in by_table}
    pos = {}
    y = MARGIN
    for row in grid:
        row_h = max(heights[t] for t in row)
        for i, t in enumerate(row):
            pos[t] = (MARGIN + i * (BOX_W + GAP_X), y)
        y += row_h + GAP_Y
    width = MARGIN * 2 + 4 * BOX_W + 3 * GAP_X
    height = y - GAP_Y + MARGIN

    def center(t):
        x0, y0 = pos[t]
        return x0 + BOX_W / 2, y0 + heights[t] / 2

    svg = [f'<svg class="diagram" viewBox="0 0 {width} {height}" role="img" aria-label="Diagrama entidad-relación">']
    svg.append('<defs><marker id="erdot" markerWidth="8" markerHeight="8" refX="4" refY="4"><circle cx="4" cy="4" r="3" fill="#2E8B57"/></marker></defs>')
    seen = set()
    for t, m in by_table.items():
        for c in m["columns"]:
            if c["is_fk"] and c["ref"] in by_table and (t, c["ref"]) not in seen:
                seen.add((t, c["ref"]))
                (x1, y1), (x2, y2) = center(t), center(c["ref"])
                svg.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#2E8B57" stroke-width="1.6" opacity=".55" marker-end="url(#erdot)"/>')
    for t, m in by_table.items():
        x0, y0 = pos[t]
        h = heights[t]
        svg.append(f'<g><rect x="{x0}" y="{y0}" width="{BOX_W}" height="{h}" rx="6" fill="#fff" stroke="#1B5E3F" stroke-width="1.5"/>')
        svg.append(f'<path d="M{x0} {y0 + HEAD_H} V{y0 + 6} a6 6 0 0 1 6 -6 H{x0 + BOX_W - 6} a6 6 0 0 1 6 6 V{y0 + HEAD_H} Z" fill="#1B5E3F"/>')
        svg.append(f'<text x="{x0 + 10}" y="{y0 + 19}" fill="#fff" font-weight="700" font-size="13">{esc(t)}</text>')
        for i, c in enumerate(m["columns"]):
            cy = y0 + HEAD_H + ROW_H * i + 13
            weight = "700" if c["is_pk"] else "400"
            color = "#2E8B57" if c["is_fk"] else "#1d2b24"
            tag = "PK " if c["is_pk"] else ("FK " if c["is_fk"] else "")
            svg.append(f'<text x="{x0 + 10}" y="{cy}" font-size="11.5" font-weight="{weight}" fill="{color}">{tag}{esc(c["name"])}</text>')
            svg.append(f'<text x="{x0 + BOX_W - 10}" y="{cy}" font-size="10.5" text-anchor="end" fill="#6b7a72">{esc(c["type"])}</text>')
        svg.append("</g>")
    svg.append("</svg>")
    return "\n".join(svg)


# --------------------------------------------------------------------------- API
def openapi_schema() -> dict:
    from drf_spectacular.generators import SchemaGenerator

    return SchemaGenerator().get_schema(request=None, public=True)


def _resolve(node, comps):
    while isinstance(node, dict) and "$ref" in node:
        node = comps[node["$ref"].split("/")[-1]]
    return node


def _type_of(node, comps) -> str:
    node = dict(node)
    if "allOf" in node and len(node["allOf"]) == 1:
        inner = _resolve(node["allOf"][0], comps)
        node = {**inner, **{k: v for k, v in node.items() if k != "allOf"}}
    node = _resolve(node, comps)
    if "enum" in node:
        return " | ".join(str(v) for v in node["enum"])
    t = node.get("type", "object")
    if t == "array":
        return f'lista de {_type_of(node.get("items", {}), comps)}'
    fmt = node.get("format")
    return f"{t} ({fmt})" if fmt else t


def flatten(schema, comps, prefix="", required=None, depth=0):
    """Convierte un esquema OpenAPI en filas (campo, tipo, obligatorio, descripción)."""
    rows = []
    schema = _resolve(schema, comps)
    if "allOf" in schema and len(schema["allOf"]) == 1:
        schema = _resolve(schema["allOf"][0], comps)
    if schema.get("type") == "array":
        return flatten(schema.get("items", {}), comps, prefix + "[]", None, depth)
    props = schema.get("properties", {})
    req = set(schema.get("required", []))
    for name, p in props.items():
        pr = _resolve(p, comps)
        if "allOf" in p and len(p["allOf"]) == 1:
            pr = {**_resolve(p["allOf"][0], comps), **{k: v for k, v in p.items() if k != "allOf"}}
        nullable = pr.get("nullable") or p.get("nullable")
        type_text = _type_of(p, comps) + (", puede ser nulo" if nullable else "")
        desc = pr.get("description") or p.get("description", "")
        if desc.lstrip().startswith("* `"):  # lista de opciones autogenerada: ya se muestra en el tipo
            desc = ""
        if pr.get("readOnly") or p.get("readOnly"):
            desc = (desc + " Solo lectura.").strip()
        rows.append((prefix + name, type_text, name in req, desc))
        child = pr
        if child.get("type") == "array":
            item = _resolve(child.get("items", {}), comps)
            if item.get("properties") and depth < 3:
                rows += flatten(item, comps, prefix + name + "[].", None, depth + 1)
        elif child.get("properties") and depth < 3:
            rows += flatten(child, comps, prefix + name + ".", None, depth + 1)
    return rows


def schema_block(schema, comps) -> str:
    """Tabla de campos de un esquema. Si es una lista, lo dice y describe sus elementos."""
    node = _resolve(schema, comps)
    note = ""
    if node.get("type") == "array":
        note = "<p class='muted'>La respuesta es una lista. Cada elemento tiene estos campos:</p>"
        node = node.get("items", {})
    return note + _rows_table(flatten(node, comps))


def _rows_table(rows, headers=("Campo", "Tipo", "Obligatorio", "Descripción")) -> str:
    if not rows:
        return ""
    out = ["<table class='compact'><thead><tr>" + "".join(f"<th>{h}</th>" for h in headers) + "</tr></thead><tbody>"]
    for name, typ, req, desc in rows:
        out.append(f"<tr><td><code>{esc(name)}</code></td><td>{esc(typ)}</td><td>{'sí' if req else 'no'}</td><td>{esc(desc)}</td></tr>")
    out.append("</tbody></table>")
    return "".join(out)


ACCESS_BY_TAG = {
    "Público": ("Sin sesión", "public"),
    "Operador": ("Sesión de operador", "operator"),
    "Gestión": ("Sesión de gestor (el tablero también admite administrador)", "admin"),
}
TAG_ORDER = ["Acceso", "Público", "Operador", "Gestión"]
STATUS_TEXT = {"200": "Correcto", "201": "Creado", "202": "Aceptado", "204": "Sin contenido"}


def render_api(schema) -> tuple[str, int]:
    comps = schema.get("components", {}).get("schemas", {})
    ops = []
    for path, methods in schema["paths"].items():
        for method, op in methods.items():
            if method not in ("get", "post", "put", "patch", "delete"):
                continue
            ops.append((path, method, op))
    by_tag: dict[str, list] = {t: [] for t in TAG_ORDER}
    for path, method, op in ops:
        by_tag.setdefault(op.get("tags", ["Otros"])[0], []).append((path, method, op))

    out = []
    for tag in TAG_ORDER:
        group = by_tag.get(tag, [])
        if not group:
            continue
        out.append(f'<h3 id="api-{slug(tag)}">{esc(tag)}</h3>')
        for path, method, op in sorted(group, key=lambda g: (g[0], g[1])):
            if tag == "Acceso":
                access = "Sin sesión" if path.endswith("/login") else "Cualquier sesión"
            else:
                access = ACCESS_BY_TAG[tag][0]
            out.append(f'<div class="endpoint" id="op-{slug(method + path)}">')
            out.append(f'<div class="endpoint-head"><span class="verb verb-{method}">{method.upper()}</span> <code>{esc(path)}</code></div>')
            out.append(f'<p><strong>{esc(op.get("summary", ""))}</strong> <span class="badge">{esc(access)}</span></p>')
            params = op.get("parameters", [])
            if params:
                rows = [(p["name"], f'{p["in"]}: {_type_of(p.get("schema", {}), comps)}', p.get("required", False),
                         p.get("description", "")) for p in params]
                out.append("<h5>Parámetros</h5>" + _rows_table(rows, ("Nombre", "Dónde y tipo", "Obligatorio", "Descripción")))
            body = op.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema")
            if body:
                out.append("<h5>Cuerpo de la petición</h5>" + schema_block(body, comps))
            for code, resp in op.get("responses", {}).items():
                if not code.startswith("2"):
                    continue
                content = resp.get("content", {}).get("application/json", {}).get("schema")
                out.append(f'<h5>Respuesta {code} <span class="muted">{STATUS_TEXT.get(code, "")}</span></h5>')
                if content:
                    out.append(schema_block(content, comps))
                else:
                    out.append("<p class='muted'>Sin cuerpo.</p>")
            out.append("</div>")
    return "\n".join(out), len(ops)


# --------------------------------------------------------------------------- registro de cambios
def render_changelog() -> tuple[str, str]:
    entries = json.loads((HERE / "changelog.json").read_text(encoding="utf-8"))
    out = []
    for e in entries:
        out.append(f'<div class="release"><h3>Versión {esc(e["version"])} <span class="muted">· {esc(e["date"])}</span></h3>')
        out.append(f'<p><strong>{esc(e["title"])}</strong></p><ul>')
        out += [f"<li>{item}</li>" for item in e["items"]]  # los elementos pueden llevar <code>
        out.append("</ul></div>")
    return "\n".join(out), entries[0]["version"]


# --------------------------------------------------------------------------- plantilla
CSS = (HERE / "style.css").read_text(encoding="utf-8")


def web_versions() -> dict[str, str]:
    """Versiones instaladas de la interfaz web, leídas de package-lock.json."""
    lock = json.loads((ROOT / "apps" / "web" / "package-lock.json").read_text(encoding="utf-8"))["packages"]

    def version(name: str) -> str:
        return lock.get(f"node_modules/{name}", {}).get("version", "?")

    return {
        "web_react": version("react"),
        "web_typescript": version("typescript"),
        "web_vite": version("vite"),
        "web_query": version("@tanstack/react-query"),
        "web_router": version("react-router-dom"),
        "web_leaflet": version("leaflet"),
        "web_pwa": version("vite-plugin-pwa"),
        "web_openapi": version("openapi-typescript"),
    }


def build() -> None:
    import rest_framework
    import drf_spectacular

    models = model_info()
    schema = openapi_schema()
    api_html, n_ops = render_api(schema)
    changelog_html, version = render_changelog()
    n_tables = len(models)

    values = {
        "version": version,
        "n_tables": str(n_tables),
        "n_ops": str(n_ops),
        "n_modules": str(len(PROJECT_APPS)),
        "django_version": django.get_version(),
        "drf_version": rest_framework.VERSION,
        "spectacular_version": drf_spectacular.__version__,
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}",
        "today": date.today().isoformat(),
    }
    values.update(web_versions())
    generated = {
        "er": render_er(models),
        "data-model": render_model_section(models),
        "api": api_html,
        "changelog": changelog_html,
    }

    parts = []
    for path in sorted((HERE / "src").glob("*.html")):
        text = path.read_text(encoding="utf-8")
        for key, val in generated.items():
            text = text.replace(f"<!--GEN:{key}-->", val)
        for key, val in values.items():
            text = text.replace("{{" + key + "}}", val)
        parts.append(text)
    body = "\n".join(parts)

    # Índice lateral a partir de los títulos de sección (h2) y subsección (h3 con id)
    toc = []
    for m in re.finditer(r'<h2 id="([^"]+)">(.*?)</h2>', body, re.S):
        toc.append(f'<a class="toc-h2" href="#{m.group(1)}">{re.sub("<[^>]+>", "", m.group(2))}</a>')
    toc_html = "\n".join(toc)

    page = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Camión Recolector: documentación del proyecto</title>
<style>{CSS}</style>
</head>
<body>
<nav class="sidebar" aria-label="Índice">
  <div class="brand"><span class="brand-mark">♻</span> Camión Recolector<small>Documentación v{values["version"]}</small></div>
  {toc_html}
</nav>
<main>
<header class="doc-header">
  <p class="eyebrow">Documentación del proyecto</p>
  <h1>Plataforma web para el seguimiento del camión de basura</h1>
  <p class="lead">Referencia técnica y funcional de todo lo que incluye el proyecto: arquitectura, reglas de negocio, base de datos, API, operación y entregables.</p>
  <dl class="meta">
    <div><dt>Versión</dt><dd>{values["version"]}</dd></div>
    <div><dt>Generado</dt><dd>{values["today"]}</dd></div>
    <div><dt>Backend</dt><dd>Python {values["python_version"]} · Django {values["django_version"]}</dd></div>
    <div><dt>Base de datos</dt><dd>PostgreSQL 16</dd></div>
  </dl>
</header>
{body}
<footer class="doc-footer">
  Este documento se genera con <code>docs/documentacion/build.py</code>. Las secciones de modelo de datos, API y cifras salen del código;
  el resto está en <code>docs/documentacion/src/</code>. No lo edites a mano: cambia la fuente y vuelve a generarlo.
</footer>
</main>
<script>
(function () {{
  var links = document.querySelectorAll('.sidebar a');
  var map = {{}};
  links.forEach(function (a) {{ map[a.getAttribute('href').slice(1)] = a; }});
  var obs = new IntersectionObserver(function (entries) {{
    entries.forEach(function (e) {{
      if (e.isIntersecting && map[e.target.id]) {{
        links.forEach(function (a) {{ a.classList.remove('active'); }});
        map[e.target.id].classList.add('active');
      }}
    }});
  }}, {{ rootMargin: '-10% 0px -80% 0px' }});
  document.querySelectorAll('main h2[id]').forEach(function (h) {{ obs.observe(h); }});
}})();
</script>
</body>
</html>
"""
    out = HERE / "index.html"
    out.write_text(page, encoding="utf-8")
    print(f"Escrito {out.relative_to(ROOT)} ({len(page) // 1024} KB): {n_tables} tablas, {n_ops} operaciones de API, versión {version}")


if __name__ == "__main__":
    build()

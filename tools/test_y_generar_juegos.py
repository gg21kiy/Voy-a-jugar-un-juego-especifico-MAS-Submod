#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de verificación y generación automática de JUEGOS.md para:
  Voy a Jugar un Juego Específico (Submod para Monika After Story)

Uso:
  python3 tools/test_y_generar_juegos.py              # Solo ejecuta pruebas y auditoría
  python3 tools/test_y_generar_juegos.py --generar-md # Ejecuta pruebas y regenera JUEGOS.md
"""

import argparse
import ast
import datetime
import os
import random
import re
import sys
import textwrap

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RPY_PATH = os.path.join(ROOT_DIR, "game", "Submods", "VoyAJugarAUnJuegoEspecifico.rpy")
JUEGOS_MD_PATH = os.path.join(ROOT_DIR, "JUEGOS.md")
REPO_URL = "https://github.com/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod"


def extraer_bloque_modulo(rpy_text):
    """Extrae el bloque `init -5 python in mas_juego_especifico:` del archivo .rpy."""
    lines = rpy_text.splitlines()
    start = None
    for idx, line in enumerate(lines):
        if line.strip() == "init -5 python in mas_juego_especifico:":
            start = idx + 1
            break
    if start is None:
        raise RuntimeError("No se encontró el bloque `init -5 python in mas_juego_especifico:`.")

    collected = []
    for line in lines[start:]:
        if line and not line.startswith(" ") and not line.startswith("\t"):
            break
        collected.append(line)
    return textwrap.dedent("\n".join(collected))


def auditar_compatibilidad_renpy6(rpy_text):
    """Audita reglas críticas para Ren'Py 6.99.12.4 (Python 2.7) usado por MAS."""
    errores = []
    lines = rpy_text.splitlines()

    # 1. Prohibido `python:` multilínea dentro de `screen` (Ren'Py 6.99.12.4 no lo soporta)
    en_screen = False
    for idx, line in enumerate(lines, 1):
        if re.match(r"^screen\s+\w+", line):
            en_screen = True
            continue
        if en_screen and line and not line.startswith(" ") and not line.startswith("#"):
            en_screen = False
        if en_screen and re.match(r"^\s+python\s*:", line):
            errores.append("L{}: `python:` dentro de `screen` no es compatible con Ren'Py 6.99.12.4 (usa `$`).".format(idx))

    # 2. Prohibido `[var!q]` (añadido en Ren'Py 7.3+), `re.fullmatch` (Python 3.4+), f-strings
    for idx, line in enumerate(lines, 1):
        if "!q]" in line:
            errores.append("L{}: `[...!q]` no existe en Ren'Py 6.99.12.4.".format(idx))
        if "re.fullmatch" in line:
            errores.append("L{}: `re.fullmatch` no existe en Python 2.7.".format(idx))

    # 3. Verificar AST del bloque Python principal (sin f-strings, walrus ni anotaciones)
    mod_code = extraer_bloque_modulo(rpy_text)
    tree = ast.parse(mod_code, filename="mas_juego_especifico")
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            errores.append("Se encontró una f-string en el bloque Python (incompatible con Python 2.7).")
        if hasattr(ast, "NamedExpr") and isinstance(node, ast.NamedExpr):
            errores.append("Se encontró operador walrus `:=` (incompatible con Python 2.7).")
        if isinstance(node, ast.FunctionDef) and node.returns is not None:
            errores.append("Función `{}` usa anotaciones de tipo (incompatible con Python 2.7).".format(node.name))

    return errores


def cargar_modulo(rpy_text):
    code = extraer_bloque_modulo(rpy_text)
    ns = {}
    exec(compile(code, RPY_PATH, "exec"), ns)
    return ns


class DummyPersistent(object):
    def __init__(self):
        self._mas_juegos_historial = {}
        self._mas_juegos_recientes = []
        self._mas_juego_brb_modo = "ask"
        self._mas_juego_mostrar_selector = True


def ejecutar_pruebas(ns):
    fallos = []

    def check(cond, msg):
        if not cond:
            fallos.append(msg)

    catalogo = ns["CATALOGO_JUEGOS"]
    categorias = ns["CATEGORIAS"]
    retornos_cat = ns["RETORNOS_CATEGORIA"]
    buscar = ns["buscar_juego"]
    escapar = ns["escapar_texto_renpy"]
    obtener_despedida = ns["obtener_dialogo_despedida"]
    obtener_retorno = ns["obtener_dialogo_retorno"]
    registrar = ns["registrar_partida"]
    estadisticas = ns["obtener_estadisticas"]
    limpiar = ns["limpiar_historial"]
    ciclar = ns["ciclar_modo_brb"]
    calc_min = ns["calcular_minutos_brb"]

    cat_ids = {c[0] for c in categorias}
    seen_ids = set()
    exp_re = re.compile(r"^[1-7][a-z]{3,6}$")
    rng = random.Random(42)

    # 1. Integridad del catálogo
    for juego in catalogo:
        jid = juego["id"]
        check(jid not in seen_ids, "ID duplicado: {}".format(jid))
        seen_ids.add(jid)
        check(juego["category"] in cat_ids, "Categoría inválida en {}: {}".format(jid, juego["category"]))
        check(len(juego["aliases"]) > 0, "Sin alias en {}".format(jid))
        check(len(juego["dialogues"]) > 0, "Sin diálogos en {}".format(jid))

        for var in juego["dialogues"]:
            check(len(var) > 0, "Variación vacía en {}".format(jid))
            for exp, texto in var:
                check(exp_re.match(exp) is not None, "Expresión inválida en {}: {}".format(jid, exp))
                check("%%" not in texto, "Doble %% sin formato en diálogo de {}: {}".format(jid, texto))

        if juego.get("return_lines"):
            for var in juego["return_lines"]:
                for exp, texto in var:
                    check(exp_re.match(exp) is not None, "Expresión de retorno inválida en {}: {}".format(jid, exp))
                    try:
                        _ = texto % {"juego": "Test"}
                    except Exception as exc:
                        fallos.append("Error formateando return_lines de {}: {}".format(jid, exc))

        # Cada alias (normal y exacto) debe resolver al propio juego
        for alias in tuple(juego["aliases"]) + tuple(juego.get("exact_aliases", ())):
            res = buscar(alias)
            check(
                res is not None and res["id"] == jid,
                "Alias {!r} de `{}` resolvió a `{}`".format(alias, jid, res["id"] if res else None),
            )

        # El diálogo de despedida debe devolverse correctamente
        d = obtener_despedida(juego, rng)
        check(len(d) > 0, "obtener_dialogo_despedida vacío para {}".format(jid))

    # 2. Integridad de retornos por categoría
    for cid in cat_ids:
        check(cid in retornos_cat and len(retornos_cat[cid]) > 0, "Falta RETORNOS_CATEGORIA para {}".format(cid))
        for var in retornos_cat[cid]:
            for exp, texto in var:
                check(exp_re.match(exp) is not None, "Expresión inválida en RETORNOS_CATEGORIA[{}]: {}".format(cid, exp))
                try:
                    _ = texto % {"juego": "Test"}
                except Exception as exc:
                    fallos.append("Error formateando RETORNOS_CATEGORIA[{}]: {}".format(cid, exc))

    # 3. Casos de regresión críticos (colisiones de v1.5.0, acentos, puntuación)
    casos_esperados = [
        ("Dark Souls", "soulslike"),
        ("Dark Souls 3", "soulslike"),
        ("GTA Vice City", "gta_vc"),
        ("GTA VC", "gta_vc"),
        ("GTA: Vice City", "gta_vc"),
        ("GTA V", "gta_5"),
        ("GTA 5", "gta_5"),
        ("GTA San Andreas", "gta_sa"),
        ("GTA SA", "gta_sa"),
        ("GTA Online", "gta_online"),
        ("GTAO", "gta_online"),
        ("Grand Theft Auto", "gta"),
        ("GTA IV", "gta"),
        ("GTA 6", "gta"),
        ("Pokémon", "pokemon"),
        ("Pokémon Esmeralda", "pokemon"),
        ("Reto Pokémon Nuzlocke", "nuzlocke"),
        ("Pokémon Nuzlocke", "nuzlocke"),
        ("Garry's Mod", "gmod"),
        ("Garry’s Mod", "gmod"),
        ("Counter-Strike", "cs_valorant"),
        ("Counter-Strike 2", "cs_valorant"),
        ("CS:GO", "cs_valorant"),
        ("CS2", "cs_valorant"),
        ("Plants vs. Zombies", "pvz"),
        ("Five Nights at Freddy's", "fnaf"),
        ("FNAF: Security Breach", "fnaf_sb"),
        ("FNAF SB", "fnaf_sb"),
        ("Resident Evil 4", "re4"),
        ("RE4", "re4"),
        ("RE 4", "re4"),
        ("Resident Evil 2", "resident_evil"),
        ("Zelda: Tears of the Kingdom", "zelda_totk"),
        ("The Legend of Zelda: Tears of the Kingdom", "zelda_totk"),
        ("Zelda TOTK", "zelda_totk"),
        ("The Legend of Zelda: Breath of the Wild", "zelda"),
        ("Super Mario 64", "sm64"),
        ("SM64CoopDX", "sm64"),
        ("Super Mario Odyssey", "mario"),
        ("Mario Kart 8", "mario"),
        ("EA Sports FC 25", "fifa_fc"),
        ("FC 25", "fifa_fc"),
        ("FIFA 23", "fifa_fc"),
        ("Asphalt 8", "asphalt_8"),
        ("Asphalt 9", "asphalt"),
        ("Asphalt Legends", "asphalt"),
        ("Honkai: Star Rail", "gacha_hoyoverse"),
        ("Star Rail", "gacha_hoyoverse"),
        ("HSR", "gacha_hoyoverse"),
        ("Geometry Dash Meltdown", "gd_spinoff"),
        ("GD SubZero", "gd_spinoff"),
        ("GD", "geometry_dash"),
        ("Baldur's Gate 3", "baldurs_gate"),
        ("Friday Night Funkin'", "fnf"),
        ("Half-Life 2", "half_life"),
        ("Doki Doki Literature Club Plus", "ddlc"),
        ("ARK: Survival Evolved", "rust_ark"),
        ("Rust", "rust_ark"),
        ("Call of Duty: Warzone", "cod"),
        ("COD Black Ops", "cod"),
        ("Rec Room", "rec_room"),
        ("RR", "rec_room"),
    ]
    for entrada, esperado in casos_esperados:
        res = buscar(entrada)
        obtenido = res["id"] if res else None
        check(
            obtenido == esperado,
            "Entrada {!r}: esperado `{}`, obtenido `{}`".format(entrada, esperado, obtenido),
        )

    # 4. Trampas de falsos positivos (NO deben coincidir con ningún juego)
    falsos_positivos = [
        "",
        "   ",
        "Batman: Arkham Knight",
        "Darkest Dungeon",
        "Lost Ark",
        "Dragon Ball Sparking Zero",
        "Code Vein",
        "Poultry Simulator",
        "Trust",
        "Uncharted 4",
        "God of War",
        "Risk of Rain 2",
        "Dead by Daylight",
        "Overcooked 2",
    ]
    for entrada in falsos_positivos:
        res = buscar(entrada)
        check(
            res is None,
            "Falso positivo con {!r}: coincidió erróneamente con `{}`".format(entrada, res["id"] if res else None),
        )

    # 4b. Verificar nombres canónicos específicos para entradas agrupadas
    buscar_con_nombre = ns["buscar_juego_con_nombre"]
    nombres_esperados = [
        ("dark souls", "Dark Souls"),
        ("elden ring", "Elden Ring"),
        ("lol", "League of Legends"),
        ("vava", "Valorant"),
        ("cs2", "Counter-Strike 2"),
        ("cs:go", "CS:GO"),
        ("sm64coopdx", "SM64CoopDX"),
        ("star rail", "Honkai: Star Rail"),
        ("fc 25", "EA Sports FC 25"),
        ("gta vc", "GTA Vice City"),
        ("ark", "ARK"),
        ("rust", "Rust"),
    ]
    for entrada, nombre_esp in nombres_esperados:
        _j, nom = buscar_con_nombre(entrada)
        check(
            nom == nombre_esp,
            "Nombre mostrado para {!r}: esperado {!r}, obtenido {!r}".format(entrada, nombre_esp, nom),
        )

    # 5. Escape de etiquetas Ren'Py
    check(
        escapar("Juego [Beta] {color=#fff}") == "Juego [[Beta] {{color=#fff}",
        "Falló escapar_texto_renpy",
    )

    # 6. Historial, estadísticas, ciclado BRB y protección de reloj
    p = DummyPersistent()
    check(registrar("Minecraft", p) == 1, "Primer registro debería devolver 1")
    check(registrar("Minecraft", p) == 2, "Segundo registro debería devolver 2")
    check(registrar("Dark Souls", p) == 1, "Registro de Dark Souls debería devolver 1")
    check(p._mas_juegos_recientes == ["Dark Souls", "Minecraft"], "Orden de recientes incorrecto")
    total, fav, veces = estadisticas(p)
    check((total, fav, veces) == (3, "Minecraft", 2), "Estadísticas incorrectas: {}".format((total, fav, veces)))
    limpiar(p)
    check(estadisticas(p) == (0, None, 0), "limpiar_historial no limpió correctamente")

    ciclar(p)
    check(p._mas_juego_brb_modo == "random", "Ciclo BRB 1 debería ser random")
    ciclar(p)
    check(p._mas_juego_brb_modo == "never", "Ciclo BRB 2 debería ser never")
    ciclar(p)
    check(p._mas_juego_brb_modo == "ask", "Ciclo BRB 3 debería volver a ask")

    futuro = datetime.datetime.now() + datetime.timedelta(hours=2)
    check(calc_min(futuro) == 0.0, "calcular_minutos_brb debe proteger contra deltas negativos")
    pasado = datetime.datetime.now() - datetime.timedelta(minutes=45)
    mins = calc_min(pasado)
    check(44.5 <= mins <= 45.5, "calcular_minutos_brb incorrecto para 45 min: {}".format(mins))

    # 7. Retornos contextuales
    ret_mc = obtener_retorno("minecraft", "mundo_abierto", "Minecraft", rng)
    check(len(ret_mc) > 0, "Retorno específico de Minecraft vacío")
    ret_cat = obtener_retorno("terraria", "mundo_abierto", "Terraria", rng)
    check(len(ret_cat) > 0 and "Terraria" in " ".join(x[1] for x in ret_cat), "Retorno de categoría falló")

    return fallos


def generar_juegos_md(ns):
    catalogo = ns["CATALOGO_JUEGOS"]
    categorias = ns["CATEGORIAS"]

    out = [
        "# 🎮 Catálogo de Juegos Compatibles",
        "",
        "A continuación se detalla la lista completa de videojuegos que el submod reconoce actualmente (**{} entradas**). En el cuadro de diálogo, puedes introducir el **nombre principal**, usar cualquiera de los **alias y abreviaturas** indicados (`en este formato`) o seleccionarlo directamente desde el menú por categorías.".format(len(catalogo)),
        "",
        "> [!NOTE]",
        "> **Normalización inteligente:** No hace falta preocuparse por mayúsculas, tildes ni signos de puntuación (`Pokémon`, `Garry's Mod`, `Counter-Strike`, `Plants vs. Zombies`, `CS:GO`, etc. se reconocen automáticamente).",
        ">",
        "> Este archivo se genera automáticamente desde `CATALOGO_JUEGOS` con `python3 tools/test_y_generar_juegos.py --generar-md`.",
        "",
    ]

    for idx_cat, (cat_id, _label, md_heading) in enumerate(categorias):
        if idx_cat > 0:
            out.append("")
        out.append("---")
        out.append("")
        out.append("### " + md_heading)
        juegos_cat = [j for j in catalogo if j["category"] == cat_id]
        for j in juegos_cat:
            todos_alias = list(j["aliases"]) + list(j.get("exact_aliases", ()))
            aliases_fmt = ", ".join("`{}`".format(a) for a in todos_alias)
            linea = "* **{}** ({})".format(j["name"], aliases_fmt)
            since = j.get("since")
            if since:
                badge = "🆕" if since == "1.6.0" else "🔹"
                linea += " ➔ [{} v{}]({}/releases/tag/{})".format(badge, since, REPO_URL, since)
            out.append(linea)

    out.append("")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--generar-md", action="store_true", help="Regenera JUEGOS.md desde el catálogo del .rpy")
    args = parser.parse_args()

    with open(RPY_PATH, "r", encoding="utf-8") as fh:
        rpy_text = fh.read()

    errores_compat = auditar_compatibilidad_renpy6(rpy_text)
    if errores_compat:
        print("❌ ERRORES DE COMPATIBILIDAD REN'PY 6.99 / PYTHON 2.7:")
        for e in errores_compat:
            print("  -", e)
        sys.exit(1)

    ns = cargar_modulo(rpy_text)
    fallos = ejecutar_pruebas(ns)
    if fallos:
        print("❌ PRUEBAS FALLIDAS ({}):".format(len(fallos)))
        for f in fallos:
            print("  -", f)
        sys.exit(1)

    print("✅ Todas las pruebas y auditorías Ren'Py 6.99/Python 2.7 pasaron correctamente ({} juegos en catálogo).".format(
        len(ns["CATALOGO_JUEGOS"])
    ))

    if args.generar_md:
        contenido_md = generar_juegos_md(ns)
        with open(JUEGOS_MD_PATH, "w", encoding="utf-8") as fh:
            fh.write(contenido_md)
        print("📝 JUEGOS.md regenerado correctamente.")


if __name__ == "__main__":
    main()

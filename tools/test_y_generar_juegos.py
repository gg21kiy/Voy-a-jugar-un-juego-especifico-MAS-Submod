#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de verificación completa y generación automática de JUEGOS.md + GAMES.md para:
  Voy a Jugar un Juego Específico (Submod para Monika After Story v2.0.0)

Uso:
  python3 tools/test_y_generar_juegos.py              # Solo ejecuta pruebas y auditoría
  python3 tools/test_y_generar_juegos.py --generar-md # Ejecuta pruebas y regenera JUEGOS.md y GAMES.md
"""

import argparse
import ast
import datetime
import os
import random
import re
import shutil
import sys
import tempfile
import textwrap

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBMOD_DIR = os.path.join(ROOT_DIR, "game", "Submods", "VoyAJugarAUnJuegoEspecifico")
CUSTOM_DIR = os.path.join(SUBMOD_DIR, "custom_dialogs")
LANG_ES_PATH = os.path.join(SUBMOD_DIR, "lang_es.rpy")
LANG_EN_PATH = os.path.join(SUBMOD_DIR, "lang_en.rpy")
RPY_PATH = os.path.join(SUBMOD_DIR, "VoyAJugarAUnJuegoEspecifico.rpy")
JUEGOS_MD_PATH = os.path.join(ROOT_DIR, "JUEGOS.md")
GAMES_MD_PATH = os.path.join(ROOT_DIR, "GAMES.md")
REPO_URL = "https://github.com/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod"


def extraer_bloques_python(rpy_text, prefijo_regex=r"^init\s+-?\d+\s+python(?:\s+in\s+\w+)?:$"):
    """Extrae todos los bloques `init ... python ...:` de un archivo .rpy."""
    lines = rpy_text.splitlines()
    bloques = []
    idx = 0
    pat = re.compile(prefijo_regex)
    while idx < len(lines):
        if pat.match(lines[idx].strip()):
            header = lines[idx].strip()
            start_line = idx + 2
            idx += 1
            collected = []
            while idx < len(lines):
                line = lines[idx]
                if line and not line.startswith(" ") and not line.startswith("\t"):
                    break
                collected.append(line)
                idx += 1
            bloques.append((header, start_line, textwrap.dedent("\n".join(collected))))
        else:
            idx += 1
    return bloques


def auditar_compatibilidad_renpy6(filepath, rpy_text):
    """Audita reglas críticas para Ren'Py 6.99.12.4 (Python 2.7) usado por MAS."""
    errores = []
    rel = os.path.relpath(filepath, ROOT_DIR)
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
            errores.append("{}:L{}: `python:` dentro de `screen` no es compatible con Ren'Py 6.99.12.4 (usa `$`).".format(rel, idx))
        # Detectar corchetes literales sin escapar tipo "[OK]", "[WARN]", "[ERROR]" en `text (...)`
        if en_screen and re.search(r'\btext\s+.*?"[^"\n]*(?<!\[)\[(?:OK|WARN|ERROR)\]', line):
            errores.append("{}:L{}: corchete literal sin escapar `[OK/WARN/ERROR]` en `screen` (usa `[[`).".format(rel, idx))

    # 2. Prohibido `[var!q]` (añadido en Ren'Py 7.3+) y `re.fullmatch` (Python 3.4+)
    for idx, line in enumerate(lines, 1):
        if "!q]" in line:
            errores.append("{}:L{}: `[...!q]` no existe en Ren'Py 6.99.12.4.".format(rel, idx))
        if "re.fullmatch" in line:
            errores.append("{}:L{}: `re.fullmatch` no existe en Python 2.7.".format(rel, idx))

    # 3. Verificar AST de todos los bloques `init ... python` (sin f-strings, walrus ni anotaciones)
    for header, start_line, code in extraer_bloques_python(rpy_text):
        try:
            tree = ast.parse(code, filename="{}:{}".format(rel, header))
        except SyntaxError as exc:
            errores.append("{}:L{}: SyntaxError en `{}`: {}".format(rel, start_line, header, exc))
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr):
                errores.append("{}: f-string encontrada en `{}` (incompatible con Python 2.7).".format(rel, header))
            if hasattr(ast, "NamedExpr") and isinstance(node, ast.NamedExpr):
                errores.append("{}: operador walrus `:=` en `{}` (incompatible con Python 2.7).".format(rel, header))
            if isinstance(node, ast.FunctionDef):
                if node.returns is not None:
                    errores.append("{}: función `{}` usa anotación de retorno (incompatible con Python 2.7).".format(rel, node.name))
                for arg in node.args.args:
                    if getattr(arg, "annotation", None) is not None:
                        errores.append("{}: función `{}` usa anotación en argumento (incompatible con Python 2.7).".format(rel, node.name))

    return errores


def cargar_modulo_completo():
    """Carga lang_es.rpy, lang_en.rpy y VoyAJugarAUnJuegoEspecifico.rpy en un namespace compartido."""
    ns = {}
    orden = [
        (LANG_ES_PATH, r"^init\s+-6\s+python\s+in\s+mas_juego_especifico:$"),
        (LANG_EN_PATH, r"^init\s+-6\s+python\s+in\s+mas_juego_especifico:$"),
        (RPY_PATH, r"^init\s+-5\s+python\s+in\s+mas_juego_especifico:$"),
    ]
    for path, pat in orden:
        with open(path, "r", encoding="utf-8") as fh:
            txt = fh.read()
        bloques = extraer_bloques_python(txt, pat)
        if not bloques:
            raise RuntimeError("No se encontró el bloque esperado en {}".format(path))
        for _hdr, _ln, code in bloques:
            exec(compile(code, path, "exec"), ns)
    return ns


class DummyPersistent(object):
    def __init__(self):
        self._mas_juegos_historial = {}
        self._mas_juegos_recientes = []
        self._mas_juego_brb_modo = "ask"
        self._mas_juego_mostrar_selector = True
        self._mas_juego_modo_entrada = "menu"
        self._mas_juego_idioma = "auto"
        self._mas_juego_usar_memoria = True
        self._mas_juego_usar_afecto = True
        self._mas_juego_incluir_ejemplo = True


class DummyConfig(object):
    def __init__(self, gamedir):
        self.gamedir = gamedir


class DummyRenpy(object):
    def __init__(self, gamedir, android=False):
        self.config = DummyConfig(gamedir)
        self.android = android
        self.ios = False

    def list_files(self):
        return []

    def restart_interaction(self):
        pass


class DummyStore(object):
    def __init__(self):
        self._mas_juego_reload_msg = None
        self._mas_juego_diag_reporte = None
        self._mas_juego_update_estado = None
        self._mas_juego_update_url = None


_BRACKET_TOKEN_RE = re.compile(r"(?<!\[)\[([^\[\]\s]+)\]")


def verificar_corchetes_renpy(texto, permitidos=("player",)):
    """Devuelve tokens `[...]` no permitidos que provocarían KeyError/NameError en Ren'Py."""
    encontrados = _BRACKET_TOKEN_RE.findall(texto)
    return [tok for tok in encontrados if tok not in permitidos]


def ejecutar_pruebas(ns):
    fallos = []

    def check(cond, msg):
        if not cond:
            fallos.append(msg)

    catalogo_base = ns["CATALOGO_BASE"]
    catalogo = ns["CATALOGO_JUEGOS"]
    categorias = ns["CATEGORIAS"]
    retornos_cat = ns["RETORNOS_CATEGORIA"]
    locales = ns["LOCALES"]
    buscar = ns["buscar_juego"]
    buscar_con_nombre = ns["buscar_juego_con_nombre"]
    escapar = ns["escapar_texto_renpy"]
    obtener_despedida = ns["obtener_dialogo_despedida"]
    obtener_retorno = ns["obtener_dialogo_retorno"]
    contar_vars = ns["contar_variaciones"]
    registrar = ns["registrar_partida"]
    estadisticas = ns["obtener_estadisticas"]
    limpiar = ns["limpiar_historial"]
    ciclar_brb = ns["ciclar_modo_brb"]
    ciclar_entrada = ns["ciclar_modo_entrada"]
    ciclar_idioma = ns["ciclar_idioma"]
    calc_min = ns["calcular_minutos_brb"]
    comparar_ver = ns["comparar_versiones"]
    recargar_custom = ns["recargar_dialogos_personalizados"]
    cargar_json_texto = ns["cargar_json_desde_texto"]
    registrar_addon = ns["registrar_juego"]

    cat_ids = {c[0] for c in categorias}
    seen_ids = set()
    exp_re = re.compile(r"^[1-7][a-z]{3,6}$")
    rng = random.Random(42)

    # ------------------------------------------------------------------
    # 1. Integridad del catálogo base (75 entradas) + paridad ES/EN
    # ------------------------------------------------------------------
    check(len(catalogo_base) == 75, "Se esperaban 75 juegos en CATALOGO_BASE, hay {}".format(len(catalogo_base)))

    en_games = locales["en"]["games"]
    for juego in catalogo_base:
        jid = juego["id"]
        check(jid not in seen_ids, "ID duplicado: {}".format(jid))
        seen_ids.add(jid)
        check(juego["category"] in cat_ids, "Categoría inválida en {}: {}".format(jid, juego["category"]))
        check(len(juego["aliases"]) > 0, "Sin alias en {}".format(jid))
        check(len(juego["dialogues"]) > 0, "Sin diálogos ES en {}".format(jid))

        for var in juego["dialogues"]:
            check(len(var) > 0, "Variación ES vacía en {}".format(jid))
            for exp, texto in var:
                check(exp_re.match(exp) is not None, "Expresión ES inválida en {}: {}".format(jid, exp))
                check("%%" not in texto, "Doble %% sin formato en diálogo ES de {}: {}".format(jid, texto))
                bad_b = verificar_corchetes_renpy(texto)
                check(not bad_b, "Corchete Ren'Py sospechoso {} en diálogo ES de {}".format(bad_b, jid))

        if juego.get("return_lines"):
            for var in juego["return_lines"]:
                for exp, texto in var:
                    check(exp_re.match(exp) is not None, "Expresión retorno ES inválida en {}: {}".format(jid, exp))
                    try:
                        _ = texto % {"juego": "Test"}
                    except Exception as exc:
                        fallos.append("Error formateando return_lines ES de {}: {}".format(jid, exc))

        # Verificar traducción EN completa para cada juego base
        check(jid in en_games, "Falta traducción EN en lang_en.rpy para el juego `{}`".format(jid))
        if jid in en_games:
            en_j = en_games[jid]
            check(len(en_j.get("dialogues", ())) > 0, "Sin diálogos EN para `{}`".format(jid))
            for var in en_j.get("dialogues", ()):
                check(len(var) > 0, "Variación EN vacía en `{}`".format(jid))
                for exp, texto in var:
                    check(exp_re.match(exp) is not None, "Expresión EN inválida en `{}`: {}".format(jid, exp))
                    bad_b = verificar_corchetes_renpy(texto)
                    check(not bad_b, "Corchete Ren'Py sospechoso {} en diálogo EN de `{}`".format(bad_b, jid))
            if juego.get("return_lines"):
                check(bool(en_j.get("return_lines")), "Faltan return_lines EN para `{}`".format(jid))
                for var in en_j.get("return_lines", ()):
                    for exp, texto in var:
                        check(exp_re.match(exp) is not None, "Expresión retorno EN inválida en `{}`: {}".format(jid, exp))
                        try:
                            _ = texto % {"juego": "Test"}
                        except Exception as exc:
                            fallos.append("Error formateando return_lines EN de `{}`: {}".format(jid, exc))

        # Cada alias (normal y exacto) debe resolver al propio juego
        for alias in tuple(juego["aliases"]) + tuple(juego.get("exact_aliases", ())):
            res = buscar(alias)
            check(
                res is not None and res["id"] == jid,
                "Alias {!r} de `{}` resolvió a `{}`".format(alias, jid, res["id"] if res else None),
            )

        # Despedida en ES y EN
        d_es = obtener_despedida(juego, rng, lang="es")
        d_en = obtener_despedida(juego, rng, lang="en")
        check(len(d_es) > 0, "obtener_dialogo_despedida ES vacío para {}".format(jid))
        check(len(d_en) > 0, "obtener_dialogo_despedida EN vacío para {}".format(jid))
        check(contar_vars(juego, "es") > 0 and contar_vars(juego, "en") > 0, "contar_variaciones falló para {}".format(jid))

    extra_en_ids = set(en_games.keys()) - seen_ids
    check(not extra_en_ids, "IDs huérfanos en lang_en.rpy: {}".format(sorted(extra_en_ids)))

    # ------------------------------------------------------------------
    # 2. Paridad total de LOCALES["es"] vs LOCALES["en"]
    # ------------------------------------------------------------------
    for seccion in ("ui", "flow", "categories"):
        ks_es = set(locales["es"][seccion].keys())
        ks_en = set(locales["en"][seccion].keys())
        check(ks_es == ks_en, "Desajuste de claves en LOCALES.{}: solo ES={}, solo EN={}".format(
            seccion, sorted(ks_es - ks_en), sorted(ks_en - ks_es)
        ))

    for lang_code in ("es", "en"):
        for k, v in locales[lang_code]["ui"].items():
            bad_b = verificar_corchetes_renpy(v, permitidos=())
            check(not bad_b, "Corchete sin escapar {} en LOCALES[{}].ui[{}]".format(bad_b, lang_code, k))
        for k, val in locales[lang_code]["flow"].items():
            bloques = val if k == "unknown_game" else [val]
            for b in bloques:
                check(len(b) > 0, "Bloque vacío en LOCALES[{}].flow[{}]".format(lang_code, k))
                for exp, txt in b:
                    check(exp_re.match(exp) is not None, "Expresión inválida en LOCALES[{}].flow[{}]: {}".format(lang_code, k, exp))
                    bad_b = verificar_corchetes_renpy(txt)
                    check(not bad_b, "Corchete sospechoso {} en LOCALES[{}].flow[{}]".format(bad_b, lang_code, k))
                    if "%(juego)s" in txt:
                        try:
                            _ = txt % {"juego": "Test"}
                        except Exception as exc:
                            fallos.append("Error formateando flow {}[{}]: {}".format(lang_code, k, exc))

    # Integridad de retornos por categoría (ES y EN)
    en_ret_cat = locales["en"]["category_returns"]
    for cid in cat_ids:
        check(cid in retornos_cat and len(retornos_cat[cid]) > 0, "Falta RETORNOS_CATEGORIA ES para {}".format(cid))
        check(cid in en_ret_cat and len(en_ret_cat[cid]) > 0, "Falta category_returns EN para {}".format(cid))
        for tag_lang, mapa in (("ES", retornos_cat), ("EN", en_ret_cat)):
            for var in mapa.get(cid, ()):
                for exp, texto in var:
                    check(exp_re.match(exp) is not None, "Expresión inválida en retornos {}[{}]: {}".format(tag_lang, cid, exp))
                    try:
                        _ = texto % {"juego": "Test"}
                    except Exception as exc:
                        fallos.append("Error formateando retornos {}[{}]: {}".format(tag_lang, cid, exc))

    # ------------------------------------------------------------------
    # 3. Casos de regresión críticos y falsos positivos
    # ------------------------------------------------------------------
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

    # Nombres canónicos localizados (ES vs EN)
    nombres_esperados = [
        ("dark souls", "es", "Dark Souls"),
        ("elden ring", "en", "Elden Ring"),
        ("lol", "en", "League of Legends"),
        ("vava", "es", "Valorant"),
        ("cs2", "en", "Counter-Strike 2"),
        ("cs:go", "es", "CS:GO"),
        ("sm64coopdx", "en", "SM64CoopDX"),
        ("star rail", "en", "Honkai: Star Rail"),
        ("fc 25", "es", "EA Sports FC 25"),
        ("gta vc", "en", "GTA Vice City"),
        ("ark", "es", "ARK"),
        ("rust", "en", "Rust"),
        ("the sims", "es", "Los Sims"),
        ("the sims", "en", "The Sims"),
        ("persona 5", "es", "Saga Persona"),
        ("persona 5", "en", "Persona Series"),
        ("nuzlocke", "es", "Reto Pokémon Nuzlocke"),
        ("nuzlocke", "en", "Pokémon Nuzlocke Challenge"),
    ]
    for entrada, lang_code, nombre_esp in nombres_esperados:
        _j, nom = buscar_con_nombre(entrada, lang=lang_code)
        check(
            nom == nombre_esp,
            "Nombre mostrado ({}) para {!r}: esperado {!r}, obtenido {!r}".format(lang_code, entrada, nombre_esp, nom),
        )

    # Escape de etiquetas Ren'Py
    check(
        escapar("Juego [Beta] {color=#fff}") == "Juego [[Beta] {{color=#fff}",
        "Falló escapar_texto_renpy",
    )

    # ------------------------------------------------------------------
    # 4. Historial, ajustes, perfiles PC/Móvil y versionado GitHub
    # ------------------------------------------------------------------
    p = DummyPersistent()
    check(registrar("Minecraft", p) == 1, "Primer registro debería devolver 1")
    check(registrar("Minecraft", p) == 2, "Segundo registro debería devolver 2")
    check(registrar("Dark Souls", p) == 1, "Registro de Dark Souls debería devolver 1")
    check(p._mas_juegos_recientes == ["Dark Souls", "Minecraft"], "Orden de recientes incorrecto")
    total, fav, veces = estadisticas(p)
    check((total, fav, veces) == (3, "Minecraft", 2), "Estadísticas incorrectas: {}".format((total, fav, veces)))
    limpiar(p)
    check(estadisticas(p) == (0, None, 0), "limpiar_historial no limpió correctamente")

    ciclar_brb(p)
    check(p._mas_juego_brb_modo == "random", "Ciclo BRB 1 debería ser random")
    ciclar_brb(p)
    check(p._mas_juego_brb_modo == "never", "Ciclo BRB 2 debería ser never")
    ciclar_brb(p)
    check(p._mas_juego_brb_modo == "ask", "Ciclo BRB 3 debería volver a ask")

    ciclar_entrada(p)
    check(p._mas_juego_modo_entrada == "catalog", "Ciclo entrada 1 debería ser catalog")
    ciclar_entrada(p)
    check(p._mas_juego_modo_entrada == "input", "Ciclo entrada 2 debería ser input")
    ciclar_entrada(p)
    check(p._mas_juego_modo_entrada == "menu", "Ciclo entrada 3 debería volver a menu")

    ciclar_idioma(p)
    check(p._mas_juego_idioma == "es", "Ciclo idioma 1 debería ser es")
    ciclar_idioma(p)
    check(p._mas_juego_idioma == "en", "Ciclo idioma 2 debería ser en")
    ciclar_idioma(p)
    check(p._mas_juego_idioma == "auto", "Ciclo idioma 3 debería volver a auto")

    # Verificar que en móvil se mantienen TODAS las funciones completas (menú + BRB activo)
    p_mob = DummyPersistent()
    p_mob._mas_juego_modo_entrada = None
    p_mob._mas_juego_brb_modo = None
    ns["renpy"] = DummyRenpy(ROOT_DIR, android=True)
    ns["inicializar_en_arranque"](p_mob)
    check(p_mob._mas_juego_modo_entrada == "menu", "Móvil debe mantener modo de entrada completo por defecto")
    check(p_mob._mas_juego_brb_modo == "ask", "Móvil debe mantener BRB activo ('ask') por defecto")

    check(comparar_ver("2.0.0", "2.1.0") == -1, "comparar_versiones 2.0.0 vs 2.1.0")
    check(comparar_ver("2.0.0", "v2.0.0") == 0, "comparar_versiones 2.0.0 vs v2.0.0")
    check(comparar_ver("2.0.0", "1.6.0") == 1, "comparar_versiones 2.0.0 vs 1.6.0")
    check(comparar_ver("2.0.0", "v2.0.1") == -1, "comparar_versiones 2.0.0 vs v2.0.1")

    futuro = datetime.datetime.now() + datetime.timedelta(hours=2)
    check(calc_min(futuro) == 0.0, "calcular_minutos_brb debe proteger contra deltas negativos")
    pasado = datetime.datetime.now() - datetime.timedelta(minutes=45)
    mins = calc_min(pasado)
    check(44.5 <= mins <= 45.5, "calcular_minutos_brb incorrecto para 45 min: {}".format(mins))

    # Retornos contextuales ES y EN
    for lang_code in ("es", "en"):
        ret_mc = obtener_retorno("minecraft", "mundo_abierto", "Minecraft", rng, lang=lang_code)
        check(len(ret_mc) > 0, "Retorno específico de Minecraft vacío en {}".format(lang_code))
        ret_cat = obtener_retorno("terraria", "mundo_abierto", "Terraria", rng, lang=lang_code)
        check(len(ret_cat) > 0 and "Terraria" in " ".join(x[1] for x in ret_cat), "Retorno de categoría falló en {}".format(lang_code))

    # ------------------------------------------------------------------
    # 5. Sistema custom_dialogs (.json), plantillas, errores, overrides y .rpy API
    # ------------------------------------------------------------------
    # 5a. Carga real de custom_dialogs/ejemplo_prueba.json
    p. _mas_juego_incluir_ejemplo = True
    n_custom, n_files, n_err = recargar_custom(p, ruta_carpeta=CUSTOM_DIR)
    check((n_custom, n_files, n_err) == (1, 1, 0), "Carga de ejemplo_prueba.json falló: {}".format((n_custom, n_files, n_err)))
    check(len(ns["_CUSTOM_AVISOS"]) == 0, "ejemplo_prueba.json generó avisos inesperados: {}".format(ns["_CUSTOM_AVISOS"]))

    j_ej_es, nom_ej_es = buscar_con_nombre("juego de prueba", lang="es")
    j_ej_en, nom_ej_en = buscar_con_nombre("test game", lang="en")
    check(j_ej_es is not None and j_ej_es["id"] == "ejemplo_juego_prueba" and nom_ej_es == "Juego de Prueba", "Fallo detección ES ejemplo_prueba.json")
    check(j_ej_en is not None and j_ej_en["id"] == "ejemplo_juego_prueba" and nom_ej_en == "Test Game", "Fallo detección EN ejemplo_prueba.json")
    txt_es_custom = " ".join(x[1] for x in obtener_despedida(j_ej_es, rng, lang="es"))
    txt_en_custom = " ".join(x[1] for x in obtener_despedida(j_ej_en, rng, lang="en"))
    check("custom_dialogs" in txt_es_custom or "ejemplo_prueba.json" in txt_es_custom, "Diálogo ES custom incorrecto: {}".format(txt_es_custom))
    check("custom_dialogs" in txt_en_custom or "ejemplo_prueba.json" in txt_en_custom, "Diálogo EN custom incorrecto: {}".format(txt_en_custom))
    check("Juego de Prueba" in " ".join(x[1] for x in obtener_retorno("ejemplo_juego_prueba", "custom", "Juego de Prueba", rng, lang="es")), "Retorno ES custom incorrecto")
    check("Test Game" in " ".join(x[1] for x in obtener_retorno("ejemplo_juego_prueba", "custom", "Test Game", rng, lang="en")), "Retorno EN custom incorrecto")

    # Chips deben incluir el juego custom cargado
    chips = ns["obtener_chips_prueba"]()
    check(len(chips) == 6 and ("Juego de Prueba" in chips or "Test Game" in chips), "obtener_chips_prueba incorrecto: {}".format(chips))

    # Desactivar ejemplo_prueba.json mediante ajuste
    p._mas_juego_incluir_ejemplo = False
    n_custom_off, n_files_off, n_err_off = recargar_custom(p, ruta_carpeta=CUSTOM_DIR)
    check((n_custom_off, n_files_off, n_err_off) == (0, 0, 0), "Desactivar ejemplo_prueba.json falló")
    check(buscar("juego de prueba") is None, "ejemplo_prueba.json siguió activo tras desactivarlo")

    # 5b. Validar ambas plantillas .ejemplo / .example (sin errores ni avisos)
    for tpl_fn in ("_plantilla.json.ejemplo", "_template_en.json.example"):
        tpl_path = os.path.join(CUSTOM_DIR, tpl_fn)
        with open(tpl_path, "r", encoding="utf-8") as fh:
            tpl_txt = fh.read()
        ns["_CUSTOM_ERRORES"][:] = []
        ns["_CUSTOM_AVISOS"][:] = []
        parsed = cargar_json_texto(tpl_txt, tpl_fn)
        check(len(parsed) == 1, "Plantilla {} no devolvió 1 juego".format(tpl_fn))
        check(not ns["_CUSTOM_ERRORES"] and not ns["_CUSTOM_AVISOS"], "Plantilla {} generó errores/avisos: {} {}".format(
            tpl_fn, ns["_CUSTOM_ERRORES"], ns["_CUSTOM_AVISOS"]
        ))

    # 5c. Tolerancia a errores JSON malformados, campos faltantes, expresiones inválidas y overrides
    ns["_CUSTOM_ERRORES"][:] = []
    ns["_CUSTOM_AVISOS"][:] = []
    check(cargar_json_texto("{malformed json", "roto.json") == [], "JSON roto debería devolverse vacío sin lanzar excepción")
    check(len(ns["_CUSTOM_ERRORES"]) == 1, "JSON roto debe registrar error en _CUSTOM_ERRORES")

    ns["_CUSTOM_ERRORES"][:] = []
    ns["_CUSTOM_AVISOS"][:] = []
    fallback_json = '''{
        "name": "Juego Fallback",
        "category": "categoria_inexistente",
        "aliases": ["juego fallback"],
        "dialogues": [["exp_invalida", "Hola mundo"], "Línea simple"]
    }'''
    fb_entries = cargar_json_texto(fallback_json, "fb.json")
    check(len(fb_entries) == 1, "Fallback JSON debería cargar 1 entrada")
    if fb_entries:
        check(fb_entries[0]["category"] == "custom", "Categoría desconocida debe hacer fallback a 'custom'")
        check(fb_entries[0]["dialogues"][0][0][0] == "1eua", "Expresión inválida debe hacer fallback a '1eua'")
        check(fb_entries[0]["dialogues"][0][1] == ("1eua", "Línea simple"), "Línea string simple debe normalizarse a ('1eua', texto)")
        check(len(ns["_CUSTOM_AVISOS"]) >= 2, "Debería registrar avisos de categoría y expresión inválida")

    # 5d. Probar override de juego base + crear_plantilla_en_carpeta + verificar_todo + detección de archivo legado en carpeta temporal
    tmp_dir = tempfile.mkdtemp(prefix="mas_submod_test_")
    try:
        sub_dir = os.path.join(tmp_dir, "Submods", "VoyAJugarAUnJuegoEspecifico", "custom_dialogs")
        os.makedirs(sub_dir)
        # Archivo legado suelto en game/Submods/
        legacy_file = os.path.join(tmp_dir, "Submods", "VoyAJugarAUnJuegoEspecifico.rpy")
        with open(legacy_file, "w", encoding="utf-8") as fh:
            fh.write("# legacy\n")
        # Override de minecraft en JSON
        with open(os.path.join(sub_dir, "override_mc.json"), "w", encoding="utf-8") as fh:
            fh.write('{"id": "minecraft", "name": "Minecraft Custom", "aliases": ["minecraft"], "dialogues": [["1hub", "Mi diálogo custom de Minecraft!"]]}')

        ns["renpy"] = DummyRenpy(tmp_dir, android=False)
        ns["store"] = DummyStore()

        # Crear plantilla ES y luego EN
        p._mas_juego_idioma = "es"
        msg_es = ns["crear_plantilla_en_carpeta"](p)
        check(os.path.isfile(os.path.join(sub_dir, "mi_primer_juego.json")), "crear_plantilla_en_carpeta ES no creó archivo: {}".format(msg_es))
        # Segunda vez no sobrescribe
        msg_es2 = ns["crear_plantilla_en_carpeta"](p)
        check("existe" in msg_es2.lower(), "crear_plantilla_en_carpeta no avisó que ya existía")

        p._mas_juego_idioma = "en"
        msg_en = ns["crear_plantilla_en_carpeta"](p)
        check(os.path.isfile(os.path.join(sub_dir, "my_first_game.json")), "crear_plantilla_en_carpeta EN no creó archivo: {}".format(msg_en))

        # Verificar override + reporte de diagnóstico (debe detectar el archivo legado suelto)
        reporte = ns["verificar_todo"](p)
        check("minecraft" in ns["_CUSTOM_OVERRIDES"], "Override de minecraft no registrado en _CUSTOM_OVERRIDES")
        mc_j = buscar("minecraft")
        check(mc_j is not None and mc_j["dialogues"][0][0][1] == "Mi diálogo custom de Minecraft!", "Override de minecraft no tomó precedencia")
        check(any(lvl == "warn" and "VoyAJugarAUnJuegoEspecifico.rpy" in line for lvl, line in reporte), "verificar_todo no detectó archivo legado suelto")

        # Borrar archivo legado y comprobar reporte limpio
        os.remove(legacy_file)
        reporte_limpio = ns["verificar_todo"](p)
        check(not any(lvl == "err" for lvl, _ in reporte_limpio), "verificar_todo reportó errores inesperados: {}".format(reporte_limpio))
        check(any(lvl == "ok" and "Clean installation" in line for lvl, line in reporte_limpio), "verificar_todo EN no marcó instalación limpia")

        # Probar API .rpy externa registrar_juego()
        ok_addon = registrar_addon({
            "id": "addon_test_rpy",
            "name": "Addon Test Game",
            "aliases": ["addon test game"],
            "dialogues": [("1hub", "Loaded from .rpy!")],
        }, origen="test_addon.rpy")
        check(ok_addon and buscar("addon test game") is not None, "API registrar_juego() falló")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        # Restaurar estado limpio base
        ns["_JUEGOS_ADDON_RPY"][:] = []
        ns["_JUEGOS_JSON"][:] = []
        ns["_CUSTOM_ERRORES"][:] = []
        ns["_CUSTOM_AVISOS"][:] = []
        ns["_CUSTOM_ARCHIVOS_OK"][:] = []
        ns["reconstruir_indice"]()

    return fallos


def generar_catalogo_md(ns, lang="es"):
    """Genera JUEGOS.md (es) o GAMES.md (en) directamente desde CATALOGO_BASE."""
    catalogo = ns["CATALOGO_BASE"]
    categorias = ns["CATEGORIAS"]
    etiqueta_cat = ns["etiqueta_categoria"]
    nombre_loc = ns["nombre_juego_localizado"]

    if lang == "es":
        out = [
            "# 🎮 Catálogo de Juegos Compatibles",
            "",
            "[🇪🇸 Español](JUEGOS.md) • [🇬🇧 English](GAMES.md) • [🎨 Guía `custom_dialogs`](game/Submods/VoyAJugarAUnJuegoEspecifico/GUIA_DIALOGOS_PERSONALIZADOS.md)",
            "",
            "A continuación se detalla la lista completa de videojuegos integrados que el submod reconoce de serie (**{} entradas**). En el cuadro de diálogo, puedes introducir el **nombre principal**, usar cualquiera de los **alias y abreviaturas** indicados (`en este formato`) o seleccionarlo directamente desde el menú por categorías.".format(len(catalogo)),
            "",
            "> [!NOTE]",
            "> **Normalización inteligente:** No hace falta preocuparse por mayúsculas, tildes ni signos de puntuación (`Pokémon`, `Garry's Mod`, `Counter-Strike`, `Plants vs. Zombies`, `CS:GO`, etc. se reconocen automáticamente).",
            ">",
            "> **¿Falta tu juego favorito?** Desde la **v2.0.0** puedes añadir cualquier juego o sobrescribir diálogos con archivos `.json` dentro de `game/Submods/VoyAJugarAUnJuegoEspecifico/custom_dialogs/` (ver [GUIA_DIALOGOS_PERSONALIZADOS.md](game/Submods/VoyAJugarAUnJuegoEspecifico/GUIA_DIALOGOS_PERSONALIZADOS.md)).",
            ">",
            "> Este archivo se genera automáticamente desde `CATALOGO_BASE` con `python3 tools/test_y_generar_juegos.py --generar-md`.",
            "",
        ]
    else:
        out = [
            "# 🎮 Supported Games Catalog",
            "",
            "[🇪🇸 Español](JUEGOS.md) • [🇬🇧 English](GAMES.md) • [🎨 Custom Dialogues Guide](game/Submods/VoyAJugarAUnJuegoEspecifico/CUSTOM_DIALOGS_GUIDE.md)",
            "",
            "Below is the complete list of built-in video games recognized out of the box (**{} entries**). You can type the **main title**, use any of the listed **aliases and abbreviations** (`in this format`), or pick directly from the in-game category catalog.".format(len(catalogo)),
            "",
            "> [!NOTE]",
            "> **Smart normalization:** Case, accents, and punctuation are ignored automatically (`Pokémon`, `Garry's Mod`, `Counter-Strike`, `Plants vs. Zombies`, `CS:GO`, etc. all match seamlessly).",
            ">",
            "> **Want to add your favorite game?** Starting in **v2.0.0**, drop any `.json` file inside `game/Submods/VoyAJugarAUnJuegoEspecifico/custom_dialogs/`—or even override built-in games! See [CUSTOM_DIALOGS_GUIDE.md](game/Submods/VoyAJugarAUnJuegoEspecifico/CUSTOM_DIALOGS_GUIDE.md).",
            ">",
            "> This file is auto-generated from `CATALOGO_BASE` via `python3 tools/test_y_generar_juegos.py --generar-md`.",
            "",
        ]

    primera = True
    for cat_id, _label, _md_heading in categorias:
        juegos_cat = [j for j in catalogo if j["category"] == cat_id]
        if not juegos_cat:
            continue
        if not primera:
            out.append("")
        primera = False
        out.append("---")
        out.append("")
        out.append("### " + etiqueta_cat(cat_id, lang=lang, markdown=True))
        for j in juegos_cat:
            todos_alias = list(j["aliases"]) + list(j.get("exact_aliases", ()))
            aliases_fmt = ", ".join("`{}`".format(a) for a in todos_alias)
            linea = "* **{}** ({})".format(nombre_loc(j, lang=lang), aliases_fmt)
            since = j.get("since")
            if since:
                badge = "🆕" if since in ("1.6.0", "2.0.0") else "🔹"
                linea += " ➔ [{} v{}]({}/releases/tag/{})".format(badge, since, REPO_URL, since)
            out.append(linea)

    out.append("")
    out.append("---")
    out.append("")
    if lang == "es":
        out.append("### " + etiqueta_cat("custom", lang="es", markdown=True))
        out.append("* **Juego de Prueba** (`juego de prueba`, `test game`, `test mod`, `mi juego custom`) — incluido en `custom_dialogs/ejemplo_prueba.json` (se puede activar/desactivar desde `Ajustes ➔ Submods`).")
        out.append("* ¡Añade todos los juegos que quieras siguiendo la [Guía de Diálogos Personalizados](game/Submods/VoyAJugarAUnJuegoEspecifico/GUIA_DIALOGOS_PERSONALIZADOS.md)!")
    else:
        out.append("### " + etiqueta_cat("custom", lang="en", markdown=True))
        out.append("* **Test Game** (`juego de prueba`, `test game`, `test mod`, `mi juego custom`) — bundled in `custom_dialogs/ejemplo_prueba.json` (can be toggled on/off in `Settings ➔ Submods`).")
        out.append("* Add as many custom games as you like by following the [Custom Dialogues Guide](game/Submods/VoyAJugarAUnJuegoEspecifico/CUSTOM_DIALOGS_GUIDE.md)!")

    out.append("")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--generar-md", action="store_true", help="Regenera JUEGOS.md y GAMES.md desde CATALOGO_BASE")
    args = parser.parse_args()

    errores_compat = []
    for path in (LANG_ES_PATH, LANG_EN_PATH, RPY_PATH):
        with open(path, "r", encoding="utf-8") as fh:
            txt = fh.read()
        errores_compat.extend(auditar_compatibilidad_renpy6(path, txt))

    if errores_compat:
        print("❌ ERRORES DE COMPATIBILIDAD REN'PY 6.99 / PYTHON 2.7:")
        for e in errores_compat:
            print("  -", e)
        sys.exit(1)

    ns = cargar_modulo_completo()
    fallos = ejecutar_pruebas(ns)
    if fallos:
        print("❌ PRUEBAS FALLIDAS ({}):".format(len(fallos)))
        for f in fallos:
            print("  -", f)
        sys.exit(1)

    print("✅ Todas las pruebas ES/EN, custom_dialogs y auditorías Ren'Py 6.99/Python 2.7 pasaron correctamente ({} juegos base + custom_dialogs OK).".format(
        len(ns["CATALOGO_BASE"])
    ))

    if args.generar_md:
        with open(JUEGOS_MD_PATH, "w", encoding="utf-8") as fh:
            fh.write(generar_catalogo_md(ns, lang="es"))
        with open(GAMES_MD_PATH, "w", encoding="utf-8") as fh:
            fh.write(generar_catalogo_md(ns, lang="en"))
        print("📝 JUEGOS.md y GAMES.md regenerados correctamente.")


if __name__ == "__main__":
    main()

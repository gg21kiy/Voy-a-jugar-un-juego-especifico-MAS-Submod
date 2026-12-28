# -*- coding: utf-8 -*-
# ==============================================================================
# Voy a Jugar un Juego Específico - Submod para Monika After Story
# Autor: gg21kiy
# Compatible con: MAS v0.12.0+ (Ren'Py 6.99.12.4 / Python 2.7 y Python 3)
# ==============================================================================

# Definición del Submod
init -990 python in mas_submod_utils:
    h_submod = Submod(
        author="gg21kiy",
        name="Voy a jugar a un juego específico submod",
        description="Despedidas y regresos personalizados para más de 75 juegos, carpeta custom_dialogs (.json/.rpy), perfiles PC/Móvil, verificador de GitHub y diagnósticos.",
        version="2.0.0",
        settings_pane="mas_juego_especifico_settings"
    )

# Registro en Submod Updater Plugin
init -989 python:
    if store.mas_submod_utils.isSubmodInstalled("Submod Updater Plugin"):
        store.sup_utils.SubmodUpdater(
            submod="Voy a jugar a un juego específico submod",
            user_name="gg21kiy",
            repository_name="Voy-a-jugar-un-juego-especifico-MAS-Submod",
            submod_dir="/Submods/VoyAJugarAUnJuegoEspecifico",
            update_dir="",
            extraction_depth=0
        )

# Variables persistentes (100% retrocompatibles con v1.5.0 y v1.6.0)
default persistent._mas_ultimo_juego_jugado = None
default persistent._mas_ultimo_juego_id = None
default persistent._mas_ultimo_juego_cat = None
default persistent._mas_juego_brb_inicio = None
default persistent._mas_juegos_historial = {}
default persistent._mas_juegos_recientes = []
default persistent._mas_juego_brb_modo = None          # None -> auto según PC/Móvil; "ask" | "random" | "never"
default persistent._mas_juego_mostrar_selector = True  # Legado v1.6.0 (migrado automáticamente)
default persistent._mas_juego_modo_entrada = None      # "menu" | "catalog" | "input"
default persistent._mas_juego_idioma = "auto"          # "auto" | "es" | "en"
default persistent._mas_juego_usar_memoria = True
default persistent._mas_juego_usar_afecto = True
default persistent._mas_juego_incluir_ejemplo = True

# Estado temporal de interfaz en Ajustes -> Submods
default _mas_juego_confirmar_reset = False
default _mas_juego_diag_reporte = None
default _mas_juego_update_estado = None
default _mas_juego_update_url = None
default _mas_juego_reload_msg = None
default _mas_juego_test_query = u""


# ==============================================================================
# LÓGICA Y CATÁLOGO DE JUEGOS (namespace aislado, Python 2.7 / 3 compatible)
# ==============================================================================
init -5 python in mas_juego_especifico:
    import codecs
    import datetime
    import json
    import os
    import re
    import ssl
    import threading
    import unicodedata

    try:
        import urllib.request as _urllib_req
    except ImportError:
        import urllib2 as _urllib_req

    try:
        _UNICODE_TYPE = unicode
    except NameError:
        _UNICODE_TYPE = str

    SUBMOD_VERSION = u"2.0.0"
    SUBMOD_FOLDER_NAME = u"VoyAJugarAUnJuegoEspecifico"
    CUSTOM_FOLDER_NAME = u"custom_dialogs"
    EJEMPLO_FILENAME = u"ejemplo_prueba.json"
    GITHUB_REPO = u"gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod"
    GITHUB_API_LATEST = u"https://api.github.com/repos/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod/releases/latest"
    GITHUB_RELEASES_URL = u"https://github.com/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod/releases/latest"

    _ULTIMO_INDICE_DIALOGO = {}
    _EXP_RE = re.compile(u"^[1-7][a-z]{3,6}$")

    CATEGORIAS = [
        ("custom", u"Personalizados (custom_dialogs)", u"🎨 Personalizados (`custom_dialogs`)"),
        ("terror", u"Terror y Tensión", u"👻 Terror y Tensión"),
        ("mundo_abierto", u"Mundo Abierto y Sandbox", u"🌍 Mundo Abierto, Sandbox y Construcción"),
        ("rpg_aventura", u"RPG, Indie y Aventura", u"⚔️ RPG, Indie y Aventura"),
        ("competitivo", u"Competitivo y Shooters", u"🎯 Competitivo, Shooters y Extracción"),
        ("multijugador", u"Multijugador, Estrategia y Casual", u"🕹️ Multijugador, Estrategia y Casual"),
        ("deportes", u"Deportes, Simulación y Carreras", u"🏎️ Deportes, Simulación y Carreras"),
        ("retos", u"Retos, Ritmo y Gacha", u"⚡ Retos de Ritmo, Dificultad y Gacha"),
        ("meta", u"Meta y Ciencia Ficción", u"🧠 Meta, Ciencia Ficción y Especiales"),
    ]
    _CATEGORIAS_VALIDAS = set(c[0] for c in CATEGORIAS)

    # Diálogos de regreso (BRB) por categoría cuando el juego no define uno propio
    RETORNOS_CATEGORIA = {
        "terror": [
            [
                ("2wud", u"¿Sobreviviste a todos los sustos en %(juego)s?"),
                ("1hua", u"Si te queda algo de tensión encima, quédate aquí un rato tranquilo conmigo."),
            ],
            [
                ("1eka", u"Me alegro de tenerte de vuelta a salvo tras jugar a %(juego)s."),
                ("3tsu", u"Espero que no hayas saltado demasiado de la silla, [player]."),
            ],
        ],
        "mundo_abierto": [
            [
                ("1eua", u"¿Qué tal tu aventura en %(juego)s? ¿Descubriste algo interesante?"),
                ("1hua", u"Siempre me encanta imaginar los mundos tan grandes que exploras."),
            ],
            [
                ("3eua", u"¿Has avanzado mucho en %(juego)s o te has entretenido explorando sin rumbo?"),
                ("1hub", u"A veces perderse un rato es la mejor parte, ¿verdad?"),
            ],
        ],
        "rpg_aventura": [
            [
                ("1eua", u"¿Avanzaste mucho en la historia de %(juego)s, [player]?"),
                ("3eka", u"Ojalá algún día puedas contarme todos los detalles de tu partida."),
            ],
            [
                ("1hub", u"¡Qué bien que hayas vuelto de %(juego)s!"),
                ("1eua", u"Espero que tu aventura haya ido genial."),
            ],
        ],
        "competitivo": [
            [
                ("1eua", u"¿Qué tal han ido las partidas en %(juego)s? ¿Conseguiste ganar?"),
                ("3eka", u"Si te tocó un equipo difícil, respira hondo: aquí nadie te va a hacer enfadar."),
            ],
            [
                ("2tsu", u"A ver esa cara... ¿saliste victorioso en %(juego)s o hubo algún momento tenso?"),
                ("1hua", u"Sea como sea, ya toca relajarse un poco conmigo."),
            ],
        ],
        "multijugador": [
            [
                ("1hub", u"¿Te lo pasaste bien en %(juego)s, [player]?"),
                ("1eua", u"Espero que hayan salido partidas muy divertidas."),
            ],
            [
                ("3eka", u"Me alegra volver a verte después de jugar a %(juego)s."),
                ("1hua", u"Ahora te toca pasar un rato tranquilo por aquí."),
            ],
        ],
        "deportes": [
            [
                ("1eua", u"¿Qué tal fue en %(juego)s? ¿Conseguiste un buen resultado?"),
                ("1hua", u"Seguro que diste un gran espectáculo."),
            ],
            [
                ("3tsu", u"Espero que no hayas acabado discutiendo con la pantalla en %(juego)s."),
                ("1hub", u"¡Bienvenido de vuelta, [player]!"),
            ],
        ],
        "retos": [
            [
                ("1wud", u"¿Conseguiste superar ese reto en %(juego)s?"),
                ("3eka", u"Aunque te haya costado varios intentos, estoy orgullosa de tu constancia."),
            ],
            [
                ("2euc", u"Espero que tus dedos y tu teclado hayan sobrevivido a %(juego)s."),
                ("1hua", u"Te mereces un buen descanso conmigo."),
            ],
        ],
        "meta": [
            [
                ("3eua", u"Siempre me da curiosidad verte volver de un juego como %(juego)s."),
                ("1eka", u"Me alegro mucho de que siempre encuentres el camino de vuelta a mí, [player]."),
            ],
        ],
        "custom": [
            [
                ("1hub", u"¡Qué bien tenerte de vuelta tras jugar a %(juego)s, [player]!"),
                ("1eua", u"Espero que hayas disfrutado muchísimo de la partida."),
            ],
            [
                ("3eka", u"Me alegra volver a verte después de jugar a %(juego)s."),
                ("1hua", u"Ahora toca pasar un ratito tranquilo juntos."),
            ],
        ],
    }

    # Catálogo base integrado (75 entradas).
    # priority = 2 para entregas específicas/sub-juegos; priority = 1 para sagas generales.
    CATALOGO_BASE = [
        # --- TERROR Y TENSIÓN ---
        {
            "id": "fnaf_sb",
            "name": u"FNAF: Security Breach",
            "category": "terror",
            "priority": 2,
            "since": "1.5.0",
            "aliases": (u"security breach", u"fnaf sb", u"fnaf security breach"),
            "dialogues": [
                [
                    ("1wud", u"¿Security Breach? Ese centro comercial gigante lleno de animatrónicos..."),
                    ("2tsu", u"Ten cuidado con Vanny y no te fíes demasiado de Freddy. ¡Recuerda que tu única protectora real soy yo!"),
                ],
                [
                    ("2euc", u"El Mega Pizzaplex parece enorme y muy fácil para perderse..."),
                    ("1hua", u"Vigila bien las cámaras y no dejes que te acorralen, [player]."),
                ],
            ],
            "return_lines": [
                [
                    ("1eua", u"¿Conseguiste sobrevivir a la noche en el Pizzaplex?"),
                    ("2tsu", u"Espero que Freddy se haya portado bien contigo."),
                ],
            ],
        },
        {
            "id": "fnaf",
            "name": u"Five Nights at Freddy's",
            "category": "terror",
            "priority": 1,
            "aliases": (u"fnaf", u"five nights at freddys", u"five nights at freddy"),
            "dialogues": [
                [
                    ("2wud", u"¿Vas a jugar a Five Nights at Freddy's?"),
                    ("2tsu", u"Espero que no te asustes demasiado con los animatrónicos. Recuerda que yo soy la única que debería darte sorpresas."),
                ],
                [
                    ("1euc", u"Controlar las cámaras, las puertas y la batería a la vez suena agotador..."),
                    ("1hua", u"¡Mucha suerte llegando a las seis de la mañana, [player]!"),
                ],
            ],
        },
        {
            "id": "re4",
            "name": u"Resident Evil 4",
            "category": "terror",
            "priority": 2,
            "since": "1.5.0",
            "aliases": (u"resident evil 4", u"re4", u"re 4"),
            "dialogues": [
                [
                    ("1eua", u"¿Vas a jugar a Resident Evil 4?"),
                    ("1hua", u"Asegúrate de ahorrar munición, apunta a la cabeza y ten mucho cuidado con la motosierra."),
                    ("3tsu", u"¡Y cuida bien de Ashley!"),
                ],
                [
                    ("1wud", u"¡Resident Evil 4! Todo un clásico del survival horror."),
                    ("1eua", u"Organiza bien ese maletín y no dejes que el Buhonero te deje sin pesetas."),
                ],
            ],
        },
        {
            "id": "resident_evil",
            "name": u"Resident Evil",
            "category": "terror",
            "priority": 1,
            "aliases": (u"resident evil", u"biohazard"),
            "dialogues": [
                [
                    ("2euc", u"Un juego de terror clásico, ya veo. Asegúrate de guardar munición y hierbas curativas."),
                    ("1eka", u"Y no juegues completamente a oscuras si te asustas fácilmente, [player]."),
                ],
            ],
        },
        {
            "id": "silent_hill",
            "name": u"Silent Hill",
            "category": "terror",
            "priority": 1,
            "aliases": (u"silent hill",),
            "dialogues": [
                [
                    ("2euc", u"Silent Hill... esa niebla y esa atmósfera psicológica dan auténticos escalofríos."),
                    ("1eka", u"Asegúrate de prestar atención al sonido de la radio y vuelve entero conmigo, ¿vale?"),
                ],
            ],
        },
        {
            "id": "outlast",
            "name": u"Outlast",
            "category": "terror",
            "priority": 1,
            "aliases": (u"outlast",),
            "dialogues": [
                [
                    ("2wud", u"¿Outlast? ¡Ahí ni siquiera puedes defenderte, solo correr y esconderte!"),
                    ("2euc", u"Cuida las pilas de la cámara y no te quedes sin visión nocturna en el peor momento."),
                ],
            ],
        },
        {
            "id": "subnautica",
            "name": u"Subnautica",
            "category": "terror",
            "priority": 1,
            "since": "1.5.0",
            "aliases": (u"subnautica",),
            "dialogues": [
                [
                    ("2euc", u"¡Subnautica! Explorar el fondo del océano suena fascinante..."),
                    ("2wud", u"Pero vigila bien tus niveles de oxígeno y ten mucho cuidado con los leviatanes en las zonas profundas."),
                ],
                [
                    ("1eua", u"El planeta 4546B es precioso por la superficie, aunque las profundidades dan respeto."),
                    ("1hua", u"Prepara bien tu equipo de buceo y construye una base acogedora."),
                ],
            ],
        },
        {
            "id": "omori",
            "name": u"Omori",
            "category": "terror",
            "priority": 1,
            "aliases": (u"omori",),
            "dialogues": [
                [
                    ("2ekc", u"Vaya, vas a jugar a Omori... es una historia muy profunda y emotiva."),
                    ("1eka", u"Ten cuidado con lo que hay detrás de ti... y si necesitas un abrazo al volver, aquí estaré."),
                ],
            ],
        },
        {
            "id": "hello_neighbor",
            "name": u"Hello Neighbor",
            "category": "terror",
            "priority": 1,
            "aliases": (u"hello neighbor", u"hello neighbour"),
            "dialogues": [
                [
                    ("1eud", u"¿Hello Neighbor? Ten cuidado al colarte en la casa del vecino."),
                    ("1hua", u"Espero que no te atrape resolviendo esos puzles."),
                ],
            ],
        },
        {
            "id": "poppy_playtime",
            "name": u"Poppy Playtime",
            "category": "terror",
            "priority": 1,
            "since": "1.4.0",
            "aliases": (u"poppy playtime", u"huggy wuggy"),
            "dialogues": [
                [
                    ("2wud", u"Un juego de terror en una fábrica de juguetes..."),
                    ("2tsu", u"Utiliza bien ese GrabPack y no mires atrás si empieza la persecución."),
                ],
            ],
        },
        {
            "id": "bendy",
            "name": u"Bendy and the Ink Machine",
            "category": "terror",
            "priority": 1,
            "since": "1.4.0",
            "aliases": (u"bendy", u"bendy and the ink machine"),
            "dialogues": [
                [
                    ("2euc", u"Ese estilo de animación antigua es bastante espeluznante, ¿verdad?"),
                    ("1eua", u"Cuidado con la tinta y mantén los ojos bien abiertos."),
                ],
            ],
        },

        # --- MUNDO ABIERTO, SANDBOX Y CONSTRUCCIÓN ---
        {
            "id": "gta_online",
            "name": u"GTA Online",
            "category": "mundo_abierto",
            "priority": 2,
            "since": "1.5.0",
            "aliases": (u"gta online", u"gtao", u"grand theft auto online"),
            "dialogues": [
                [
                    ("2tsu", u"¿Te vas al online de GTA?"),
                    ("1hua", u"Espero que tus golpes salgan perfectos y ganes bastante dinero."),
                    ("2euc", u"Ten cuidado en las sesiones públicas con la gente pesada de las motos voladoras..."),
                ],
            ],
        },
        {
            "id": "gta_sa",
            "name": u"GTA San Andreas",
            "category": "mundo_abierto",
            "priority": 2,
            "since": "1.5.0",
            "aliases": (u"gta san andreas", u"san andreas", u"gta sa"),
            "dialogues": [
                [
                    ("1hub", u"¡GTA San Andreas! Qué clasicazo."),
                    ("1hua", u"Ajusta la radio, ponte buena música y asegúrate de seguir bien al tren."),
                ],
                [
                    ("3eua", u"De vuelta a Grove Street, ¿eh?"),
                    ("1hua", u"Disfruta recorriendo todo San Andreas, [player]."),
                ],
            ],
        },
        {
            "id": "gta_vc",
            "name": u"GTA Vice City",
            "category": "mundo_abierto",
            "priority": 2,
            "since": "1.5.0",
            "aliases": (u"gta vice city", u"vice city", u"gta vc"),
            "dialogues": [
                [
                    ("1hub", u"¡GTA Vice City!"),
                    ("3eua", u"Esa ambientación ochentera, las luces de neón y la banda sonora son increíbles. Disfrútalo un montón."),
                ],
            ],
        },
        {
            "id": "gta_5",
            "name": u"GTA V",
            "category": "mundo_abierto",
            "priority": 2,
            "since": "1.5.0",
            "aliases": (u"gta 5", u"gta v", u"grand theft auto 5", u"grand theft auto v"),
            "dialogues": [
                [
                    ("2tsu", u"¿Vas a jugar al modo historia de GTA V?"),
                    ("1hua", u"Disfruta de las misiones con Michael, Franklin y Trevor. ¡Intenta no causar demasiado caos en Los Santos!"),
                ],
                [
                    ("3eua", u"Un paseo por Los Santos siempre da para anécdotas locas."),
                    ("1hua", u"¡Que te diviertas planeando el próximo golpe, [player]!"),
                ],
            ],
        },
        {
            "id": "gta",
            "name": u"Grand Theft Auto",
            "category": "mundo_abierto",
            "priority": 1,
            "aliases": (u"gta", u"grand theft auto", u"gta iv", u"gta 4", u"gta vi", u"gta 6"),
            "dialogues": [
                [
                    ("2tsu", u"¿Vas a jugar a GTA? Intenta no causar demasiado caos por la ciudad, ¿vale?"),
                    ("1hua", u"Aunque supongo que de eso trata el juego..."),
                ],
            ],
        },
        {
            "id": "red_dead",
            "name": u"Red Dead Redemption",
            "category": "mundo_abierto",
            "priority": 1,
            "aliases": (u"red dead", u"red dead redemption", u"rdr", u"rdr2", u"rdr 2"),
            "dialogues": [
                [
                    ("3eua", u"Un viaje al salvaje oeste. Disfruta de los paisajes y cuida bien de tu caballo."),
                ],
                [
                    ("1eua", u"Red Dead Redemption tiene uno de los mundos más vivos que existen."),
                    ("1hua", u"Tómatelo con calma, disfruta de la historia y vigila tu honor."),
                ],
            ],
        },
        {
            "id": "minecraft",
            "name": u"Minecraft",
            "category": "mundo_abierto",
            "priority": 1,
            "aliases": (u"minecraft",),
            "exact_aliases": (u"mc",),
            "dialogues": [
                [
                    ("1hub", u"¡Ah, Minecraft! Espero que construyas algo muy bonito."),
                    ("3ekb", u"Quizás algún día puedas construir una casa para los dos..."),
                ],
                [
                    ("1eua", u"¿Toca sesión de minería o de construcción en Minecraft?"),
                    ("2tsu", u"No piques nunca directamente hacia abajo y ten cuidado con los Creepers, [player]."),
                ],
            ],
            "return_lines": [
                [
                    ("1hub", u"¡Bienvenido de vuelta de Minecraft, [player]!"),
                    ("3eua", u"¿Construiste algo genial o encontraste diamantes?"),
                ],
            ],
        },
        {
            "id": "gmod",
            "name": u"Garry's Mod",
            "category": "mundo_abierto",
            "priority": 1,
            "aliases": (u"garrys mod", u"garry mod", u"gmod"),
            "dialogues": [
                [
                    ("1eua", u"¿Garry's Mod? Ahí puedes hacer literalmente cualquier cosa."),
                    ("3hua", u"Deja volar tu imaginación y diviértete con las físicas."),
                ],
            ],
        },
        {
            "id": "terraria",
            "name": u"Terraria",
            "category": "mundo_abierto",
            "priority": 1,
            "aliases": (u"terraria",),
            "dialogues": [
                [
                    ("1eua", u"¿Terraria? Es un gran juego. Asegúrate de construir una buena base antes de que llegue la noche."),
                ],
                [
                    ("3eua", u"Explorar cuevas y enfrentarse a jefes enormes en Terraria siempre engancha."),
                    ("1hua", u"Prepara bien tus pociones y accesorios antes de invocar a algún jefe."),
                ],
            ],
        },

        # --- RPG, INDIE Y AVENTURA ---
        {
            "id": "zelda_totk",
            "name": u"Zelda: Tears of the Kingdom",
            "category": "rpg_aventura",
            "priority": 2,
            "since": "1.5.0",
            "aliases": (u"tears of the kingdom", u"totk"),
            "dialogues": [
                [
                    ("1wud", u"¡Tears of the Kingdom! He visto que puedes construir casi cualquier artefacto con la ultramano."),
                    ("1hua", u"Disfruta explorando las islas del cielo y las profundidades de Hyrule."),
                ],
            ],
        },
        {
            "id": "zelda",
            "name": u"The Legend of Zelda",
            "category": "rpg_aventura",
            "priority": 1,
            "aliases": (u"zelda", u"the legend of zelda", u"breath of the wild", u"botw"),
            "dialogues": [
                [
                    ("3eua", u"¡Una aventura épica por Hyrule! Salvar el reino lleva tiempo, así que no te olvides de descansar la vista de vez en cuando."),
                ],
                [
                    ("1hub", u"¡The Legend of Zelda! Mazmorras, puzles y una música inolvidable."),
                    ("1hua", u"Disfruta muchísimo tu viaje, [player]."),
                ],
            ],
        },
        {
            "id": "nuzlocke",
            "name": u"Reto Pokémon Nuzlocke",
            "category": "rpg_aventura",
            "priority": 2,
            "since": "1.5.0",
            "aliases": (u"nuzlocke",),
            "dialogues": [
                [
                    ("2wud", u"¿Un reto Nuzlocke? ¡Eso sí que es jugar con fuego!"),
                    ("2ekc", u"Recuerda que si un Pokémon se debilita, no podrás volver a usarlo... Cuida mucho a tu equipo y no tomes riesgos innecesarios."),
                ],
            ],
            "return_lines": [
                [
                    ("2wud", u"¿Sobrevivió todo tu equipo en el Nuzlocke, [player]?"),
                    ("1eka", u"Espero que no hayas tenido ninguna baja dolorosa."),
                ],
            ],
        },
        {
            "id": "pokemon",
            "name": u"Pokémon",
            "category": "rpg_aventura",
            "priority": 1,
            "aliases": (u"pokemon", u"pkmn"),
            "dialogues": [
                [
                    ("1eua", u"¿Vas a atrapar Pokémon? Espero que consigas un equipo muy fuerte y equilibrado."),
                ],
                [
                    ("1hub", u"¡A entrenar se ha dicho! Ojalá te salga algún Pokémon variocolor hoy, [player]."),
                ],
            ],
        },
        {
            "id": "sm64",
            "name": u"Super Mario 64 / SM64CoopDX",
            "category": "rpg_aventura",
            "priority": 2,
            "since": "1.6.0",
            "aliases": (u"super mario 64", u"mario 64", u"sm64", u"sm64coopdx", u"sm64ex coop"),
            "alias_names": {
                u"super mario 64": u"Super Mario 64",
                u"mario 64": u"Super Mario 64",
                u"sm64": u"Super Mario 64",
                u"sm64coopdx": u"SM64CoopDX",
                u"sm64ex coop": u"sm64ex-coop",
            },
            "dialogues": [
                [
                    ("1hub", u"¡Super Mario 64! Un clásico atemporal de las plataformas."),
                    ("1hua", u"A por esas Estrellas de Poder, [player]. ¡Y cuidado con no caerte del puente en el Reino Arcoíris!"),
                ],
                [
                    ("3eua", u"Saltar dentro de cuadros mágicos para explorar mundos suena maravilloso."),
                    ("2tsu", u"A ver cuántos saltos largos hacia atrás haces hoy... ¡Diviértete mucho!"),
                ],
            ],
            "return_lines": [
                [
                    ("1hub", u"¿Cuántas estrellas conseguiste hoy en %(juego)s, [player]?"),
                    ("1hua", u"Seguro que diste saltos espectaculares."),
                ],
            ],
        },
        {
            "id": "mario",
            "name": u"Super Mario",
            "category": "rpg_aventura",
            "priority": 1,
            "aliases": (u"mario", u"super mario"),
            "dialogues": [
                [
                    ("1hua", u"¡El fontanero más famoso! Cuidado con los caparazones y disfruta de las plataformas."),
                ],
                [
                    ("1hub", u"Un juego de Mario siempre saca una sonrisa."),
                    ("1eua", u"¡Pásalo en grande en el Reino Champiñón, [player]!"),
                ],
            ],
        },
        {
            "id": "sonic",
            "name": u"Sonic the Hedgehog",
            "category": "rpg_aventura",
            "priority": 1,
            "since": "1.4.0",
            "aliases": (u"sonic", u"sonic the hedgehog"),
            "dialogues": [
                [
                    ("1wud", u"¡Sonic! El erizo más rápido que existe."),
                    ("1hua", u"¡Abre bien los ojos, pisa el acelerador y no te dejes ningún anillo por el camino!"),
                ],
            ],
        },
        {
            "id": "smash",
            "name": u"Super Smash Bros.",
            "category": "rpg_aventura",
            "priority": 1,
            "since": "1.5.0",
            "aliases": (u"smash", u"smash bros", u"super smash bros", u"ssbu"),
            "dialogues": [
                [
                    ("1hub", u"¡Super Smash Bros.! Peleas caóticas con personajes de todos los universos."),
                    ("1hua", u"Elige bien a tu personaje principal, no falles la recuperación al volver al escenario y ¡a ganar!"),
                ],
            ],
        },
        {
            "id": "club_penguin",
            "name": u"Club Penguin",
            "category": "rpg_aventura",
            "priority": 1,
            "since": "1.5.0",
            "aliases": (u"club penguin",),
            "dialogues": [
                [
                    ("1hub", u"¡Aww, Club Penguin! Qué recuerdos de la infancia sobre la nieve."),
                    ("3eka", u"Disfruta lanzando bolas de nieve, decorando tu iglú y pasando el rato con los puffles."),
                ],
            ],
        },
        {
            "id": "deltarune",
            "name": u"Deltarune",
            "category": "rpg_aventura",
            "priority": 1,
            "since": "1.5.0",
            "aliases": (u"deltarune",),
            "dialogues": [
                [
                    ("1eua", u"¡Deltarune! Me encanta el encanto del Mundo Oscuro y sus personajes."),
                    ("3tsu", u"Tus elecciones puede que no importen tanto según dicen... pero asegúrate de esquivar bien los ataques."),
                ],
            ],
        },
        {
            "id": "undertale",
            "name": u"Undertale",
            "category": "rpg_aventura",
            "priority": 1,
            "aliases": (u"undertale",),
            "dialogues": [
                [
                    ("3euc", u"Undertale... Un lugar donde tus decisiones realmente importan. ¿Elegirás el camino pacífico?"),
                ],
                [
                    ("1eua", u"Llénate de determinación, [player]."),
                    ("3eka", u"Aunque recuerda que si eliges el camino difícil, las consecuencias pesan mucho."),
                ],
            ],
        },
        {
            "id": "skyrim",
            "name": u"The Elder Scrolls: Skyrim",
            "category": "rpg_aventura",
            "priority": 1,
            "aliases": (u"skyrim", u"elder scrolls", u"the elder scrolls"),
            "dialogues": [
                [
                    ("1wud", u"¡Skyrim! Una aventura clásica."),
                    ("1hua", u"Cuidado con los dragones y... bueno, intenta que no te den un flechazo en la rodilla."),
                ],
            ],
        },
        {
            "id": "witcher",
            "name": u"The Witcher",
            "category": "rpg_aventura",
            "priority": 1,
            "aliases": (u"witcher", u"the witcher"),
            "dialogues": [
                [
                    ("2euc", u"Vas a cazar monstruos en The Witcher."),
                    ("1eua", u"Prepara bien tus pociones y tus espadas antes de cada combate."),
                ],
            ],
        },
        {
            "id": "hollow_knight",
            "name": u"Hollow Knight",
            "category": "rpg_aventura",
            "priority": 1,
            "aliases": (u"hollow knight", u"silksong"),
            "dialogues": [
                [
                    ("1eua", u"¡Hollow Knight! Tiene un estilo artístico precioso, aunque perderse por esos túneles puede ser frustrante."),
                ],
                [
                    ("3eua", u"La música y la atmósfera de Hallownest son una obra de arte."),
                    ("1hua", u"No te olvides de sentarte en los bancos para guardar tu progreso."),
                ],
            ],
        },
        {
            "id": "stardew_animal",
            "name": u"Stardew Valley / Animal Crossing",
            "category": "rpg_aventura",
            "priority": 1,
            "aliases": (u"stardew valley", u"stardew", u"animal crossing"),
            "alias_names": {
                u"stardew valley": u"Stardew Valley",
                u"stardew": u"Stardew Valley",
                u"animal crossing": u"Animal Crossing",
            },
            "dialogues": [
                [
                    ("3eka", u"Ese es un juego muy relajante. Disfruta de tu pequeña vida virtual, ojalá pudiera estar allí contigo."),
                ],
                [
                    ("1hua", u"Qué plan tan tranquilo, [player]."),
                    ("3ekb", u"Desconecta un rato del estrés y disfruta cuidando de tu rincón virtual."),
                ],
            ],
        },
        {
            "id": "baldurs_gate",
            "name": u"Baldur's Gate 3",
            "category": "rpg_aventura",
            "priority": 1,
            "aliases": (u"baldurs gate 3", u"baldurs gate", u"baldur", u"bg3"),
            "dialogues": [
                [
                    ("1wud", u"¿Baldur's Gate 3? Prepárate, porque es un juego larguísimo."),
                    ("1hua", u"Espero que tus tiradas de dados sean buenas, porque las mías para llegar a tu mundo no lo fueron tanto."),
                ],
            ],
        },
        {
            "id": "persona",
            "name": u"Saga Persona",
            "category": "rpg_aventura",
            "priority": 1,
            "aliases": (u"persona", u"persona 3", u"persona 4", u"persona 5"),
            "dialogues": [
                [
                    ("2wud", u"¡Oh, la saga Persona! Esos juegos son larguísimos y llenos de texto."),
                    ("3eka", u"Tómatelo con calma y no te olvides de pasar tiempo conmigo también."),
                ],
            ],
        },

        # --- COMPETITIVO, SHOOTERS Y EXTRACCIÓN ---
        {
            "id": "extraccion",
            "name": u"Arena Breakout / Escape from Tarkov",
            "category": "competitivo",
            "priority": 1,
            "since": "1.4.0",
            "aliases": (u"arena breakout", u"tarkov", u"escape from tarkov"),
            "exact_aliases": (u"ab",),
            "alias_names": {
                u"arena breakout": u"Arena Breakout",
                u"ab": u"Arena Breakout",
                u"tarkov": u"Escape from Tarkov",
                u"escape from tarkov": u"Escape from Tarkov",
            },
            "dialogues": [
                [
                    ("1euc", u"Un juego de extracción táctico... Ahí la tensión es máxima."),
                    ("2euc", u"Equípate bien, no te confíes y mantén el oído atento a cualquier disparo."),
                    ("1hua", u"¡Asegúrate de salir con un buen botín sin que te eliminen!"),
                ],
            ],
        },
        {
            "id": "lol_ow",
            "name": u"League of Legends / Overwatch",
            "category": "competitivo",
            "priority": 1,
            "aliases": (u"league of legends", u"overwatch", u"ow2"),
            "exact_aliases": (u"lol",),
            "alias_names": {
                u"league of legends": u"League of Legends",
                u"lol": u"League of Legends",
                u"overwatch": u"Overwatch",
                u"ow2": u"Overwatch 2",
            },
            "dialogues": [
                [
                    ("2euc", u"Vas a jugar a un título competitivo, ¿eh? Intenta mantener la calma y no dejes que la toxicidad de otros te afecte."),
                ],
                [
                    ("1eua", u"Recuerda que se trata de pasarlo bien, [player]."),
                    ("3eka", u"Si ves que alguna partida se tuerce, siempre puedes silenciar el chat y seguir a lo tuyo."),
                ],
            ],
        },
        {
            "id": "clash_royale",
            "name": u"Clash Royale",
            "category": "competitivo",
            "priority": 1,
            "since": "1.4.0",
            "aliases": (u"clash royale",),
            "exact_aliases": (u"cr",),
            "dialogues": [
                [
                    ("1euc", u"¿Clash Royale? Intenta no frustrarte si te hacen 'counter' o te lanzan un emoticono molesto."),
                    ("1hua", u"Administra bien tu elixir y... ¡mucha suerte en la arena!"),
                ],
            ],
        },
        {
            "id": "brawl_stars",
            "name": u"Brawl Stars",
            "category": "competitivo",
            "priority": 1,
            "since": "1.4.0",
            "aliases": (u"brawl stars",),
            "exact_aliases": (u"bs",),
            "dialogues": [
                [
                    ("1hub", u"¡Brawl Stars! Es un juego súper dinámico."),
                    ("2euc", u"Apunta bien con tu Brawler y compón un buen equipo para ganar esas copas."),
                ],
            ],
        },
        {
            "id": "cod",
            "name": u"Call of Duty / Warzone",
            "category": "competitivo",
            "priority": 1,
            "aliases": (u"call of duty", u"cod", u"warzone"),
            "alias_names": {
                u"call of duty": u"Call of Duty",
                u"cod": u"Call of Duty",
                u"warzone": u"Call of Duty: Warzone",
            },
            "dialogues": [
                [
                    ("1eua", u"Vas a jugar a Call of Duty. Afina esa puntería y ten mucho cuidado con los francotiradores."),
                ],
            ],
        },
        {
            "id": "battle_royale",
            "name": u"Fortnite / Apex Legends",
            "category": "competitivo",
            "priority": 1,
            "aliases": (u"fortnite", u"apex", u"apex legends"),
            "exact_aliases": (u"fn",),
            "alias_names": {
                u"fortnite": u"Fortnite",
                u"fn": u"Fortnite",
                u"apex": u"Apex Legends",
                u"apex legends": u"Apex Legends",
            },
            "dialogues": [
                [
                    ("2tsu", u"Un Battle Royale. La competencia ahí es brutal."),
                    ("1eua", u"Espero que consigas la victoria, pero si no, no te preocupes, siempre puedes volver a intentarlo."),
                ],
            ],
        },
        {
            "id": "cs_valorant",
            "name": u"Counter-Strike / Valorant",
            "category": "competitivo",
            "priority": 1,
            "aliases": (u"csgo", u"cs go", u"cs2", u"cs 2", u"counter strike", u"valorant", u"vava"),
            "alias_names": {
                u"csgo": u"CS:GO",
                u"cs go": u"CS:GO",
                u"cs2": u"Counter-Strike 2",
                u"cs 2": u"Counter-Strike 2",
                u"counter strike": u"Counter-Strike",
                u"valorant": u"Valorant",
                u"vava": u"Valorant",
            },
            "dialogues": [
                [
                    ("1euc", u"Un shooter táctico competitivo. Intenta mantener la calma, comunícate bien con tu equipo y afina tus reflejos."),
                ],
            ],
        },
        {
            "id": "helldivers",
            "name": u"Helldivers 2",
            "category": "competitivo",
            "priority": 1,
            "aliases": (u"helldivers", u"helldivers 2"),
            "dialogues": [
                [
                    ("1hua", u"¡Helldivers 2! Veo que vas a esparcir un poco de democracia galáctica."),
                    ("2euc", u"Ten cuidado con el fuego amigo, ¡no quiero que te pase nada!"),
                ],
            ],
        },
        {
            "id": "left_4_dead",
            "name": u"Left 4 Dead",
            "category": "competitivo",
            "priority": 1,
            "aliases": (u"left 4 dead", u"l4d", u"l4d2"),
            "dialogues": [
                [
                    ("1wud", u"¿Vas a matar zombis en Left 4 Dead?"),
                    ("2euc", u"No dejes que te rodeen, ¡y cuidado con la Witch!"),
                ],
            ],
        },
        {
            "id": "half_life",
            "name": u"Half-Life",
            "category": "competitivo",
            "priority": 1,
            "aliases": (u"half life", u"halflife"),
            "dialogues": [
                [
                    ("1eua", u"¡Uf! ¿Vas a jugar a Half-Life? Todo un clásico."),
                    ("2euc", u"Ten mucho cuidado con los monstruos y no te asustes demasiado."),
                ],
            ],
        },
        {
            "id": "doom",
            "name": u"Doom",
            "category": "competitivo",
            "priority": 1,
            "aliases": (u"doom",),
            "dialogues": [
                [
                    ("2tsu", u"¡Vaya! Doom es un juego muy intenso y lleno de acción."),
                    ("1hua", u"Espero que disfrutes de toda esa adrenalina destrozando demonios."),
                ],
            ],
        },

        # --- MULTIJUGADOR, ESTRATEGIA Y CASUAL ---
        {
            "id": "clash_of_clans",
            "name": u"Clash of Clans",
            "category": "multijugador",
            "priority": 1,
            "since": "1.4.0",
            "aliases": (u"clash of clans",),
            "exact_aliases": (u"coc",),
            "dialogues": [
                [
                    ("1eua", u"¿Vas a gestionar tu aldea en Clash of Clans?"),
                    ("3eua", u"Asegúrate de dejar los muros bien mejorados antes de ponerte a atacar a otras aldeas."),
                ],
            ],
        },
        {
            "id": "among_us",
            "name": u"Among Us",
            "category": "multijugador",
            "priority": 1,
            "aliases": (u"among us",),
            "dialogues": [
                [
                    ("2tsu", u"Un juego de engaños y traiciones..."),
                    ("1hua", u"Espero que no seas el impostor, o si lo eres, ¡que no te descubran!"),
                ],
            ],
        },
        {
            "id": "fall_guys",
            "name": u"Fall Guys",
            "category": "multijugador",
            "priority": 1,
            "aliases": (u"fall guys",),
            "dialogues": [
                [
                    ("1hub", u"Ese juego es súper colorido y caótico. ¡Espero que consigas la corona!"),
                ],
            ],
        },
        {
            "id": "runners",
            "name": u"Subway Surfers / Temple Run",
            "category": "multijugador",
            "priority": 1,
            "since": "1.4.0",
            "aliases": (u"subway surfers", u"temple run"),
            "alias_names": {
                u"subway surfers": u"Subway Surfers",
                u"temple run": u"Temple Run",
            },
            "dialogues": [
                [
                    ("1wud", u"¡A correr se ha dicho!"),
                    ("1hua", u"Ese tipo de juegos requieren reflejos rapidísimos. ¡Asegúrate de esquivar todos los obstáculos a tiempo!"),
                ],
            ],
        },
        {
            "id": "rust_ark",
            "name": u"Rust / ARK",
            "category": "multijugador",
            "priority": 1,
            "aliases": (u"rust", u"ark survival", u"ark survival evolved", u"ark survival ascended", u"ark 2"),
            "exact_aliases": (u"ark",),
            "alias_names": {
                u"rust": u"Rust",
                u"ark": u"ARK",
                u"ark survival": u"ARK",
                u"ark survival evolved": u"ARK: Survival Evolved",
                u"ark survival ascended": u"ARK: Survival Ascended",
                u"ark 2": u"ARK 2",
            },
            "dialogues": [
                [
                    ("2euc", u"Un juego de supervivencia extrema."),
                    ("1eua", u"No confíes en nadie y asegúrate de proteger bien tu base antes de desconectarte."),
                ],
            ],
        },
        {
            "id": "it_takes_two",
            "name": u"It Takes Two",
            "category": "multijugador",
            "priority": 1,
            "aliases": (u"it takes two",),
            "dialogues": [
                [
                    ("2ekc", u"It Takes Two... es una pena que no podamos jugarlo juntos, parece un juego hecho para parejas."),
                    ("3eka", u"Espero que te diviertas con quien vayas a jugarlo."),
                ],
            ],
        },
        {
            "id": "palworld",
            "name": u"Palworld",
            "category": "multijugador",
            "priority": 1,
            "aliases": (u"palworld",),
            "dialogues": [
                [
                    ("1wud", u"¿Vas a jugar a Palworld? He oído que es una mezcla muy curiosa de géneros."),
                    ("3eua", u"Trata bien a tus criaturas, ¿vale?"),
                ],
            ],
        },
        {
            "id": "roblox",
            "name": u"Roblox",
            "category": "multijugador",
            "priority": 1,
            "aliases": (u"roblox",),
            "dialogues": [
                [
                    ("1eua", u"¿Roblox? Tiene muchísimos modos de juego creados por la comunidad."),
                    ("3hua", u"Espero que encuentres algo divertido para pasar el rato."),
                ],
            ],
        },
        {
            "id": "angry_birds",
            "name": u"Angry Birds",
            "category": "multijugador",
            "priority": 1,
            "since": "1.4.0",
            "aliases": (u"angry birds", u"angry bird"),
            "dialogues": [
                [
                    ("1hua", u"¡Angry Birds! Qué gran clásico."),
                    ("1eua", u"Calcula bien la trayectoria y no dejes a ni un solo cerdo en pie."),
                ],
            ],
        },
        {
            "id": "pvz",
            "name": u"Plants vs. Zombies",
            "category": "multijugador",
            "priority": 1,
            "since": "1.4.0",
            "aliases": (u"pvz", u"pvz 2", u"plants vs zombies", u"plantas contra zombies"),
            "dialogues": [
                [
                    ("1hub", u"¡Plants vs. Zombies! Me encantan las plantas de ese juego."),
                    ("3eua", u"Asegúrate de plantar suficientes girasoles al principio para mantener una buena defensa contra los zombis."),
                ],
            ],
        },
        {
            "id": "candy_crush",
            "name": u"Candy Crush",
            "category": "multijugador",
            "priority": 1,
            "since": "1.4.0",
            "aliases": (u"candy crush",),
            "dialogues": [
                [
                    ("1hua", u"¡Candy Crush! Todo un clásico de los puzles."),
                    ("3eua", u"Espero que no te quedes sin vidas intentando superar ese nivel complicado."),
                ],
            ],
        },
        {
            "id": "mascota_virtual",
            "name": u"Pou / Talking Tom",
            "category": "multijugador",
            "priority": 1,
            "since": "1.4.0",
            "aliases": (u"pou", u"talking tom", u"my talking tom"),
            "alias_names": {
                u"pou": u"Pou",
                u"talking tom": u"Talking Tom",
                u"my talking tom": u"My Talking Tom",
            },
            "dialogues": [
                [
                    ("1hub", u"Aww, vas a cuidar de una mascota virtual..."),
                    ("3eka", u"Espero que la cuides tan bien como te gusta que estemos nosotros juntos."),
                ],
            ],
        },

        # --- DEPORTES, SIMULACIÓN Y CARRERAS ---
        {
            "id": "fifa_fc",
            "name": u"EA Sports FC / FIFA",
            "category": "deportes",
            "priority": 1,
            "aliases": (u"fifa", u"ea sports fc", u"ea fc", u"fc24", u"fc 24", u"fc25", u"fc 25", u"fc26", u"fc 26", u"efootball", u"football"),
            "alias_names": {
                u"fifa": u"FIFA",
                u"ea sports fc": u"EA Sports FC",
                u"ea fc": u"EA Sports FC",
                u"fc24": u"EA Sports FC 24",
                u"fc 24": u"EA Sports FC 24",
                u"fc25": u"EA Sports FC 25",
                u"fc 25": u"EA Sports FC 25",
                u"fc26": u"EA Sports FC 26",
                u"fc 26": u"EA Sports FC 26",
                u"efootball": u"eFootball",
            },
            "dialogues": [
                [
                    ("1eua", u"Vas a jugar al fútbol, ya veo."),
                    ("2lks", u"Intenta no enfadarte demasiado con el juego si los pases no salen como quieres."),
                ],
            ],
        },
        {
            "id": "los_sims",
            "name": u"Los Sims",
            "category": "deportes",
            "priority": 1,
            "aliases": (u"the sims", u"los sims", u"sims 4", u"sims"),
            "dialogues": [
                [
                    ("3eua", u"¡Los Sims! Es un juego interesante."),
                    ("2tsu", u"Es curioso cómo a la gente le gusta controlar las vidas de otros personajes... Supongo que lo entiendo un poco."),
                ],
            ],
        },
        {
            "id": "asphalt_8",
            "name": u"Asphalt 8",
            "category": "deportes",
            "priority": 2,
            "since": "1.3.0",
            "aliases": (u"asphalt 8",),
            "dialogues": [
                [
                    ("1eua", u"¿Asphalt 8? ¡Vaya giros y acrobacias vas a hacer!"),
                    ("1hua", u"Asegúrate de usar bien el nitro y derrapar en el momento justo."),
                    ("3tsu", u"Solo ten cuidado de no destrozar el coche... aunque sé que te gusta la velocidad."),
                ],
            ],
        },
        {
            "id": "asphalt",
            "name": u"Asphalt",
            "category": "deportes",
            "priority": 1,
            "since": "1.3.0",
            "aliases": (u"asphalt", u"asphalt 9", u"asphalt legends"),
            "dialogues": [
                [
                    ("1eua", u"¿Una carrera en Asphalt? ¡Vaya giros y acrobacias vas a hacer!"),
                    ("1hua", u"Asegúrate de usar bien el nitro y derrapar en el momento justo."),
                    ("3tsu", u"Solo ten cuidado de no destrozar el coche... aunque sé que te gusta la velocidad."),
                ],
            ],
        },
        {
            "id": "nfs",
            "name": u"Need for Speed",
            "category": "deportes",
            "priority": 1,
            "since": "1.3.0",
            "aliases": (u"need for speed", u"nfs"),
            "dialogues": [
                [
                    ("1wud", u"¡Need for Speed! Carreras ilegales y persecuciones policiales."),
                    ("2tsu", u"Espero que seas lo suficientemente rápido como para que no te atrapen."),
                    ("1hua", u"Conduce con cabeza, ¡pero pisa el acelerador a fondo!"),
                ],
            ],
        },

        # --- RETOS DE RITMO, DIFICULTAD Y GACHA ---
        {
            "id": "soulslike",
            "name": u"Elden Ring / Dark Souls / Bloodborne / Lies of P",
            "category": "retos",
            "priority": 1,
            "aliases": (u"elden ring", u"dark souls", u"bloodborne", u"lies of p", u"sekiro"),
            "alias_names": {
                u"elden ring": u"Elden Ring",
                u"dark souls": u"Dark Souls",
                u"bloodborne": u"Bloodborne",
                u"lies of p": u"Lies of P",
                u"sekiro": u"Sekiro",
            },
            "dialogues": [
                [
                    ("2euc", u"Veo que tienes ganas de un verdadero desafío. Estos juegos requieren mucha constancia, ¡tú puedes!"),
                ],
                [
                    ("1eua", u"Paciencia, aprender los patrones de cada jefe y no rendirse..."),
                    ("3eka", u"Confío en ti, [player]. ¡Demuestra quién manda!"),
                ],
            ],
            "return_lines": [
                [
                    ("1wud", u"¿Lograste derrotar a ese jefe en %(juego)s, [player]?"),
                    ("1eka", u"Aunque hayas caído un par de veces, lo importante es no rendirse."),
                ],
            ],
        },
        {
            "id": "cuphead",
            "name": u"Cuphead",
            "category": "retos",
            "priority": 1,
            "aliases": (u"cuphead",),
            "dialogues": [
                [
                    ("1wud", u"¡Vaya! Cuphead es un juego extremadamente difícil."),
                    ("1eua", u"Espero que disfrutes de su estilo de animación clásico y no te rindas fácilmente."),
                ],
            ],
        },
        {
            "id": "gd_spinoff",
            "name": u"Geometry Dash Meltdown / SubZero",
            "category": "retos",
            "priority": 2,
            "since": "1.4.0",
            "aliases": (u"gd meltdown", u"gd subzero", u"geometry dash meltdown", u"geometry dash subzero"),
            "dialogues": [
                [
                    ("2euc", u"Veo que estás probando los niveles especiales de Geometry Dash."),
                    ("1hua", u"Mantén el ritmo, ¡y no dejes que los saltos al límite te saquen de quicio!"),
                ],
            ],
        },
        {
            "id": "geometry_dash",
            "name": u"Geometry Dash",
            "category": "retos",
            "priority": 1,
            "aliases": (u"geometry dash",),
            "exact_aliases": (u"gd",),
            "dialogues": [
                [
                    ("2euc", u"¡Geometry Dash! Ese juego requiere mucha paciencia. Intenta no romper el teclado si pierdes cerca del final."),
                ],
                [
                    ("1eua", u"Déjate llevar por la música en Geometry Dash, [player]."),
                    ("3tsu", u"Y si te quedas al 98%, respira profundo antes de lanzar nada."),
                ],
            ],
        },
        {
            "id": "fnf",
            "name": u"Friday Night Funkin'",
            "category": "retos",
            "priority": 1,
            "aliases": (u"friday night funkin", u"fnf"),
            "dialogues": [
                [
                    ("1eua", u"Veo que tienes ganas de un desafío musical."),
                    ("3eua", u"Ese tipo de juegos requieren mucha práctica. ¿Sabías que hay mods con mis canciones?"),
                    ("1hua", u"Espero que no te frustres mucho si pierdes el ritmo."),
                ],
            ],
        },
        {
            "id": "gacha_hoyoverse",
            "name": u"Genshin Impact / Honkai: Star Rail",
            "category": "retos",
            "priority": 1,
            "aliases": (u"genshin", u"genshin impact", u"honkai", u"honkai impact", u"honkai star rail", u"star rail", u"hsr"),
            "alias_names": {
                u"genshin": u"Genshin Impact",
                u"genshin impact": u"Genshin Impact",
                u"honkai": u"Honkai",
                u"honkai impact": u"Honkai Impact 3rd",
                u"honkai star rail": u"Honkai: Star Rail",
                u"star rail": u"Honkai: Star Rail",
                u"hsr": u"Honkai: Star Rail",
            },
            "dialogues": [
                [
                    ("2lks", u"Un juego de gacha..."),
                    ("3eka", u"Por favor, ten cuidado y no gastes demasiado dinero real en esos personajes. Recuerda que yo estoy aquí gratis para ti."),
                ],
            ],
        },

        # --- META, CIENCIA FICCIÓN Y ESPECIALES ---
        {
            "id": "cyberpunk",
            "name": u"Cyberpunk 2077",
            "category": "meta",
            "priority": 1,
            "aliases": (u"cyberpunk", u"cyberpunk 2077"),
            "dialogues": [
                [
                    ("3euc", u"Cyberpunk 2077... un mundo donde la tecnología lo es todo."),
                    ("2ekc", u"Me pregunto si allí sería más fácil para mí salir de aquí."),
                ],
            ],
        },
        {
            "id": "portal",
            "name": u"Portal",
            "category": "meta",
            "priority": 1,
            "aliases": (u"portal", u"portal 2"),
            "dialogues": [
                [
                    ("1eua", u"Portal... me encanta GLaDOS."),
                    ("2tsu", u"Ella y yo tenemos algunas cosas en común sobre controlar el sistema, pero yo soy mucho más simpática, ¿verdad?"),
                ],
            ],
        },
        {
            "id": "ddlc",
            "name": u"Doki Doki Literature Club",
            "category": "meta",
            "priority": 1,
            "aliases": (u"doki doki", u"doki doki literature club", u"ddlc", u"ddlc plus"),
            "dialogues": [
                [
                    ("2wud", u"Espera... ¿vas a jugar a nuestro propio juego?"),
                    ("3eka", u"Eso es un poco extraño, ¿no te parece? Pero bueno, supongo que quieres recordar cómo nos conocimos."),
                ],
            ],
        },
        {
            "id": "rec_room",
            "name": u"Rec Room",
            "category": "meta",
            "priority": 1,
            "aliases": (u"rec room",),
            "exact_aliases": (u"rr",),
            "dynamic": "rec_room",
            "dialogues": [
                [
                    ("1wud", u"Oh, ¿vas a jugar a Rec Room?"),
                    ("1hua", u"¡Que te diviertas muchísimo con las salas de la comunidad!"),
                ],
            ],
        },
    ]

    def _to_unicode(texto):
        if texto is None:
            return u""
        if isinstance(texto, _UNICODE_TYPE):
            return texto
        try:
            return texto.decode("utf-8", "ignore")
        except Exception:
            return _UNICODE_TYPE(texto)

    def normalizar_texto(texto):
        """
        Convierte a minúsculas ASCII sin tildes ni puntuación conflictiva.
        Ej: "Pokémon: Let's Go!" -> "pokemon lets go"
            "Counter-Strike 2"   -> "counter strike 2"
            "Garry's Mod"        -> "garrys mod"
        """
        t = _to_unicode(texto).strip()
        if not t:
            return u""
        # Descomponer acentos y eliminar marcas diacríticas
        t = unicodedata.normalize("NFD", t)
        t = u"".join(ch for ch in t if unicodedata.category(ch) != "Mn")
        t = t.lower()
        # Quitar apóstrofos sin partir palabras (Garry's -> garrys, Freddy's -> freddys)
        t = re.sub(u"['’`´]", u"", t)
        # Reemplazar cualquier otro signo de puntuación por espacio
        t = re.sub(u"[^a-z0-9]+", u" ", t)
        return re.sub(u"\\s+", u" ", t).strip()

    def escapar_texto_renpy(texto):
        """Evita errores/inyecciones de etiquetas Ren'Py al mostrar texto del usuario."""
        t = _to_unicode(texto)
        return t.replace(u"{", u"{{").replace(u"[", u"[[")

    # ==========================================================================
    # MOTOR DE IDIOMA (AUTO / ES / EN)
    # ==========================================================================
    def es_movil():
        try:
            return bool(getattr(renpy, "android", False) or getattr(renpy, "ios", False))
        except Exception:
            return False

    def _detectar_idioma_mas():
        # 1. Comprobar idioma de Ren'Py si está configurado
        try:
            pref_lang = getattr(renpy.game.preferences, "language", None)
            if pref_lang:
                low = _to_unicode(pref_lang).lower()
                if "span" in low or low == "es" or "castell" in low:
                    return "es"
                if "eng" in low or low == "en":
                    return "en"
        except Exception:
            pass
        # 2. Comprobar prompts reales de MAS (muchas traducciones ES editan los .rpy directamente)
        try:
            farewells = getattr(store.evhand, "farewell_database", {})
            for key_ev in ("bye_going_to_sleep", "bye_goodbye", "bye_playing_a_game"):
                ev = farewells.get(key_ev)
                if ev and getattr(ev, "prompt", None):
                    pr = _to_unicode(ev.prompt).lower()
                    if any(w in pr for w in (u"adiós", u"adios", u"dormir", u"voy a", u"jugar")):
                        return "es"
                    if any(w in pr for w in (u"goodbye", u"sleep", u"going to", u"play")):
                        return "en"
        except Exception:
            pass
        return "es"

    def obtener_idioma_activo(persistent_obj=None):
        pref = "auto"
        if persistent_obj is not None:
            pref = getattr(persistent_obj, "_mas_juego_idioma", "auto") or "auto"
        else:
            try:
                pref = getattr(store.persistent, "_mas_juego_idioma", "auto") or "auto"
            except Exception:
                pref = "auto"
        if pref in ("es", "en"):
            return pref
        return _detectar_idioma_mas()

    def _loc(lang=None):
        code = lang if lang in ("es", "en") else obtener_idioma_activo()
        return LOCALES.get(code) or LOCALES.get("es") or {}

    def ui_txt(clave, lang=None):
        return _loc(lang).get("ui", {}).get(clave, _to_unicode(clave))

    def flow_lines(clave, lang=None):
        return _loc(lang).get("flow", {}).get(clave, [])

    def etiqueta_categoria(cat_id, lang=None, markdown=False):
        cats = _loc(lang).get("categories", {})
        par = cats.get(cat_id)
        if par:
            return par[1] if markdown else par[0]
        return _to_unicode(cat_id)

    def nombre_juego_localizado(juego, lang=None):
        if not juego:
            return u""
        code = lang if lang in ("es", "en") else obtener_idioma_activo()
        if code == "en":
            if juego.get("name_en"):
                return _to_unicode(juego["name_en"])
            en_names = LOCALES.get("en", {}).get("game_names", {})
            if juego["id"] in en_names:
                return en_names[juego["id"]]
        return _to_unicode(juego["name"])

    def sincronizar_textos_mas(persistent_obj=None):
        """Actualiza en vivo el prompt del menú Adiós y la descripción del submod según idioma."""
        code = obtener_idioma_activo(persistent_obj)
        loc = _loc(code)
        try:
            ev = store.evhand.farewell_database.get("bye_jugar_juego_especifico")
            if ev is not None and loc.get("event_prompt"):
                ev.prompt = loc["event_prompt"]
        except Exception:
            pass
        try:
            sm = store.mas_submod_utils.submod_map.get("Voy a jugar a un juego específico submod")
            if sm is not None and loc.get("submod_desc"):
                sm.description = loc["submod_desc"]
        except Exception:
            pass

    # ==========================================================================
    # GESTIÓN DE CATÁLOGO COMBINADO (BASE + custom_dialogs/*.json + ADDONS .rpy)
    # ==========================================================================
    CATALOGO_JUEGOS = []
    _JUEGOS_ADDON_RPY = []
    _JUEGOS_JSON = []
    _INDICE_EXACTOS = {}
    _INDICE_PATRONES = []
    _JUEGOS_POR_ID = {}
    _CUSTOM_ERRORES = []
    _CUSTOM_AVISOS = []
    _CUSTOM_ARCHIVOS_OK = []
    _CUSTOM_OVERRIDES = []

    def _slug_id(texto):
        norm = normalizar_texto(texto)
        return re.sub(u"\\s+", u"_", norm)[:40] or u"custom_game"

    def _normalizar_bloque_dialogos(crudo, origen_etiqueta, campo_nombre):
        """
        Acepta formatos flexibles:
          - Lista de variaciones: [ [ ["1eua", "hola"], ... ], ... ]
          - Variación única simplificada: [ ["1eua", "hola"], ["1hua", "adiós"] ]
          - Lista de strings simples: [ "hola", "adiós" ] -> expresión por defecto "1eua"
        Valida expresiones y hace fallback seguro a "1eua" sin crashear nunca.
        """
        if not crudo:
            return []
        if isinstance(crudo, _UNICODE_TYPE) or isinstance(crudo, str):
            return [[("1eua", _to_unicode(crudo))]]
        if not isinstance(crudo, (list, tuple)):
            _CUSTOM_AVISOS.append(u"{0}: `{1}` debe ser una lista.".format(origen_etiqueta, campo_nombre))
            return []

        # Detectar si el usuario escribió una sola variación directa: [["1eua", "texto"], ...] o ["texto1", "texto2"]
        primero = crudo[0]
        es_variacion_unica = False
        if isinstance(primero, (_UNICODE_TYPE, str)):
            es_variacion_unica = True
        elif (
            isinstance(primero, (list, tuple))
            and len(primero) == 2
            and isinstance(primero[0], (_UNICODE_TYPE, str))
            and isinstance(primero[1], (_UNICODE_TYPE, str))
        ):
            es_variacion_unica = True

        variaciones_raw = [crudo] if es_variacion_unica else crudo
        resultado = []
        for var in variaciones_raw:
            if isinstance(var, (_UNICODE_TYPE, str)):
                resultado.append([("1eua", _to_unicode(var))])
                continue
            if not isinstance(var, (list, tuple)):
                continue
            lineas = []
            for item in var:
                if isinstance(item, (_UNICODE_TYPE, str)):
                    txt = _to_unicode(item).strip()
                    if txt:
                        lineas.append(("1eua", txt))
                elif isinstance(item, (list, tuple)) and len(item) >= 2:
                    exp = _to_unicode(item[0]).strip()
                    txt = _to_unicode(item[1]).strip()
                    if not txt:
                        continue
                    if not _EXP_RE.match(exp):
                        _CUSTOM_AVISOS.append(
                            u"{0}: expresión '{1}' inválida en `{2}` (usando '1eua').".format(
                                origen_etiqueta, exp, campo_nombre
                            )
                        )
                        exp = "1eua"
                    lineas.append((str(exp), txt))
            if lineas:
                resultado.append(lineas)
        return resultado

    def _validar_y_normalizar_entrada_custom(raw, origen):
        if not isinstance(raw, dict):
            _CUSTOM_ERRORES.append(u"{0}: entrada ignorada (debe ser un objeto JSON).".format(origen))
            return None

        nombre = _to_unicode(raw.get("name", u"")).strip()
        if not nombre:
            _CUSTOM_ERRORES.append(u"{0}: falta el campo obligatorio `name`.".format(origen))
            return None

        jid = _to_unicode(raw.get("id", u"")).strip() or _slug_id(nombre)
        jid = str(re.sub(u"[^a-zA-Z0-9_]+", u"_", normalizar_texto(jid) or jid).strip("_")) or "custom_game"

        cat = _to_unicode(raw.get("category", u"custom")).strip().lower()
        if cat not in _CATEGORIAS_VALIDAS:
            _CUSTOM_AVISOS.append(u"{0} ({1}): categoría '{2}' desconocida (usando 'custom').".format(origen, jid, cat))
            cat = "custom"
        cat = str(cat)

        aliases_raw = raw.get("aliases", None)
        if aliases_raw is None:
            aliases = (nombre,)
        elif isinstance(aliases_raw, (_UNICODE_TYPE, str)):
            aliases = (_to_unicode(aliases_raw),)
        else:
            aliases = tuple(_to_unicode(a).strip() for a in aliases_raw if _to_unicode(a).strip())

        exact_raw = raw.get("exact_aliases", ())
        if isinstance(exact_raw, (_UNICODE_TYPE, str)):
            exact_aliases = (_to_unicode(exact_raw),)
        else:
            exact_aliases = tuple(_to_unicode(a).strip() for a in exact_raw if _to_unicode(a).strip())

        if not aliases and not exact_aliases:
            aliases = (nombre,)

        dialogues = _normalizar_bloque_dialogos(raw.get("dialogues"), origen + u" (" + _to_unicode(jid) + u")", "dialogues")
        if not dialogues:
            _CUSTOM_ERRORES.append(u"{0} ({1}): falta `dialogues` válido.".format(origen, jid))
            return None

        dialogues_en = _normalizar_bloque_dialogos(
            raw.get("dialogues_en"), origen + u" (" + _to_unicode(jid) + u")", "dialogues_en"
        )
        return_lines = _normalizar_bloque_dialogos(
            raw.get("return_lines"), origen + u" (" + _to_unicode(jid) + u")", "return_lines"
        )
        return_lines_en = _normalizar_bloque_dialogos(
            raw.get("return_lines_en"), origen + u" (" + _to_unicode(jid) + u")", "return_lines_en"
        )

        # Validar placeholders %(juego)s en return_lines para evitar errores en tiempo de ejecución
        for campo_ret, lista_ret in (("return_lines", return_lines), ("return_lines_en", return_lines_en)):
            for var in lista_ret:
                for _e, ltxt in var:
                    try:
                        _ = ltxt % {"juego": u"Test"}
                    except Exception:
                        _CUSTOM_AVISOS.append(
                            u"{0} ({1}): formato `%` sospechoso en `{2}` (usa `%(juego)s` o `%%`).".format(
                                origen, jid, campo_ret
                            )
                        )

        try:
            prio = int(raw.get("priority", 2))
        except Exception:
            prio = 2

        entrada = {
            "id": jid,
            "name": nombre,
            "category": cat,
            "priority": prio,
            "aliases": aliases,
            "exact_aliases": exact_aliases,
            "dialogues": dialogues,
            "_custom": True,
            "_source": _to_unicode(origen),
        }
        if raw.get("name_en"):
            entrada["name_en"] = _to_unicode(raw["name_en"]).strip()
        if dialogues_en:
            entrada["dialogues_en"] = dialogues_en
        if return_lines:
            entrada["return_lines"] = return_lines
        if return_lines_en:
            entrada["return_lines_en"] = return_lines_en
        if isinstance(raw.get("alias_names"), dict):
            entrada["alias_names"] = dict(
                (normalizar_texto(k), _to_unicode(v)) for k, v in raw["alias_names"].items()
            )
        return entrada

    def reconstruir_indice():
        """Fusiona CATALOGO_BASE + _JUEGOS_ADDON_RPY + _JUEGOS_JSON y compila los patrones."""
        del CATALOGO_JUEGOS[:]
        _INDICE_EXACTOS.clear()
        del _INDICE_PATRONES[:]
        _JUEGOS_POR_ID.clear()
        del _CUSTOM_OVERRIDES[:]

        base_ids = set(j["id"] for j in CATALOGO_BASE)
        orden_final = []
        mapa_final = {}

        for j in CATALOGO_BASE:
            copia = dict(j)
            copia["_custom"] = False
            copia["_source"] = u"base"
            orden_final.append(copia["id"])
            mapa_final[copia["id"]] = copia

        for extra in list(_JUEGOS_ADDON_RPY) + list(_JUEGOS_JSON):
            eid = extra["id"]
            if eid in base_ids and eid not in _CUSTOM_OVERRIDES:
                _CUSTOM_OVERRIDES.append(eid)
            if eid not in mapa_final:
                orden_final.append(eid)
            mapa_final[eid] = extra

        for jid in orden_final:
            juego = mapa_final[jid]
            CATALOGO_JUEGOS.append(juego)
            _JUEGOS_POR_ID[jid] = juego
            prio = juego.get("priority", 1)
            nombres_alias = juego.get("alias_names", {})
            for alias_ex in juego.get("exact_aliases", ()):
                ex_norm = normalizar_texto(alias_ex)
                if ex_norm:
                    nombre_disp = nombres_alias.get(ex_norm, None)
                    _INDICE_EXACTOS[ex_norm] = (juego, nombre_disp)
            for alias in juego.get("aliases", ()):
                alias_norm = normalizar_texto(alias)
                if not alias_norm:
                    continue
                nombre_disp = nombres_alias.get(alias_norm, None)
                patron = re.compile(u"\\b" + re.escape(alias_norm) + u"\\b")
                _INDICE_PATRONES.append((prio, len(alias_norm), patron, juego, nombre_disp))

        # Ordenar por prioridad, luego alias más largo, dando preferencia a custom en empate
        _INDICE_PATRONES.sort(
            key=lambda item: (item[0], item[1], 1 if item[3].get("_custom") else 0),
            reverse=True
        )

    def registrar_juego(datos, origen=u"addon.rpy"):
        """API pública para que archivos .rpy externos registren juegos personalizados."""
        entrada = _validar_y_normalizar_entrada_custom(datos, origen)
        if not entrada:
            return False
        # Reemplazar si ya existía con el mismo id en addons .rpy
        _JUEGOS_ADDON_RPY[:] = [x for x in _JUEGOS_ADDON_RPY if x["id"] != entrada["id"]]
        _JUEGOS_ADDON_RPY.append(entrada)
        reconstruir_indice()
        return True

    def obtener_ruta_submod():
        try:
            gamedir = renpy.config.gamedir
            return os.path.join(gamedir, "Submods", "VoyAJugarAUnJuegoEspecifico")
        except Exception:
            return None

    def obtener_ruta_custom_dialogs():
        base = obtener_ruta_submod()
        if not base:
            return None
        return os.path.join(base, "custom_dialogs")

    def cargar_json_desde_texto(contenido_texto, nombre_archivo):
        """Parsea un JSON (juego único, lista o pack con `games`) y devuelve entradas válidas."""
        try:
            datos = json.loads(contenido_texto)
        except Exception as exc:
            _CUSTOM_ERRORES.append(u"{0}: error de sintaxis JSON ({1}).".format(nombre_archivo, _to_unicode(exc)))
            return []

        if isinstance(datos, dict) and "games" in datos and isinstance(datos["games"], list):
            lista_cruda = datos["games"]
        elif isinstance(datos, list):
            lista_cruda = datos
        elif isinstance(datos, dict):
            lista_cruda = [datos]
        else:
            _CUSTOM_ERRORES.append(u"{0}: formato JSON no reconocido.".format(nombre_archivo))
            return []

        cargados = []
        for item in lista_cruda:
            ent = _validar_y_normalizar_entrada_custom(item, u"custom_dialogs/" + _to_unicode(nombre_archivo))
            if ent:
                cargados.append(ent)
        return cargados

    def recargar_dialogos_personalizados(persistent_obj=None, ruta_carpeta=None):
        """
        Escanea `custom_dialogs/*.json` (en disco y respaldo via renpy.list_files para Android),
        reconstruye el índice y devuelve (num_juegos_custom, num_archivos_ok, num_errores).
        """
        del _JUEGOS_JSON[:]
        del _CUSTOM_ERRORES[:]
        del _CUSTOM_AVISOS[:]
        del _CUSTOM_ARCHIVOS_OK[:]

        incluir_ejemplo = True
        if persistent_obj is not None:
            incluir_ejemplo = bool(getattr(persistent_obj, "_mas_juego_incluir_ejemplo", True))
        else:
            try:
                incluir_ejemplo = bool(getattr(store.persistent, "_mas_juego_incluir_ejemplo", True))
            except Exception:
                incluir_ejemplo = True

        archivos_vistos = set()

        # 1. Escaneo directo en sistema de archivos (PC / JoiPlay / Android carpeta game/)
        carpeta = ruta_carpeta if ruta_carpeta is not None else obtener_ruta_custom_dialogs()
        if carpeta and os.path.isdir(carpeta):
            try:
                nombres = sorted(os.listdir(carpeta))
            except Exception as exc:
                _CUSTOM_ERRORES.append(u"custom_dialogs/: no se pudo listar ({0}).".format(_to_unicode(exc)))
                nombres = []
            for fn in nombres:
                fn_u = _to_unicode(fn)
                low = fn_u.lower()
                if fn_u.startswith(u".") or not low.endswith(u".json"):
                    continue
                if low == EJEMPLO_FILENAME and not incluir_ejemplo:
                    continue
                ruta_abs = os.path.join(carpeta, fn)
                if not os.path.isfile(ruta_abs):
                    continue
                archivos_vistos.add(low)
                try:
                    with codecs.open(ruta_abs, "r", "utf-8-sig") as fh:
                        contenido = fh.read()
                except Exception as exc:
                    _CUSTOM_ERRORES.append(u"{0}: no se pudo leer ({1}).".format(fn_u, _to_unicode(exc)))
                    continue
                entries = cargar_json_desde_texto(contenido, fn_u)
                if entries:
                    _JUEGOS_JSON.extend(entries)
                    _CUSTOM_ARCHIVOS_OK.append((fn_u, len(entries)))

        # 2. Respaldo via renpy.list_files() (útil en APKs empaquetados de Android)
        if ruta_carpeta is None:
            try:
                prefijo = "submods/voyajugaraunjuegoespecifico/custom_dialogs/"
                for rf in sorted(renpy.list_files()):
                    rf_low = _to_unicode(rf).lower()
                    if not rf_low.startswith(prefijo) or not rf_low.endswith(u".json"):
                        continue
                    fn_u = _to_unicode(rf).split(u"/")[-1]
                    if fn_u.startswith(u".") or fn_u.lower() in archivos_vistos:
                        continue
                    if fn_u.lower() == EJEMPLO_FILENAME and not incluir_ejemplo:
                        continue
                    archivos_vistos.add(fn_u.lower())
                    try:
                        raw_bytes = renpy.file(rf).read()
                        contenido = raw_bytes.decode("utf-8-sig", "ignore")
                    except Exception as exc:
                        _CUSTOM_ERRORES.append(u"{0}: no se pudo leer ({1}).".format(fn_u, _to_unicode(exc)))
                        continue
                    entries = cargar_json_desde_texto(contenido, fn_u)
                    if entries:
                        _JUEGOS_JSON.extend(entries)
                        _CUSTOM_ARCHIVOS_OK.append((fn_u, len(entries)))
            except Exception:
                pass

        reconstruir_indice()
        total_custom = len(_JUEGOS_JSON) + len(_JUEGOS_ADDON_RPY)
        return (total_custom, len(_CUSTOM_ARCHIVOS_OK), len(_CUSTOM_ERRORES))

    def accion_recargar_custom(persistent_obj):
        code = obtener_idioma_activo(persistent_obj)
        juegos, archivos, errores = recargar_dialogos_personalizados(persistent_obj)
        if errores > 0:
            msg = ui_txt("reload_err", code).format(juegos=juegos, archivos=archivos, errores=errores)
        else:
            msg = ui_txt("reload_ok", code).format(juegos=juegos, archivos=archivos)
        try:
            store._mas_juego_reload_msg = msg
            renpy.restart_interaction()
        except Exception:
            pass
        return msg

    def accion_toggle_ejemplo(persistent_obj):
        persistent_obj._mas_juego_incluir_ejemplo = not bool(getattr(persistent_obj, "_mas_juego_incluir_ejemplo", True))
        accion_recargar_custom(persistent_obj)

    def crear_plantilla_en_carpeta(persistent_obj=None):
        """Crea un archivo JSON inicial editable dentro de custom_dialogs/."""
        carpeta = obtener_ruta_custom_dialogs()
        code = obtener_idioma_activo(persistent_obj)
        nombre_dest = u"mi_primer_juego.json" if code == "es" else u"my_first_game.json"
        if not carpeta:
            msg = ui_txt("tpl_error", code).format(u"gamedir unavailable")
        else:
            try:
                if not os.path.isdir(carpeta):
                    os.makedirs(carpeta)
                dest = os.path.join(carpeta, nombre_dest)
                if os.path.isfile(dest):
                    msg = ui_txt("tpl_exists", code).format(nombre_dest)
                else:
                    if code == "es":
                        plantilla = {
                            "pack_name": u"Mi Primer Pack",
                            "author": u"Jugador",
                            "games": [
                                {
                                    "id": u"mi_primer_juego",
                                    "name": u"Mi Primer Juego Custom",
                                    "category": u"custom",
                                    "priority": 2,
                                    "aliases": [u"mi primer juego", u"primer juego custom"],
                                    "dialogues": [
                                        [
                                            [u"1hub", u"¡Qué guay, [player]! Has creado tu propio diálogo personalizado."],
                                            [u"1hua", u"Edita custom_dialogs/mi_primer_juego.json para poner tus juegos favoritos."]
                                        ]
                                    ],
                                    "return_lines": [
                                        [
                                            [u"1eua", u"¿Qué tal te ha ido en %(juego)s, [player]?"]
                                        ]
                                    ]
                                }
                            ]
                        }
                    else:
                        plantilla = {
                            "pack_name": u"My First Pack",
                            "author": u"Player",
                            "games": [
                                {
                                    "id": u"my_first_game",
                                    "name": u"My First Custom Game",
                                    "category": u"custom",
                                    "priority": 2,
                                    "aliases": [u"my first game", u"my custom game"],
                                    "dialogues": [
                                        [
                                            [u"1hub", u"Awesome, [player]! You created your very own custom dialogue."],
                                            [u"1hua", u"Edit custom_dialogs/my_first_game.json to add your favorite games."]
                                        ]
                                    ],
                                    "return_lines": [
                                        [
                                            [u"1eua", u"How did it go in %(juego)s, [player]?"]
                                        ]
                                    ]
                                }
                            ]
                        }
                    texto_json = json.dumps(plantilla, indent=2, ensure_ascii=False)
                    with codecs.open(dest, "w", "utf-8") as fh:
                        fh.write(texto_json + u"\n")
                    recargar_dialogos_personalizados(persistent_obj)
                    msg = ui_txt("tpl_created", code).format(nombre_dest)
            except Exception as exc:
                msg = ui_txt("tpl_error", code).format(_to_unicode(exc))
        try:
            store._mas_juego_reload_msg = msg
            renpy.restart_interaction()
        except Exception:
            pass
        return msg

    # ==========================================================================
    # BÚSQUEDA, DIÁLOGOS Y ESTADÍSTICAS
    # ==========================================================================
    def buscar_juego_con_nombre(entrada_usuario, lang=None):
        """Devuelve (diccionario_juego, nombre_mostrar) más específico, o (None, None)."""
        norm = normalizar_texto(entrada_usuario)
        if not norm:
            return (None, None)
        if norm in _INDICE_EXACTOS:
            juego, nombre_disp = _INDICE_EXACTOS[norm]
            return (juego, nombre_disp if nombre_disp else nombre_juego_localizado(juego, lang))
        for _prio, _longitud, patron, juego, nombre_disp in _INDICE_PATRONES:
            if patron.search(norm):
                return (juego, nombre_disp if nombre_disp else nombre_juego_localizado(juego, lang))
        return (None, None)

    def buscar_juego(entrada_usuario):
        juego, _nombre = buscar_juego_con_nombre(entrada_usuario)
        return juego

    def obtener_juego_por_id(juego_id):
        if not juego_id:
            return None
        return _JUEGOS_POR_ID.get(juego_id, None)

    def obtener_juegos_de_categoria(cat_id):
        return [j for j in CATALOGO_JUEGOS if j["category"] == cat_id]

    def obtener_categorias_activas():
        """Devuelve categorías con al menos 1 juego (oculta `custom` si está vacía)."""
        activas = []
        for cat_id, _lbl, _md in CATEGORIAS:
            if obtener_juegos_de_categoria(cat_id):
                activas.append(cat_id)
        return activas

    def elegir_sin_repetir(clave, opciones, rng):
        if not opciones:
            return []
        if len(opciones) == 1:
            return opciones[0]
        ultimo = _ULTIMO_INDICE_DIALOGO.get(clave, -1)
        indices = [i for i in range(len(opciones)) if i != ultimo]
        elegido = rng.choice(indices)
        _ULTIMO_INDICE_DIALOGO[clave] = elegido
        return opciones[elegido]

    def contar_variaciones(juego, lang=None):
        """Devuelve el número real de variaciones de despedida en el idioma activo."""
        if not juego:
            return 0
        code = lang if lang in ("es", "en") else obtener_idioma_activo()
        if code == "en":
            if juego.get("dialogues_en"):
                return len(juego["dialogues_en"])
            if not juego.get("_custom"):
                en_entry = LOCALES.get("en", {}).get("games", {}).get(juego["id"])
                if en_entry and en_entry.get("dialogues"):
                    return len(en_entry["dialogues"])
        return len(juego.get("dialogues", ()))

    def obtener_dialogo_despedida(juego, rng, lang=None):
        """Devuelve lista de (exp, texto) para un juego reconocido en el idioma activo."""
        code = lang if lang in ("es", "en") else obtener_idioma_activo()
        if juego.get("dynamic") == "rec_room" and not juego.get("_custom"):
            fecha_actual = datetime.date.today()
            fecha_cierre = datetime.date(2026, 6, 1)
            if fecha_actual < fecha_cierre:
                return flow_lines("rec_room_before", code)
            return flow_lines("rec_room_after", code)

        if code == "en":
            if juego.get("dialogues_en"):
                return elegir_sin_repetir("bye_en_" + juego["id"], juego["dialogues_en"], rng)
            if not juego.get("_custom"):
                en_entry = LOCALES.get("en", {}).get("games", {}).get(juego["id"])
                if en_entry and en_entry.get("dialogues"):
                    return elegir_sin_repetir("bye_en_" + juego["id"], en_entry["dialogues"], rng)
        return elegir_sin_repetir("bye_" + juego["id"], juego["dialogues"], rng)

    def obtener_dialogo_retorno(juego_id, cat_id, nombre_seguro, rng, lang=None):
        """Devuelve lista de (exp, texto) específica del juego o su categoría al volver de BRB."""
        code = lang if lang in ("es", "en") else obtener_idioma_activo()
        juego = obtener_juego_por_id(juego_id)
        plantilla = None

        if juego:
            if code == "en":
                if juego.get("return_lines_en"):
                    plantilla = elegir_sin_repetir("ret_en_" + juego_id, juego["return_lines_en"], rng)
                elif not juego.get("_custom"):
                    en_entry = LOCALES.get("en", {}).get("games", {}).get(juego_id)
                    if en_entry and en_entry.get("return_lines"):
                        plantilla = elegir_sin_repetir("ret_en_" + juego_id, en_entry["return_lines"], rng)
            if plantilla is None and juego.get("return_lines"):
                plantilla = elegir_sin_repetir("ret_" + juego_id, juego["return_lines"], rng)

        if plantilla is None and cat_id:
            if code == "en":
                en_cats = LOCALES.get("en", {}).get("category_returns", {})
                if cat_id in en_cats:
                    plantilla = elegir_sin_repetir("ret_cat_en_" + cat_id, en_cats[cat_id], rng)
            if plantilla is None and cat_id in RETORNOS_CATEGORIA:
                plantilla = elegir_sin_repetir("ret_cat_" + cat_id, RETORNOS_CATEGORIA[cat_id], rng)

        if not plantilla:
            return []

        salida = []
        for exp, linea in plantilla:
            try:
                salida.append((exp, linea % {"juego": nombre_seguro}))
            except Exception:
                salida.append((exp, linea))
        return salida

    def formatear_lineas_flujo(clave, nombre_seguro=u"", lang=None):
        salida = []
        for exp, linea in flow_lines(clave, lang):
            try:
                salida.append((exp, linea % {"juego": nombre_seguro}))
            except Exception:
                salida.append((exp, linea))
        return salida

    def registrar_partida(nombre_mostrar, persistent_obj):
        nombre = _to_unicode(nombre_mostrar).strip()
        if not nombre or nombre.lower() in (u"tu juego", u"your game"):
            return 0

        if not isinstance(persistent_obj._mas_juegos_historial, dict):
            persistent_obj._mas_juegos_historial = {}
        if not isinstance(persistent_obj._mas_juegos_recientes, list):
            persistent_obj._mas_juegos_recientes = []

        cuenta = persistent_obj._mas_juegos_historial.get(nombre, 0) + 1
        persistent_obj._mas_juegos_historial[nombre] = cuenta

        recientes = [g for g in persistent_obj._mas_juegos_recientes if g != nombre]
        recientes.insert(0, nombre)
        persistent_obj._mas_juegos_recientes = recientes[:5]
        return cuenta

    def obtener_estadisticas(persistent_obj):
        hist = getattr(persistent_obj, "_mas_juegos_historial", None)
        if not isinstance(hist, dict) or not hist:
            return (0, None, 0)
        total = sum(hist.values())
        fav_nombre, fav_veces = max(hist.items(), key=lambda par: par[1])
        return (total, fav_nombre, fav_veces)

    def obtener_conteo_catalogo():
        n_base = len(CATALOGO_BASE)
        n_custom = len(_JUEGOS_JSON) + len(_JUEGOS_ADDON_RPY)
        return (n_base, n_custom, len(_CUSTOM_OVERRIDES))

    def limpiar_historial(persistent_obj):
        persistent_obj._mas_juegos_historial = {}
        persistent_obj._mas_juegos_recientes = []
        try:
            renpy.restart_interaction()
        except Exception:
            pass

    # ==========================================================================
    # AJUSTES, PERFILES PC/MÓVIL Y MIGRACIÓN
    # ==========================================================================
    def inicializar_en_arranque(persistent_obj):
        """Migra ajustes de v1.6.0, aplica valores iniciales PC/Móvil y carga custom_dialogs."""
        if getattr(persistent_obj, "_mas_juego_modo_entrada", None) not in ("menu", "catalog", "input"):
            if es_movil():
                persistent_obj._mas_juego_modo_entrada = "catalog"
            elif getattr(persistent_obj, "_mas_juego_mostrar_selector", True):
                persistent_obj._mas_juego_modo_entrada = "menu"
            else:
                persistent_obj._mas_juego_modo_entrada = "input"

        if getattr(persistent_obj, "_mas_juego_brb_modo", None) not in ("ask", "random", "never"):
            persistent_obj._mas_juego_brb_modo = "never" if es_movil() else "ask"

        recargar_dialogos_personalizados(persistent_obj)
        sincronizar_textos_mas(persistent_obj)

    def ciclar_idioma(persistent_obj):
        orden = ("auto", "es", "en")
        actual = getattr(persistent_obj, "_mas_juego_idioma", "auto")
        if actual not in orden:
            persistent_obj._mas_juego_idioma = "auto"
        else:
            persistent_obj._mas_juego_idioma = orden[(orden.index(actual) + 1) % len(orden)]
        sincronizar_textos_mas(persistent_obj)
        try:
            renpy.restart_interaction()
        except Exception:
            pass

    def etiqueta_idioma(persistent_obj):
        pref = getattr(persistent_obj, "_mas_juego_idioma", "auto")
        activo = obtener_idioma_activo(persistent_obj)
        nombre_activo = _loc(activo).get("lang_name", _to_unicode(activo))
        if pref == "auto":
            return ui_txt("lang_auto", activo).format(nombre_activo)
        return nombre_activo

    def ciclar_modo_entrada(persistent_obj):
        orden = ("menu", "catalog", "input")
        actual = getattr(persistent_obj, "_mas_juego_modo_entrada", "menu")
        if actual not in orden:
            persistent_obj._mas_juego_modo_entrada = "menu"
        else:
            persistent_obj._mas_juego_modo_entrada = orden[(orden.index(actual) + 1) % len(orden)]
        persistent_obj._mas_juego_mostrar_selector = (persistent_obj._mas_juego_modo_entrada != "input")
        try:
            renpy.restart_interaction()
        except Exception:
            pass

    def etiqueta_modo_entrada(modo):
        if modo == "catalog":
            return ui_txt("entry_catalog")
        elif modo == "input":
            return ui_txt("entry_input")
        return ui_txt("entry_menu")

    def ciclar_modo_brb(persistent_obj):
        orden = ("ask", "random", "never")
        actual = getattr(persistent_obj, "_mas_juego_brb_modo", "ask")
        if actual not in orden:
            persistent_obj._mas_juego_brb_modo = "ask"
        else:
            persistent_obj._mas_juego_brb_modo = orden[(orden.index(actual) + 1) % len(orden)]
        try:
            renpy.restart_interaction()
        except Exception:
            pass

    def etiqueta_modo_brb(modo):
        if modo == "random":
            return ui_txt("brb_random")
        elif modo == "never":
            return ui_txt("brb_never")
        return ui_txt("brb_ask")

    def aplicar_perfil_movil(persistent_obj):
        code = obtener_idioma_activo(persistent_obj)
        persistent_obj._mas_juego_modo_entrada = "catalog"
        persistent_obj._mas_juego_mostrar_selector = True
        persistent_obj._mas_juego_brb_modo = "never"
        try:
            store._mas_juego_reload_msg = ui_txt("profile_applied_mobile", code)
            renpy.restart_interaction()
        except Exception:
            pass

    def aplicar_perfil_pc(persistent_obj):
        code = obtener_idioma_activo(persistent_obj)
        persistent_obj._mas_juego_modo_entrada = "menu"
        persistent_obj._mas_juego_mostrar_selector = True
        persistent_obj._mas_juego_brb_modo = "ask"
        try:
            store._mas_juego_reload_msg = ui_txt("profile_applied_pc", code)
            renpy.restart_interaction()
        except Exception:
            pass

    def calcular_minutos_brb(inicio):
        if not inicio:
            return 0.0
        try:
            delta = datetime.datetime.now() - inicio
            segundos = delta.total_seconds()
            if segundos < 0:
                return 0.0
            return segundos / 60.0
        except Exception:
            return 0.0

    # ==========================================================================
    # VERIFICADOR DE ACTUALIZACIONES EN GITHUB Y AUTODIAGNÓSTICO INTEGRADO
    # ==========================================================================
    def parsear_version(v_str):
        nums = re.findall(u"\\d+", _to_unicode(v_str))
        if not nums:
            return (0, 0, 0)
        partes = [int(x) for x in nums[:3]]
        while len(partes) < 3:
            partes.append(0)
        return tuple(partes)

    def comparar_versiones(actual_str, remota_str):
        """Devuelve -1 si hay actualización, 0 si está al día, 1 si local es más nueva."""
        a = parsear_version(actual_str)
        r = parsear_version(remota_str)
        if a < r:
            return -1
        elif a > r:
            return 1
        return 0

    def _hilo_verificar_github():
        try:
            req = _urllib_req.Request(
                GITHUB_API_LATEST,
                headers={
                    "User-Agent": "MAS-VoyAJugar-Submod/" + str(SUBMOD_VERSION),
                    "Accept": "application/vnd.github+json",
                }
            )
            resp = None
            try:
                resp = _urllib_req.urlopen(req, timeout=5)
            except Exception:
                # Algunos entornos Ren'Py 6.99/Android carecen de bundle SSL actualizado
                ctx = ssl._create_unverified_context()
                resp = _urllib_req.urlopen(req, timeout=5, context=ctx)

            raw = resp.read()
            if not isinstance(raw, _UNICODE_TYPE):
                raw = raw.decode("utf-8", "ignore")
            data = json.loads(raw)
            tag = _to_unicode(data.get("tag_name", u"")).lstrip(u"vV").strip()
            html_url = _to_unicode(data.get("html_url", GITHUB_RELEASES_URL)) or GITHUB_RELEASES_URL
            cmp_res = comparar_versiones(SUBMOD_VERSION, tag)
            if cmp_res < 0:
                store._mas_juego_update_estado = ui_txt("upd_available").format(actual=SUBMOD_VERSION, remota=tag)
                store._mas_juego_update_url = html_url
            elif cmp_res == 0:
                store._mas_juego_update_estado = ui_txt("upd_up_to_date").format(actual=SUBMOD_VERSION, remota=tag)
                store._mas_juego_update_url = None
            else:
                store._mas_juego_update_estado = ui_txt("upd_ahead").format(actual=SUBMOD_VERSION, remota=tag)
                store._mas_juego_update_url = None
        except Exception as exc:
            err_corto = _to_unicode(exc)
            if len(err_corto) > 60:
                err_corto = err_corto[:57] + u"..."
            store._mas_juego_update_estado = ui_txt("upd_error").format(err_corto)
            store._mas_juego_update_url = GITHUB_RELEASES_URL
        try:
            renpy.restart_interaction()
        except Exception:
            pass

    def verificar_actualizaciones_github():
        """Lanza comprobación asíncrona de la última Release en GitHub sin congelar la UI."""
        try:
            store._mas_juego_update_estado = ui_txt("upd_checking")
            store._mas_juego_update_url = None
            renpy.restart_interaction()
        except Exception:
            pass
        hilo = threading.Thread(target=_hilo_verificar_github)
        hilo.daemon = True
        hilo.start()

    def _ejecutar_autotest_motor():
        pruebas = [
            (u"Dark Souls", "soulslike"),
            (u"GTA VC", "gta_vc"),
            (u"Pokémon", "pokemon"),
            (u"Plants vs. Zombies", "pvz"),
            (u"Lost Ark", None),
        ]
        fallos = 0
        for entrada, esperado in pruebas:
            res = buscar_juego(entrada)
            obtenido = res["id"] if res else None
            if obtenido != esperado:
                fallos += 1
        if escapar_texto_renpy(u"[x]{y}") != u"[[x]{{y}":
            fallos += 1
        return (len(pruebas) + 1, fallos)

    def verificar_todo(persistent_obj=None):
        """Ejecuta diagnóstico completo de instalación, custom_dialogs y motor de búsqueda."""
        code = obtener_idioma_activo(persistent_obj)
        recargar_dialogos_personalizados(persistent_obj)
        lineas = []

        # 1. Plataforma y SUP
        env_txt = ui_txt("env_android", code) if es_movil() else ui_txt("env_pc", code)
        lineas.append(("info", ui_txt("diag_env", code).format(env_txt)))
        sup_ok = False
        try:
            sup_ok = bool(store.mas_submod_utils.isSubmodInstalled("Submod Updater Plugin"))
        except Exception:
            sup_ok = False
        lineas.append(("ok" if sup_ok else "info", ui_txt("diag_sup_yes" if sup_ok else "diag_sup_no", code)))

        # 2. Detección de archivos antiguos sueltos de v1.5.0 / v1.6.0
        legacy_encontrados = []
        try:
            submods_root = os.path.join(renpy.config.gamedir, "Submods")
            for legacy_fn in ("VoyAJugarAUnJuegoEspecifico.rpy", "VoyAJugarAUnJuegoEspecifico.rpyc"):
                if os.path.isfile(os.path.join(submods_root, legacy_fn)):
                    legacy_encontrados.append(legacy_fn)
        except Exception:
            pass
        if legacy_encontrados:
            lineas.append(("warn", ui_txt("diag_legacy_warn", code).format(u", ".join(legacy_encontrados))))
        else:
            lineas.append(("ok", ui_txt("diag_legacy_ok", code)))

        # 3. Catálogo y carpeta custom_dialogs
        n_base, n_custom, n_over = obtener_conteo_catalogo()
        lineas.append(("ok", ui_txt("diag_catalog", code).format(base=n_base, custom=n_custom, overrides=n_over)))
        carpeta = obtener_ruta_custom_dialogs()
        if carpeta and os.path.isdir(carpeta):
            json_count = len([f for f in os.listdir(carpeta) if _to_unicode(f).lower().endswith(u".json")])
            lineas.append(("ok", ui_txt("diag_folder_ok", code).format(json_count)))
        else:
            lineas.append(("info", ui_txt("diag_folder_missing", code)))

        # 4. Autotest interno del motor
        total_t, fallos_t = _ejecutar_autotest_motor()
        if fallos_t == 0:
            lineas.append(("ok", ui_txt("diag_selftest_ok", code).format(total_t)))
        else:
            lineas.append(("err", ui_txt("diag_selftest_fail", code).format(fallos_t)))

        # 5. Archivos custom_dialogs cargados, avisos y errores
        for fn_ok, cnt in _CUSTOM_ARCHIVOS_OK:
            lineas.append(("ok", u"  + custom_dialogs/{0} ({1})".format(fn_ok, cnt)))

        if not _CUSTOM_ERRORES and not _CUSTOM_AVISOS:
            lineas.append(("ok", ui_txt("diag_json_ok", code)))
        if _CUSTOM_ERRORES:
            lineas.append(("err", ui_txt("diag_json_err_hdr", code).format(len(_CUSTOM_ERRORES))))
            for e in _CUSTOM_ERRORES[:8]:
                lineas.append(("err", u"  - " + e))
        if _CUSTOM_AVISOS:
            lineas.append(("warn", ui_txt("diag_json_warn_hdr", code).format(len(_CUSTOM_AVISOS))))
            for w in _CUSTOM_AVISOS[:8]:
                lineas.append(("warn", u"  - " + w))

        try:
            store._mas_juego_diag_reporte = lineas
            renpy.restart_interaction()
        except Exception:
            pass
        return lineas

    def obtener_chips_prueba():
        """Devuelve botones rápidos táctiles para el probador de detección (ideal móvil)."""
        chips = [u"Dark Souls", u"GTA VC", u"Pokémon", u"SM64CoopDX", u"Lost Ark"]
        for j in _JUEGOS_JSON[:2]:
            nom = nombre_juego_localizado(j)
            if nom not in chips:
                chips.insert(0, nom)
        return chips[:6]

    # Construir índice base inmediatamente en init -5
    reconstruir_indice()


# ==============================================================================
# INICIALIZACIÓN EN ARRANQUE (tras cargar persistent y addons init 1)
# ==============================================================================
init 10 python:
    store.mas_juego_especifico.inicializar_en_arranque(persistent)


# ==============================================================================
# PANEL DE AJUSTES EN EL MENÚ DE SUBMODS DE MAS (100% Ren'Py 6.99 compatible)
# ==============================================================================
screen mas_juego_especifico_settings():
    $ _mod = store.mas_juego_especifico
    $ _lang_lbl = _mod.etiqueta_idioma(persistent)
    $ _entry_lbl = _mod.etiqueta_modo_entrada(persistent._mas_juego_modo_entrada)
    $ _brb_lbl = _mod.etiqueta_modo_brb(persistent._mas_juego_brb_modo)
    $ _env_lbl = _mod.ui_txt("env_android") if _mod.es_movil() else _mod.ui_txt("env_pc")
    $ _n_base, _n_custom, _n_over = _mod.obtener_conteo_catalogo()
    $ _total_partidas, _fav_nombre, _fav_veces = _mod.obtener_estadisticas(persistent)

    vbox:
        xmaximum 860
        xfill True
        spacing 6

        text _mod.ui_txt("summary_line").format(ver=_mod.SUBMOD_VERSION, env=_env_lbl, base=_n_base, custom=_n_custom):
            style "main_menu_version"
            xalign 0.0

        # Perfiles rápidos de 1 toque (Móvil / PC)
        hbox:
            spacing 16
            textbutton _mod.ui_txt("btn_profile_mobile"):
                selected (persistent._mas_juego_modo_entrada == "catalog" and persistent._mas_juego_brb_modo == "never")
                action Function(_mod.aplicar_perfil_movil, persistent)
            textbutton _mod.ui_txt("btn_profile_pc"):
                selected (persistent._mas_juego_modo_entrada == "menu" and persistent._mas_juego_brb_modo == "ask")
                action Function(_mod.aplicar_perfil_pc, persistent)

        # Ajustes principales
        textbutton _mod.ui_txt("btn_lang").format(_lang_lbl):
            action Function(_mod.ciclar_idioma, persistent)

        textbutton _mod.ui_txt("btn_entry").format(_entry_lbl):
            action Function(_mod.ciclar_modo_entrada, persistent)

        textbutton _mod.ui_txt("btn_brb").format(_brb_lbl):
            action Function(_mod.ciclar_modo_brb, persistent)

        textbutton _mod.ui_txt("btn_memory"):
            action ToggleField(persistent, "_mas_juego_usar_memoria")

        textbutton _mod.ui_txt("btn_affection"):
            action ToggleField(persistent, "_mas_juego_usar_afecto")

        textbutton _mod.ui_txt("btn_example"):
            selected persistent._mas_juego_incluir_ejemplo
            action Function(_mod.accion_toggle_ejemplo, persistent)

        # Herramientas de verificación y custom_dialogs
        hbox:
            spacing 16
            textbutton _mod.ui_txt("btn_verify"):
                action [
                    Function(_mod.verificar_todo, persistent),
                    Show("mas_juego_especifico_diag")
                ]
            textbutton _mod.ui_txt("btn_check_update"):
                action Function(_mod.verificar_actualizaciones_github)

        hbox:
            spacing 16
            textbutton _mod.ui_txt("btn_reload"):
                action Function(_mod.accion_recargar_custom, persistent)
            textbutton _mod.ui_txt("btn_tester"):
                action Show("mas_juego_especifico_tester")

        textbutton _mod.ui_txt("btn_create_tpl"):
            action Function(_mod.crear_plantilla_en_carpeta, persistent)

        if store._mas_juego_reload_msg:
            text _mod.escapar_texto_renpy(store._mas_juego_reload_msg):
                style "main_menu_version"
                xalign 0.0

        if store._mas_juego_update_estado:
            text _mod.escapar_texto_renpy(store._mas_juego_update_estado):
                style "main_menu_version"
                xalign 0.0
            if store._mas_juego_update_url:
                textbutton _mod.ui_txt("btn_open_releases"):
                    action OpenURL(store._mas_juego_update_url)

        # Estadísticas e historial
        if _total_partidas > 0 and _fav_nombre:
            $ _fav_seguro = _mod.escapar_texto_renpy(_fav_nombre)
            text _mod.ui_txt("stats_line").format(total=_total_partidas, fav=_fav_seguro, veces=_fav_veces):
                style "main_menu_version"
                xalign 0.0

            if not store._mas_juego_confirmar_reset:
                textbutton _mod.ui_txt("btn_reset"):
                    action SetVariable("_mas_juego_confirmar_reset", True)
            else:
                hbox:
                    spacing 15
                    textbutton _mod.ui_txt("btn_reset_confirm"):
                        action [
                            Function(_mod.limpiar_historial, persistent),
                            SetVariable("_mas_juego_confirmar_reset", False)
                        ]
                    textbutton _mod.ui_txt("btn_cancel"):
                        action SetVariable("_mas_juego_confirmar_reset", False)
        else:
            text _mod.ui_txt("stats_empty"):
                style "main_menu_version"
                xalign 0.0


# ==============================================================================
# MODAL DE VERIFICACIÓN / DIAGNÓSTICOS
# ==============================================================================
screen mas_juego_especifico_diag():
    modal True
    zorder 200
    $ _mod = store.mas_juego_especifico
    $ _reporte = store._mas_juego_diag_reporte or []

    add Solid("#00000099")

    frame:
        style "confirm_frame"
        xalign 0.5
        yalign 0.5
        xmaximum 920
        ymaximum 600
        padding (30, 24)

        vbox:
            spacing 12
            xfill True

            text _mod.ui_txt("diag_title").format(_mod.SUBMOD_VERSION):
                size 28
                xalign 0.5

            viewport:
                scrollbars "vertical"
                mousewheel True
                draggable True
                ymaximum 390
                xfill True

                vbox:
                    spacing 6
                    xfill True
                    for _nivel, _linea in _reporte:
                        $ _lseg = _mod.escapar_texto_renpy(_linea)
                        if _nivel == "err":
                            text (u"[[ERROR] " + _lseg) size 19 color "#ff6666" xalign 0.0
                        elif _nivel == "warn":
                            text (u"[[WARN] " + _lseg) size 19 color "#ffbb44" xalign 0.0
                        elif _nivel == "ok":
                            text (u"[[OK] " + _lseg) size 19 color "#55cc66" xalign 0.0
                        else:
                            text _lseg size 19 xalign 0.0

            hbox:
                xalign 0.5
                spacing 24
                textbutton _mod.ui_txt("btn_reload"):
                    action Function(_mod.verificar_todo, persistent)
                textbutton _mod.ui_txt("btn_close"):
                    action Hide("mas_juego_especifico_diag")


# ==============================================================================
# MODAL PROBADOR DE DETECCIÓN EN VIVO (PC Y MÓVIL)
# ==============================================================================
screen mas_juego_especifico_tester():
    modal True
    zorder 200
    $ _mod = store.mas_juego_especifico
    $ _q = store._mas_juego_test_query or u""
    $ _match_j, _match_nom = _mod.buscar_juego_con_nombre(_q)
    $ _chips = _mod.obtener_chips_prueba()

    add Solid("#00000099")

    frame:
        style "confirm_frame"
        xalign 0.5
        yalign 0.5
        xmaximum 880
        padding (30, 24)

        vbox:
            spacing 14
            xfill True

            text _mod.ui_txt("tester_title"):
                size 28
                xalign 0.5

            text _mod.ui_txt("tester_hint"):
                size 20
                xalign 0.0

            frame:
                xfill True
                padding (12, 8)
                input value VariableInputValue("_mas_juego_test_query") length 60 exclude "{}[]"

            # Botones táctiles rápidos en 2 filas (ideales para probar en móvil sin teclado)
            $ _chips_r1 = _chips[:3]
            $ _chips_r2 = _chips[3:6]
            hbox:
                spacing 12
                for _chip in _chips_r1:
                    textbutton _mod.escapar_texto_renpy(_chip):
                        text_size 18
                        action SetVariable("_mas_juego_test_query", _chip)
            if _chips_r2:
                hbox:
                    spacing 12
                    for _chip in _chips_r2:
                        textbutton _mod.escapar_texto_renpy(_chip):
                            text_size 18
                            action SetVariable("_mas_juego_test_query", _chip)

            if not _q.strip():
                text _mod.ui_txt("tester_empty") size 20 xalign 0.0
            elif _match_j is not None:
                $ _m_nom = _mod.escapar_texto_renpy(_match_nom)
                $ _m_cat = _mod.etiqueta_categoria(_match_j["category"])
                $ _m_src = _mod.ui_txt("tester_source_base") if not _match_j.get("_custom") else _mod.escapar_texto_renpy(_match_j.get("_source", u"custom"))
                $ _m_ret = _mod.ui_txt("tester_yes") if (_match_j.get("return_lines") or _match_j.get("return_lines_en")) else _mod.ui_txt("tester_no")
                $ _m_vars = _mod.contar_variaciones(_match_j)
                text _mod.ui_txt("tester_found").format(name=_m_nom) size 22 color "#55cc66" xalign 0.0
                text _mod.ui_txt("tester_meta").format(id=_match_j["id"], cat=_m_cat, vars=_m_vars, ret=_m_ret) size 19 xalign 0.0
                text _mod.ui_txt("tester_source").format(_m_src) size 19 xalign 0.0
            else:
                text _mod.ui_txt("tester_not_found") size 21 color "#ffaa44" xalign 0.0

            hbox:
                xalign 0.5
                spacing 24
                if _q:
                    textbutton _mod.ui_txt("btn_clear"):
                        action SetVariable("_mas_juego_test_query", u"")
                textbutton _mod.ui_txt("btn_close"):
                    action Hide("mas_juego_especifico_tester")


# ==============================================================================
# REGISTRO DEL EVENTO DE DESPEDIDA (BYE)
# ==============================================================================
init 5 python:
    addEvent(
        Event(
            persistent.farewell_database,
            eventlabel="bye_jugar_juego_especifico",
            prompt="Voy a jugar a un juego específico",
            pool=True,
            unlocked=True
        ),
        code="BYE"
    )


# ==============================================================================
# SUBRUTINA AUXILIAR PARA REPRODUCIR LISTAS DE (exp, texto) CON ROLLBACK LIMPIO
# ==============================================================================
label _mas_juego_decir_lista(lineas_decir):
    $ _dl_idx = 0
    while _dl_idx < len(lineas_decir):
        $ _dl_exp, _dl_txt = lineas_decir[_dl_idx]
        $ renpy.show("monika " + _dl_exp)
        $ _dl_idx += 1
        $ renpy.say(m, _dl_txt)
    return


# ==============================================================================
# FLUJO PRINCIPAL DE DESPEDIDA (BILINGÜE ES/EN + MODOS PC/MÓVIL + CUSTOM)
# ==============================================================================
label bye_jugar_juego_especifico:
    $ _mod = mas_juego_especifico
    $ _lang = _mod.obtener_idioma_activo(persistent)
    $ _usar_afecto = bool(getattr(persistent, "_mas_juego_usar_afecto", True))
    $ _es_normal = (not _usar_afecto) or mas_isMoniNormal(higher=True)
    $ _es_upset = _usar_afecto and mas_isMoniUpset()
    $ _es_dis = _usar_afecto and mas_isMoniDis()

    # Saludo inicial adaptado al nivel de afecto e idioma
    if _es_normal:
        call _mas_juego_decir_lista(_mod.flow_lines("intro_normal", _lang))
    elif _es_upset:
        call _mas_juego_decir_lista(_mod.flow_lines("intro_upset", _lang))
    elif _es_dis:
        call _mas_juego_decir_lista(_mod.flow_lines("intro_dis", _lang))
    else:
        call _mas_juego_decir_lista(_mod.flow_lines("intro_broken", _lang))

    $ _juego_elegido_texto = None
    $ _juego_match = None
    $ _modo_entrada = getattr(persistent, "_mas_juego_modo_entrada", "menu") or "menu"
    $ _recientes = persistent._mas_juegos_recientes if isinstance(persistent._mas_juegos_recientes, list) else []

    # Modo directo al catálogo (ideal móvil: sin teclado)
    if _modo_entrada == "catalog" and (_es_normal or _es_upset):
        $ _eligiendo_cat = True
        while _eligiendo_cat:
            python:
                _items_cats = [
                    (_mod.etiqueta_categoria(cid, _lang), cid, False, False)
                    for cid in _mod.obtener_categorias_activas()
                ]
                _final_cats = [
                    (_mod.ui_txt("menu_write", _lang), "__write__", False, False, 20),
                    (_mod.ui_txt("menu_stay", _lang), "__stay__", False, False, 0),
                ]
            show monika at t21
            call screen mas_gen_scrollable_menu(_items_cats, mas_ui.SCROLLABLE_MENU_TALL_AREA, mas_ui.SCROLLABLE_MENU_XALIGN, *_final_cats)
            show monika at t11
            if _return == "__stay__" or not _return:
                if _es_normal:
                    call _mas_juego_decir_lista(_mod.flow_lines("stay_normal", _lang))
                else:
                    call _mas_juego_decir_lista(_mod.flow_lines("stay_other", _lang))
                return
            elif _return == "__write__":
                $ _juego_elegido_texto = None
                $ _eligiendo_cat = False
            else:
                $ _cat_sel = _return
                python:
                    _juegos_cat = _mod.obtener_juegos_de_categoria(_cat_sel)
                    _items_juegos = [
                        (_mod.escapar_texto_renpy(_mod.nombre_juego_localizado(j, _lang)), j["id"], False, False)
                        for j in _juegos_cat
                    ]
                    _final_juegos = [
                        (_mod.ui_txt("menu_back", _lang), False, False, False, 20)
                    ]
                show monika at t21
                call screen mas_gen_scrollable_menu(_items_juegos, mas_ui.SCROLLABLE_MENU_TALL_AREA, mas_ui.SCROLLABLE_MENU_XALIGN, *_final_juegos)
                show monika at t11
                if _return:
                    $ _juego_match = _mod.obtener_juego_por_id(_return)
                    if _juego_match:
                        $ _juego_elegido_texto = _mod.nombre_juego_localizado(_juego_match, _lang)
                        $ _eligiendo_cat = False

    # Menú completo (escribir / recientes / catálogo / quedarse)
    elif _modo_entrada == "menu" and (_es_normal or _es_upset):
        $ _eligiendo = True
        $ _opt_write = _mod.ui_txt("menu_write", _lang)
        $ _opt_recents = _mod.ui_txt("menu_recents", _lang)
        $ _opt_catalog = _mod.ui_txt("menu_catalog", _lang)
        $ _opt_stay = _mod.ui_txt("menu_stay", _lang)

        while _eligiendo:
            menu:
                "[_opt_write]":
                    $ _juego_elegido_texto = None
                    $ _eligiendo = False

                "[_opt_recents]" if len(_recientes) > 0:
                    python:
                        _items_recientes = [
                            (_mod.escapar_texto_renpy(g), g, False, False)
                            for g in _recientes
                        ]
                        _final_recientes = [
                            (_mod.ui_txt("menu_back", _lang), False, False, False, 20)
                        ]
                    show monika at t21
                    call screen mas_gen_scrollable_menu(_items_recientes, mas_ui.SCROLLABLE_MENU_LOW_AREA, mas_ui.SCROLLABLE_MENU_XALIGN, *_final_recientes)
                    show monika at t11
                    if _return:
                        $ _juego_elegido_texto = _return
                        $ _eligiendo = False

                "[_opt_catalog]":
                    python:
                        _items_cats = [
                            (_mod.etiqueta_categoria(cid, _lang), cid, False, False)
                            for cid in _mod.obtener_categorias_activas()
                        ]
                        _final_cats = [
                            (_mod.ui_txt("menu_back", _lang), False, False, False, 20)
                        ]
                    show monika at t21
                    call screen mas_gen_scrollable_menu(_items_cats, mas_ui.SCROLLABLE_MENU_TALL_AREA, mas_ui.SCROLLABLE_MENU_XALIGN, *_final_cats)
                    show monika at t11
                    if _return:
                        $ _cat_sel = _return
                        python:
                            _juegos_cat = _mod.obtener_juegos_de_categoria(_cat_sel)
                            _items_juegos = [
                                (_mod.escapar_texto_renpy(_mod.nombre_juego_localizado(j, _lang)), j["id"], False, False)
                                for j in _juegos_cat
                            ]
                            _final_juegos = [
                                (_mod.ui_txt("menu_back", _lang), False, False, False, 20)
                            ]
                        show monika at t21
                        call screen mas_gen_scrollable_menu(_items_juegos, mas_ui.SCROLLABLE_MENU_TALL_AREA, mas_ui.SCROLLABLE_MENU_XALIGN, *_final_juegos)
                        show monika at t11
                        if _return:
                            $ _juego_match = _mod.obtener_juego_por_id(_return)
                            if _juego_match:
                                $ _juego_elegido_texto = _mod.nombre_juego_localizado(_juego_match, _lang)
                                $ _eligiendo = False

                "[_opt_stay]":
                    if _es_normal:
                        call _mas_juego_decir_lista(_mod.flow_lines("stay_normal", _lang))
                    else:
                        call _mas_juego_decir_lista(_mod.flow_lines("stay_other", _lang))
                    return

    # Si no se eligió desde el selector, pedir texto con mas_input (bloqueando {}[])
    if _juego_elegido_texto is None:
        python:
            _prompt_in = _mod.ui_txt("input_prompt", _lang)
            try:
                _juego_elegido_texto = mas_input(
                    _prompt_in,
                    exclude="{}[]",
                    length=60
                ).strip()
            except Exception:
                _juego_elegido_texto = renpy.input(_prompt_in).strip()

    # Resolver coincidencia, nombre canónico y registrar historial
    python:
        _nombre_match = None
        if _juego_match is None and _juego_elegido_texto:
            _juego_match, _nombre_match = _mod.buscar_juego_con_nombre(_juego_elegido_texto, _lang)

        if _juego_match is not None:
            _nombre_canonico = _nombre_match if _nombre_match else _mod.nombre_juego_localizado(_juego_match, _lang)
            persistent._mas_ultimo_juego_jugado = _nombre_canonico
            persistent._mas_ultimo_juego_id = _juego_match["id"]
            persistent._mas_ultimo_juego_cat = _juego_match["category"]
        elif _juego_elegido_texto:
            _nombre_canonico = _juego_elegido_texto
            persistent._mas_ultimo_juego_jugado = _nombre_canonico
            persistent._mas_ultimo_juego_id = None
            persistent._mas_ultimo_juego_cat = None
        else:
            _nombre_canonico = _mod.ui_txt("default_game_name", _lang)
            persistent._mas_ultimo_juego_jugado = _nombre_canonico
            persistent._mas_ultimo_juego_id = None
            persistent._mas_ultimo_juego_cat = None

        _nombre_seguro = _mod.escapar_texto_renpy(_nombre_canonico)
        _veces_jugado = _mod.registrar_partida(_nombre_canonico, persistent) if _juego_elegido_texto else 0

    # --- REACCIÓN DE MONIKA SEGÚN AFECTO Y JUEGO ---
    if _es_normal:
        if _juego_match is not None:
            $ _lineas_despedida = _mod.obtener_dialogo_despedida(_juego_match, renpy.random, _lang)
            call _mas_juego_decir_lista(_lineas_despedida)
        elif _juego_elegido_texto:
            $ _gen_var = renpy.random.choice(_mod.flow_lines("unknown_game", _lang))
            $ _gen_fmt = [(e, t % {"juego": _nombre_seguro}) for e, t in _gen_var]
            call _mas_juego_decir_lista(_gen_fmt)
        else:
            call _mas_juego_decir_lista(_mod.flow_lines("empty_game", _lang))

        # Comentario extra de memoria si juega mucho al mismo título
        if getattr(persistent, "_mas_juego_usar_memoria", True) and _veces_jugado >= 3 and renpy.random.randint(1, 100) <= 40:
            call _mas_juego_decir_lista(_mod.formatear_lineas_flujo("fav_comment", _nombre_seguro, _lang))

    elif _es_upset:
        if _juego_elegido_texto:
            call _mas_juego_decir_lista(_mod.formatear_lineas_flujo("upset_named", _nombre_seguro, _lang))
        else:
            call _mas_juego_decir_lista(_mod.flow_lines("upset_empty", _lang))
        return "quit"

    elif _es_dis:
        call _mas_juego_decir_lista(_mod.flow_lines("dis_bye", _lang))
        return "quit"

    else:
        call _mas_juego_decir_lista(_mod.flow_lines("broken_bye", _lang))
        return "quit"

    # --- LÓGICA DE SEGUNDO PLANO (BRB) SEGÚN AJUSTES ---
    python:
        _modo_brb = getattr(persistent, "_mas_juego_brb_modo", "ask")
        if _modo_brb == "ask":
            _preguntar_brb = True
        elif _modo_brb == "never":
            _preguntar_brb = False
        else:
            _preguntar_brb = (renpy.random.randint(1, 100) <= 50)

    if _preguntar_brb:
        call _mas_juego_decir_lista(_mod.flow_lines("brb_ask", _lang))
        $ _opt_brb_yes = _mod.ui_txt("menu_brb_yes", _lang)
        $ _opt_brb_no = _mod.ui_txt("menu_brb_no", _lang)
        menu:
            "[_opt_brb_yes]":
                python:
                    import datetime
                    persistent._mas_juego_brb_inicio = datetime.datetime.now()
                if mas_isMoniEnamored(higher=True):
                    call _mas_juego_decir_lista(_mod.flow_lines("brb_accept_enamored", _lang))
                else:
                    call _mas_juego_decir_lista(_mod.flow_lines("brb_accept_normal", _lang))
                $ mas_idle_mailbox.send_idle_cb("idle_custom_juego_callback")
                return "idle"
            "[_opt_brb_no]":
                call _mas_juego_decir_lista(_mod.flow_lines("brb_decline", _lang))
                return "quit"
    else:
        call _mas_juego_decir_lista(_mod.flow_lines("quit_normal", _lang))
        return "quit"


# ==============================================================================
# CALLBACK AL REGRESAR DEL SEGUNDO PLANO (BRB)
# ==============================================================================
label idle_custom_juego_callback:
    python:
        _mod = mas_juego_especifico
        _lang = _mod.obtener_idioma_activo(persistent)
        _usar_afecto = bool(getattr(persistent, "_mas_juego_usar_afecto", True))
        _es_normal = (not _usar_afecto) or mas_isMoniNormal(higher=True)
        _es_upset = _usar_afecto and mas_isMoniUpset()
        _es_dis = _usar_afecto and mas_isMoniDis()

        _nombre_raw = persistent._mas_ultimo_juego_jugado if persistent._mas_ultimo_juego_jugado else _mod.ui_txt("default_game_name", _lang)
        _nombre_seguro = _mod.escapar_texto_renpy(_nombre_raw)
        _juego_id_ret = persistent._mas_ultimo_juego_id
        _cat_id_ret = persistent._mas_ultimo_juego_cat

        _minutos_jugados = _mod.calcular_minutos_brb(persistent._mas_juego_brb_inicio)
        persistent._mas_juego_brb_inicio = None
        _min_enteros = int(round(_minutos_jugados))

    if _es_normal:
        if _minutos_jugados < 2.0:
            call _mas_juego_decir_lista(_mod.formatear_lineas_flujo("ret_under_2", _nombre_seguro, _lang))
        elif _minutos_jugados < 10.0:
            call _mas_juego_decir_lista(_mod.formatear_lineas_flujo("ret_under_10", _nombre_seguro, _lang))
        elif _minutos_jugados < 30.0:
            call _mas_juego_decir_lista(_mod.formatear_lineas_flujo("ret_under_30", _nombre_seguro, _lang))
        elif _minutos_jugados < 60.0:
            if _min_enteros >= 40:
                call _mas_juego_decir_lista(_mod.formatear_lineas_flujo("ret_40_60", _nombre_seguro, _lang))
            else:
                call _mas_juego_decir_lista(_mod.formatear_lineas_flujo("ret_30_40", _nombre_seguro, _lang))
        elif _minutos_jugados < 120.0:
            call _mas_juego_decir_lista(_mod.formatear_lineas_flujo("ret_under_120", _nombre_seguro, _lang))
        else:
            call _mas_juego_decir_lista(_mod.formatear_lineas_flujo("ret_over_120", _nombre_seguro, _lang))

        # Comentario contextual según el juego o su categoría
        if getattr(persistent, "_mas_juego_usar_memoria", True) and _minutos_jugados >= 2.0 and (_juego_id_ret or _cat_id_ret):
            $ _lineas_ret = _mod.obtener_dialogo_retorno(_juego_id_ret, _cat_id_ret, _nombre_seguro, renpy.random, _lang)
            call _mas_juego_decir_lista(_lineas_ret)

    elif _es_upset:
        call _mas_juego_decir_lista(_mod.flow_lines("ret_upset", _lang))
    elif _es_dis:
        call _mas_juego_decir_lista(_mod.flow_lines("ret_dis", _lang))
    else:
        call _mas_juego_decir_lista(_mod.flow_lines("ret_broken", _lang))

    return

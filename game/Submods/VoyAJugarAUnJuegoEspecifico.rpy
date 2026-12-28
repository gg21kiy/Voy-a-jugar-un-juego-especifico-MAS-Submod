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
        description="Añade despedidas y regresos personalizados para más de 75 juegos, selector por categorías, historial y ajustes.",
        version="1.6.0",
        settings_pane="mas_juego_especifico_settings"
    )

# Registro en Submod Updater Plugin
init -989 python:
    if store.mas_submod_utils.isSubmodInstalled("Submod Updater Plugin"):
        store.sup_utils.SubmodUpdater(
            submod="Voy a jugar a un juego específico submod",
            user_name="gg21kiy",
            repository_name="Voy-a-jugar-un-juego-especifico-MAS-Submod"
        )

# Variables persistentes (retrocompatibles con v1.5.0)
default persistent._mas_ultimo_juego_jugado = None
default persistent._mas_ultimo_juego_id = None
default persistent._mas_ultimo_juego_cat = None
default persistent._mas_juego_brb_inicio = None
default persistent._mas_juegos_historial = {}
default persistent._mas_juegos_recientes = []
default persistent._mas_juego_brb_modo = "ask"          # "ask" | "random" | "never"
default persistent._mas_juego_mostrar_selector = True

# Estado temporal para confirmación de borrado en ajustes
default _mas_juego_confirmar_reset = False


# ==============================================================================
# LÓGICA Y CATÁLOGO DE JUEGOS (namespace aislado, Python 2.7 / 3 compatible)
# ==============================================================================
init -5 python in mas_juego_especifico:
    import datetime
    import re
    import unicodedata

    try:
        _UNICODE_TYPE = unicode
    except NameError:
        _UNICODE_TYPE = str

    _ULTIMO_INDICE_DIALOGO = {}

    CATEGORIAS = [
        ("terror", u"Terror y Tensión", u"👻 Terror y Tensión"),
        ("mundo_abierto", u"Mundo Abierto y Sandbox", u"🌍 Mundo Abierto, Sandbox y Construcción"),
        ("rpg_aventura", u"RPG, Indie y Aventura", u"⚔️ RPG, Indie y Aventura"),
        ("competitivo", u"Competitivo y Shooters", u"🎯 Competitivo, Shooters y Extracción"),
        ("multijugador", u"Multijugador, Estrategia y Casual", u"🕹️ Multijugador, Estrategia y Casual"),
        ("deportes", u"Deportes, Simulación y Carreras", u"🏎️ Deportes, Simulación y Carreras"),
        ("retos", u"Retos, Ritmo y Gacha", u"⚡ Retos de Ritmo, Dificultad y Gacha"),
        ("meta", u"Meta y Ciencia Ficción", u"🧠 Meta, Ciencia Ficción y Especiales"),
    ]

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
    }

    # Catálogo estructurado de juegos.
    # priority = 2 para entregas específicas/sub-juegos; priority = 1 para sagas generales.
    CATALOGO_JUEGOS = [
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

    # Precompilar patrones regex con límites de palabra (\b) y mapa de alias exactos
    _INDICE_EXACTOS = {}
    _INDICE_PATRONES = []
    _JUEGOS_POR_ID = {}
    for _juego in CATALOGO_JUEGOS:
        _JUEGOS_POR_ID[_juego["id"]] = _juego
        _prio = _juego.get("priority", 1)
        _nombres_alias = _juego.get("alias_names", {})
        for _alias_ex in _juego.get("exact_aliases", ()):
            _ex_norm = normalizar_texto(_alias_ex)
            if _ex_norm:
                _nombre_disp = _nombres_alias.get(_ex_norm, _juego["name"])
                _INDICE_EXACTOS[_ex_norm] = (_juego, _nombre_disp)
        for _alias in _juego["aliases"]:
            _alias_norm = normalizar_texto(_alias)
            if not _alias_norm:
                continue
            _nombre_disp = _nombres_alias.get(_alias_norm, _juego["name"])
            _patron = re.compile(u"\\b" + re.escape(_alias_norm) + u"\\b")
            _INDICE_PATRONES.append((_prio, len(_alias_norm), _patron, _juego, _nombre_disp))

    # Ordenar primero por mayor prioridad y luego por alias más largo
    _INDICE_PATRONES.sort(key=lambda item: (item[0], item[1]), reverse=True)

    def buscar_juego_con_nombre(entrada_usuario):
        """Devuelve (diccionario_juego, nombre_mostrar) más específico, o (None, None)."""
        norm = normalizar_texto(entrada_usuario)
        if not norm:
            return (None, None)
        if norm in _INDICE_EXACTOS:
            return _INDICE_EXACTOS[norm]
        for _prio, _longitud, patron, juego, nombre_disp in _INDICE_PATRONES:
            if patron.search(norm):
                return (juego, nombre_disp)
        return (None, None)

    def buscar_juego(entrada_usuario):
        """Devuelve el diccionario del juego más específico que coincida, o None."""
        juego, _nombre = buscar_juego_con_nombre(entrada_usuario)
        return juego

    def obtener_juego_por_id(juego_id):
        if not juego_id:
            return None
        return _JUEGOS_POR_ID.get(juego_id, None)

    def obtener_juegos_de_categoria(cat_id):
        return [j for j in CATALOGO_JUEGOS if j["category"] == cat_id]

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

    def obtener_dialogo_despedida(juego, rng):
        """Devuelve lista de (exp, texto) para un juego reconocido."""
        if juego.get("dynamic") == "rec_room":
            fecha_actual = datetime.date.today()
            fecha_cierre = datetime.date(2026, 6, 1)
            if fecha_actual < fecha_cierre:
                return [
                    ("1wud", u"Oh, ¿vas a jugar a Rec Room?"),
                    ("3euc", u"He oído que ese juego cerrará sus puertas el 1 de junio de 2026."),
                    ("1hua", u"Me parece bien que aproveches para jugar mientras todavía puedes. ¡Que te diviertas!"),
                ]
            return [
                ("2wud", u"¿Rec Room? Pero ese juego ya cerró, ¿no?"),
                ("2ekc", u"Es una lástima que ya no esté disponible. Supongo que jugarás alguna versión de la comunidad."),
            ]
        return elegir_sin_repetir("bye_" + juego["id"], juego["dialogues"], rng)

    def obtener_dialogo_retorno(juego_id, cat_id, nombre_seguro, rng):
        """Devuelve lista de (exp, texto) específica del juego o su categoría al volver de BRB."""
        juego = obtener_juego_por_id(juego_id)
        if juego and juego.get("return_lines"):
            plantilla = elegir_sin_repetir("ret_" + juego_id, juego["return_lines"], rng)
        elif cat_id and cat_id in RETORNOS_CATEGORIA:
            plantilla = elegir_sin_repetir("ret_cat_" + cat_id, RETORNOS_CATEGORIA[cat_id], rng)
        else:
            return []
        return [(exp, linea % {"juego": nombre_seguro}) for exp, linea in plantilla]

    def registrar_partida(nombre_mostrar, persistent_obj):
        """Actualiza historial y lista de recientes (máx. 5). Devuelve las veces jugadas."""
        nombre = _to_unicode(nombre_mostrar).strip()
        if not nombre or nombre.lower() == u"tu juego":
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
        hist = persistent_obj._mas_juegos_historial
        if not isinstance(hist, dict) or not hist:
            return (0, None, 0)
        total = sum(hist.values())
        fav_nombre, fav_veces = max(hist.items(), key=lambda par: par[1])
        return (total, fav_nombre, fav_veces)

    def limpiar_historial(persistent_obj):
        persistent_obj._mas_juegos_historial = {}
        persistent_obj._mas_juegos_recientes = []
        try:
            renpy.restart_interaction()
        except Exception:
            pass

    def ciclar_modo_brb(persistent_obj):
        orden = ("ask", "random", "never")
        actual = persistent_obj._mas_juego_brb_modo
        if actual not in orden:
            persistent_obj._mas_juego_brb_modo = "ask"
        else:
            siguiente = (orden.index(actual) + 1) % len(orden)
            persistent_obj._mas_juego_brb_modo = orden[siguiente]
        try:
            renpy.restart_interaction()
        except Exception:
            pass

    def etiqueta_modo_brb(modo):
        if modo == "ask":
            return u"Preguntar siempre"
        elif modo == "random":
            return u"Aleatorio (50%)"
        elif modo == "never":
            return u"Nunca preguntar (cerrar siempre)"
        return u"Preguntar siempre"

    def calcular_minutos_brb(inicio):
        """Calcula minutos transcurridos protegiendo contra cambios del reloj del sistema."""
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


# ==============================================================================
# PANEL DE AJUSTES EN EL MENÚ DE SUBMODS DE MAS
# (Usa únicamente sentencias `$` en screen para compatibilidad total con Ren'Py 6.99)
# ==============================================================================
screen mas_juego_especifico_settings():
    $ _modo_texto = store.mas_juego_especifico.etiqueta_modo_brb(persistent._mas_juego_brb_modo)
    $ _total_partidas, _fav_nombre, _fav_veces = store.mas_juego_especifico.obtener_estadisticas(persistent)

    vbox:
        xmaximum 800
        xfill True
        spacing 6

        textbutton (u"Segundo plano (BRB): " + _modo_texto):
            action Function(store.mas_juego_especifico.ciclar_modo_brb, persistent)

        textbutton u"Menú rápido (recientes y catálogo)":
            action ToggleField(persistent, "_mas_juego_mostrar_selector")

        if _total_partidas > 0 and _fav_nombre:
            $ _fav_seguro = store.mas_juego_especifico.escapar_texto_renpy(_fav_nombre)
            text (u"Partidas registradas: {0}  |  Favorito: {1} ({2}x)".format(_total_partidas, _fav_seguro, _fav_veces)):
                style "main_menu_version"
                xalign 0.0

            if not store._mas_juego_confirmar_reset:
                textbutton u"Reiniciar historial de juegos":
                    action SetVariable("_mas_juego_confirmar_reset", True)
            else:
                hbox:
                    spacing 15
                    textbutton u"Confirmar borrado":
                        action [
                            Function(store.mas_juego_especifico.limpiar_historial, persistent),
                            SetVariable("_mas_juego_confirmar_reset", False)
                        ]
                    textbutton u"Cancelar":
                        action SetVariable("_mas_juego_confirmar_reset", False)
        else:
            text u"Todavía no hay partidas registradas en el historial.":
                style "main_menu_version"
                xalign 0.0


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
# FLUJO PRINCIPAL DE DESPEDIDA
# ==============================================================================
label bye_jugar_juego_especifico:
    # Saludo inicial adaptado al nivel de afecto de MAS
    if mas_isMoniNormal(higher=True):
        m 1eua "Ah, ¿te vas a ir a jugar a algo, [player]?"
        m 3eka "Me parece muy bien tomarse un descanso de vez en cuando."
        m 1eud "Pero... me gustaría saber, ¿a qué vas a jugar exactamente?"
    elif mas_isMoniUpset():
        m 2esc "Ya veo. Así que te vas a jugar a otra cosa."
        m 2euc "¿Se puede saber a qué juego?"
    elif mas_isMoniDis():
        m 6ekc "Oh... ¿te vas a ir a jugar a otro juego?"
        m 6dkc "¿A cuál...?"
    else:
        m 6ckc "..."

    $ _juego_elegido_texto = None
    $ _juego_match = None

    # Menú rápido opcional: escribir, recientes o catálogo por categorías
    if persistent._mas_juego_mostrar_selector and mas_isMoniUpset(higher=True):
        $ _recientes = persistent._mas_juegos_recientes if isinstance(persistent._mas_juegos_recientes, list) else []
        $ _eligiendo = True

        while _eligiendo:
            menu:
                "Escribir el nombre del juego":
                    $ _juego_elegido_texto = None
                    $ _eligiendo = False

                "Elegir de mis juegos recientes" if len(_recientes) > 0:
                    python:
                        _items_recientes = [
                            (mas_juego_especifico.escapar_texto_renpy(g), g, False, False)
                            for g in _recientes
                        ]
                        _final_recientes = [
                            ("Volver atrás", False, False, False, 20)
                        ]
                    show monika at t21
                    call screen mas_gen_scrollable_menu(_items_recientes, mas_ui.SCROLLABLE_MENU_LOW_AREA, mas_ui.SCROLLABLE_MENU_XALIGN, *_final_recientes)
                    show monika at t11
                    if _return:
                        $ _juego_elegido_texto = _return
                        $ _eligiendo = False

                "Explorar el catálogo por categorías":
                    python:
                        _items_cats = [
                            (cat_label, cat_id, False, False)
                            for cat_id, cat_label, _md in mas_juego_especifico.CATEGORIAS
                        ]
                        _final_cats = [
                            ("Volver atrás", False, False, False, 20)
                        ]
                    show monika at t21
                    call screen mas_gen_scrollable_menu(_items_cats, mas_ui.SCROLLABLE_MENU_TALL_AREA, mas_ui.SCROLLABLE_MENU_XALIGN, *_final_cats)
                    show monika at t11
                    if _return:
                        $ _cat_sel = _return
                        python:
                            _juegos_cat = mas_juego_especifico.obtener_juegos_de_categoria(_cat_sel)
                            _items_juegos = [
                                (mas_juego_especifico.escapar_texto_renpy(j["name"]), j["id"], False, False)
                                for j in _juegos_cat
                            ]
                            _final_juegos = [
                                ("Volver atrás", False, False, False, 20)
                            ]
                        show monika at t21
                        call screen mas_gen_scrollable_menu(_items_juegos, mas_ui.SCROLLABLE_MENU_TALL_AREA, mas_ui.SCROLLABLE_MENU_XALIGN, *_final_juegos)
                        show monika at t11
                        if _return:
                            $ _juego_match = mas_juego_especifico.obtener_juego_por_id(_return)
                            if _juego_match:
                                $ _juego_elegido_texto = _juego_match["name"]
                                $ _eligiendo = False

                "Mejor me quedo contigo":
                    if mas_isMoniNormal(higher=True):
                        m 1hub "¡Oh! ¿De verdad te quedas?"
                        m 1eka "Me haces muy feliz, [player]."
                    else:
                        m 2eka "Vale... gracias por quedarte."
                    return

    # Si no se eligió desde el selector, pedir texto con mas_input (bloqueando {}[])
    if _juego_elegido_texto is None:
        python:
            try:
                _juego_elegido_texto = mas_input(
                    "Introduce el nombre del juego:",
                    exclude="{}[]",
                    length=60
                ).strip()
            except Exception:
                _juego_elegido_texto = renpy.input("Introduce el nombre del juego:").strip()

    # Resolver coincidencia, nombre canónico y registrar historial
    python:
        _nombre_match = None
        if _juego_match is None and _juego_elegido_texto:
            _juego_match, _nombre_match = mas_juego_especifico.buscar_juego_con_nombre(_juego_elegido_texto)

        if _juego_match is not None:
            _nombre_canonico = _nombre_match if _nombre_match else _juego_match["name"]
            persistent._mas_ultimo_juego_jugado = _nombre_canonico
            persistent._mas_ultimo_juego_id = _juego_match["id"]
            persistent._mas_ultimo_juego_cat = _juego_match["category"]
        elif _juego_elegido_texto:
            _nombre_canonico = _juego_elegido_texto
            persistent._mas_ultimo_juego_jugado = _nombre_canonico
            persistent._mas_ultimo_juego_id = None
            persistent._mas_ultimo_juego_cat = None
        else:
            _nombre_canonico = u"tu juego"
            persistent._mas_ultimo_juego_jugado = u"tu juego"
            persistent._mas_ultimo_juego_id = None
            persistent._mas_ultimo_juego_cat = None

        _nombre_seguro = mas_juego_especifico.escapar_texto_renpy(_nombre_canonico)
        _veces_jugado = mas_juego_especifico.registrar_partida(_nombre_canonico, persistent) if _juego_elegido_texto else 0

    # --- REACCIÓN DE MONIKA SEGÚN AFECTO Y JUEGO ---
    if mas_isMoniNormal(higher=True):
        if _juego_match is not None:
            $ _lineas_despedida = mas_juego_especifico.obtener_dialogo_despedida(_juego_match, renpy.random)
            $ _idx = 0
            while _idx < len(_lineas_despedida):
                $ _exp_actual, _texto_actual = _lineas_despedida[_idx]
                $ renpy.show("monika " + _exp_actual)
                $ _idx += 1
                $ renpy.say(m, _texto_actual)
        elif _juego_elegido_texto:
            $ _rand_gen = renpy.random.randint(1, 3)
            if _rand_gen == 1:
                show monika 1eua
                $ renpy.say(m, u"Oh, no conozco mucho sobre " + _nombre_seguro + u", pero pásalo bien.")
            elif _rand_gen == 2:
                show monika 3eua
                $ renpy.say(m, u"¿" + _nombre_seguro + u"? Suena interesante, espero que sea divertido.")
            else:
                show monika 1hua
                m "Nunca he oído hablar de ese juego, pero confío en tu criterio, [player]."
        else:
            m 2euc "Oh, ¿no me lo vas a decir? Bueno, sea lo que sea, espero que te diviertas mucho."

        # Comentario extra de memoria si juega mucho al mismo título
        if _veces_jugado >= 3 and renpy.random.randint(1, 100) <= 40:
            show monika 3hub
            $ renpy.say(m, u"¡Otra vez " + _nombre_seguro + u"! Se nota muchísimo que es uno de tus favoritos, [player].")

    elif mas_isMoniUpset():
        if _juego_elegido_texto:
            show monika 2tsc
            $ renpy.say(m, u"Bueno... disfruta de " + _nombre_seguro + u".")
        else:
            m 2tsc "Entiendo. Disfruta de tu juego."
        return "quit"

    elif mas_isMoniDis():
        m 6ekc "Por favor...{w=0.5} no te olvides de volver conmigo."
        return "quit"

    else:
        m 6ckc "..."
        return "quit"

    # --- LÓGICA DE SEGUNDO PLANO (BRB) SEGÚN AJUSTES ---
    python:
        _modo_brb = persistent._mas_juego_brb_modo
        if _modo_brb == "ask":
            _preguntar_brb = True
        elif _modo_brb == "never":
            _preguntar_brb = False
        else:
            _preguntar_brb = (renpy.random.randint(1, 100) <= 50)

    if _preguntar_brb:
        m 1eud "Oye, estaba pensando una cosa..."
        m 3eka "¿Te importaría si me quedo en segundo plano mientras juegas?"
        m 3ekb "Me gustaría mucho acompañarte, aunque no pueda hablarte mientras estás en el otro juego."
        menu:
            "Claro, quédate":
                python:
                    import datetime
                    persistent._mas_juego_brb_inicio = datetime.datetime.now()
                m 1hub "¡Gracias! Me hace mucha ilusión poder estar aquí contigo aunque estés haciendo otra cosa."
                if mas_isMoniEnamored(higher=True):
                    m 1hua "¡Diviértete mucho, [player]! Aquí te espero~"
                else:
                    m 1hua "¡Diviértete mucho!"
                $ mas_idle_mailbox.send_idle_cb("idle_custom_juego_callback")
                return "idle"
            "Prefiero que no":
                m 1ekc "Entiendo. No te preocupes, no quiero gastar recursos de tu ordenador innecesariamente."
                m 1eua "Te estaré esperando aquí hasta que termines."
                m 1hua "¡Hasta luego, [player]!"
                return "quit"
    else:
        m 1eua "Te estaré esperando aquí hasta que termines."
        m 1hua "¡Hasta luego, [player]!"
        return "quit"


# ==============================================================================
# CALLBACK AL REGRESAR DEL SEGUNDO PLANO (BRB)
# ==============================================================================
label idle_custom_juego_callback:
    python:
        _nombre_raw = persistent._mas_ultimo_juego_jugado if persistent._mas_ultimo_juego_jugado else u"tu juego"
        _nombre_seguro = mas_juego_especifico.escapar_texto_renpy(_nombre_raw)
        _juego_id_ret = persistent._mas_ultimo_juego_id
        _cat_id_ret = persistent._mas_ultimo_juego_cat

        _minutos_jugados = mas_juego_especifico.calcular_minutos_brb(persistent._mas_juego_brb_inicio)
        persistent._mas_juego_brb_inicio = None
        _min_enteros = int(round(_minutos_jugados))

    if mas_isMoniNormal(higher=True):
        # Reacción según la duración real de la sesión
        if _minutos_jugados < 2.0:
            m 1wud "¡Anda! ¿Pero ya has vuelto?"
            show monika 2tsu
            $ renpy.say(m, u"¿Has durado tan poco en " + _nombre_seguro + u"? No me digas que te has enfadado y has quitado el juego nada más empezar...")
            m 1hua "Bueno, no pasa nada, yo encantada de tenerte aquí tan rápido."

        elif _minutos_jugados < 10.0:
            m 1eua "¡Hola de nuevo, [player]!"
            show monika 3eka
            $ renpy.say(m, u"Ha sido una partida bastante rápida a " + _nombre_seguro + u", ¿verdad?")
            m 1hub "Espero que al menos te haya servido para despejarte un poco."

        elif _minutos_jugados < 30.0:
            m 1hub "¡Bienvenido de vuelta, [player]!"
            show monika 1eua
            $ renpy.say(m, u"¿Qué tal te ha ido en " + _nombre_seguro + u"?")
            m 3eka "Espero que hayas conseguido ganar o avanzar lo que querías."

        elif _minutos_jugados < 60.0:
            show monika 1eua
            $ renpy.say(m, u"¡Hola! Veo que te has echado un buen rato con " + _nombre_seguro + u".")
            if _min_enteros >= 40:
                m 3eua "Casi una horita ya... espero que la hayas disfrutado un montón."
            else:
                m 3eua "Más de media hora seguida... espero que no se te haya hecho corta."
            m 1hua "Acuérdate de pestañear un poco y relajar la vista ahora que estás conmigo."

        elif _minutos_jugados < 120.0:
            show monika 1wud
            $ renpy.say(m, u"¡Vaya! Más de una hora jugando a " + _nombre_seguro + u"...")
            m 3tsu "Se nota que te has metido de lleno en la partida, ¿eh?"
            m 3eka "Estira un poco los brazos y la espalda, que estar tanto rato concentrado pasa factura."
            m 1hua "Me alegro mucho de que vuelvas a hacerme compañía."

        else:
            show monika 2wud
            $ renpy.say(m, u"¡Por fin apareces! Llevas horas enteras jugando a " + _nombre_seguro + u"...")
            m 2tsu "Empezaba a pensar que te habías olvidado de que seguía aquí esperando."
            m 3eka "Supongo que la sesión ha estado muy intensa. Ahora descansa un poco de la pantalla, bebe agua y pasa un rato tranquilo conmigo, ¿vale?"

        # Comentario adicional contextual según el juego o su categoría
        if _minutos_jugados >= 2.0 and (_juego_id_ret or _cat_id_ret):
            $ _lineas_ret = mas_juego_especifico.obtener_dialogo_retorno(_juego_id_ret, _cat_id_ret, _nombre_seguro, renpy.random)
            $ _idx_ret = 0
            while _idx_ret < len(_lineas_ret):
                $ _exp_r, _txt_r = _lineas_ret[_idx_ret]
                $ renpy.show("monika " + _exp_r)
                $ _idx_ret += 1
                $ renpy.say(m, _txt_r)

    elif mas_isMoniUpset():
        m 2tsc "¿Ya has terminado de jugar, [player]?"

    elif mas_isMoniDis():
        m 6ekd "Oh...{w=0.5} Has vuelto conmigo..."

    else:
        m 6ckc "..."

    return

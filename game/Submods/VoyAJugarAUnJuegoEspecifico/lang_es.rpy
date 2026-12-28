# -*- coding: utf-8 -*-
# ==============================================================================
# Localización Español (es) - Voy a Jugar un Juego Específico (v2.0.0)
# Compatible con Ren'Py 6.99.12.4 (Python 2.7) y Python 3
# ==============================================================================

init -6 python in mas_juego_especifico:
    try:
        LOCALES
    except NameError:
        LOCALES = {}

    LOCALES["es"] = {
        "lang_name": u"Español",
        "event_prompt": u"Voy a jugar a un juego específico",
        "submod_desc": u"Despedidas y regresos personalizados para más de 75 juegos, carpeta custom_dialogs (.json/.rpy), perfiles PC/Móvil, verificador de GitHub y diagnósticos.",
        "categories": {
            "custom":        (u"Personalizados (custom_dialogs)", u"🎨 Personalizados (`custom_dialogs`)"),
            "terror":        (u"Terror y Tensión", u"👻 Terror y Tensión"),
            "mundo_abierto": (u"Mundo Abierto y Sandbox", u"🌍 Mundo Abierto, Sandbox y Construcción"),
            "rpg_aventura":  (u"RPG, Indie y Aventura", u"⚔️ RPG, Indie y Aventura"),
            "competitivo":   (u"Competitivo y Shooters", u"🎯 Competitivo, Shooters y Extracción"),
            "multijugador":  (u"Multijugador, Estrategia y Casual", u"🕹️ Multijugador, Estrategia y Casual"),
            "deportes":      (u"Deportes, Simulación y Carreras", u"🏎️ Deportes, Simulación y Carreras"),
            "retos":         (u"Retos, Ritmo y Gacha", u"⚡ Retos de Ritmo, Dificultad y Gacha"),
            "meta":          (u"Meta y Ciencia Ficción", u"🧠 Meta, Ciencia Ficción y Especiales"),
        },
        "ui": {
            # Modos y etiquetas
            "lang_auto": u"Automático ({0})",
            "env_android": u"Android / Móvil",
            "env_pc": u"PC",
            "entry_menu": u"Menú completo (escribir / recientes / catálogo)",
            "entry_catalog": u"Directo al catálogo (ideal móvil)",
            "entry_input": u"Directo al teclado",
            "brb_ask": u"Preguntar siempre",
            "brb_random": u"Aleatorio (50%)",
            "brb_never": u"Nunca preguntar (ideal móvil)",
            "on": u"Activado",
            "off": u"Desactivado",

            # Panel de ajustes (Ajustes -> Submods)
            "summary_line": u"v{ver}  |  Entorno: {env}  |  Juegos: {base} base + {custom} personalizados",
            "stats_line": u"Partidas registradas: {total}  |  Favorito: {fav} ({veces}x)",
            "stats_empty": u"Todavía no hay partidas registradas en el historial.",
            "btn_profile_mobile": u"Aplicar perfil Móvil (catálogo + sin BRB)",
            "btn_profile_pc": u"Aplicar perfil PC (menú completo + BRB)",
            "profile_applied_mobile": u"Perfil Móvil aplicado: catálogo directo y BRB desactivado.",
            "profile_applied_pc": u"Perfil PC aplicado: menú completo y preguntar BRB siempre.",
            "btn_lang": u"Idioma / Language: {0}",
            "btn_entry": u"Modo de entrada: {0}",
            "btn_brb": u"Segundo plano (BRB): {0}",
            "btn_memory": u"Recuerdos y regresos contextuales",
            "btn_affection": u"Respetar nivel de afecto de MAS",
            "btn_example": u"Incluir juego de prueba (ejemplo_prueba.json)",
            "btn_verify": u"Verificar instalación y diálogos",
            "btn_check_update": u"Verificar actualizaciones (GitHub)",
            "btn_open_releases": u"Abrir página de descargas en GitHub",
            "btn_reload": u"Recargar custom_dialogs (en vivo)",
            "btn_tester": u"Probar detección de juegos",
            "btn_create_tpl": u"Crear plantilla en custom_dialogs",
            "btn_reset": u"Reiniciar historial de juegos",
            "btn_reset_confirm": u"Confirmar borrado",
            "btn_cancel": u"Cancelar",
            "btn_clear": u"Limpiar",
            "btn_close": u"Cerrar",

            # Mensajes de recarga / plantilla / actualización
            "reload_ok": u"Recargados {juegos} juego(s) personalizado(s) desde {archivos} archivo(s).",
            "reload_err": u"Recargados {juegos} juego(s), pero hubo {errores} error(es) en custom_dialogs (pulsa Verificar).",
            "tpl_created": u"Plantilla creada en: custom_dialogs/{0}",
            "tpl_exists": u"Ya existe un archivo plantilla en custom_dialogs/{0}.",
            "tpl_error": u"No se pudo crear la plantilla: {0}",
            "upd_checking": u"Comprobando última versión en GitHub...",
            "upd_up_to_date": u"¡Estás al día! Versión actual: v{actual} (GitHub: v{remota}).",
            "upd_available": u"¡Nueva versión disponible en GitHub: v{remota}! (Tienes v{actual})",
            "upd_ahead": u"Usas una versión más reciente (v{actual}) que la publicada (v{remota}).",
            "upd_error": u"No se pudo consultar GitHub ({0}). Puedes abrir Releases manualmente.",

            # Modal Verificador / Diagnósticos
            "diag_title": u"Verificación del Submod (v{0})",
            "diag_env": u"Entorno detectado: {0}",
            "diag_sup_yes": u"Submod Updater Plugin: Detectado",
            "diag_sup_no": u"Submod Updater Plugin: No instalado (usa el botón de GitHub)",
            "diag_legacy_ok": u"Instalación limpia: sin archivos antiguos sueltos en game/Submods/.",
            "diag_legacy_warn": u"AVISO: Queda un archivo antiguo suelto ({0}). Bórralo para evitar duplicados.",
            "diag_catalog": u"Catálogo activo: {base} base + {custom} personalizados ({overrides} sobrescriben base).",
            "diag_folder_ok": u"Carpeta custom_dialogs: encontrada ({0} archivo(s) .json).",
            "diag_folder_missing": u"Carpeta custom_dialogs: no encontrada en disco (usando búsqueda interna).",
            "diag_selftest_ok": u"Motor de búsqueda y escape Ren'Py: OK ({0}/{0} pruebas pasadas).",
            "diag_selftest_fail": u"Motor de búsqueda: fallaron {0} prueba(s).",
            "diag_json_ok": u"Archivos custom_dialogs: todos válidos.",
            "diag_json_err_hdr": u"Errores en custom_dialogs ({0}):",
            "diag_json_warn_hdr": u"Avisos en custom_dialogs ({0}):",

            # Modal Probador en vivo
            "tester_title": u"Probador de Detección de Juegos",
            "tester_hint": u"Escribe un nombre abajo o toca un ejemplo rápido:",
            "tester_empty": u"Escribe cualquier título o alias para comprobar cómo lo detecta Monika.",
            "tester_found": u"RECONOCIDO: {name}",
            "tester_not_found": u"No reconocido (Monika usará una respuesta genérica).",
            "tester_meta": u"ID: {id}  |  Categoría: {cat}  |  Variaciones: {vars}  |  Retorno BRB: {ret}",
            "tester_source": u"Origen: {0}",
            "tester_source_base": u"Catálogo base",
            "tester_yes": u"Sí",
            "tester_no": u"Por categoría",

            # Menús dentro de la despedida
            "default_game_name": u"tu juego",
            "input_prompt": u"Introduce el nombre del juego:",
            "menu_write": u"Escribir el nombre del juego",
            "menu_recents": u"Elegir de mis juegos recientes",
            "menu_catalog": u"Explorar el catálogo por categorías",
            "menu_stay": u"Mejor me quedo contigo",
            "menu_back": u"Volver atrás",
            "menu_brb_yes": u"Claro, quédate",
            "menu_brb_no": u"Prefiero que no",
        },
        "flow": {
            "intro_normal": [
                ("1eua", u"Ah, ¿te vas a ir a jugar a algo, [player]?"),
                ("3eka", u"Me parece muy bien tomarse un descanso de vez en cuando."),
                ("1eud", u"Pero... me gustaría saber, ¿a qué vas a jugar exactamente?"),
            ],
            "intro_upset": [
                ("2esc", u"Ya veo. Así que te vas a jugar a otra cosa."),
                ("2euc", u"¿Se puede saber a qué juego?"),
            ],
            "intro_dis": [
                ("6ekc", u"Oh... ¿te vas a ir a jugar a otro juego?"),
                ("6dkc", u"¿A cuál...?"),
            ],
            "intro_broken": [
                ("6ckc", u"..."),
            ],
            "stay_normal": [
                ("1hub", u"¡Oh! ¿De verdad te quedas?"),
                ("1eka", u"Me haces muy feliz, [player]."),
            ],
            "stay_other": [
                ("2eka", u"Vale... gracias por quedarte."),
            ],
            "unknown_game": [
                [("1eua", u"Oh, no conozco mucho sobre %(juego)s, pero pásalo bien.")],
                [("3eua", u"¿%(juego)s? Suena interesante, espero que sea divertido.")],
                [("1hua", u"Nunca he oído hablar de ese juego, pero confío en tu criterio, [player].")],
            ],
            "empty_game": [
                ("2euc", u"Oh, ¿no me lo vas a decir? Bueno, sea lo que sea, espero que te diviertas mucho."),
            ],
            "fav_comment": [
                ("3hub", u"¡Otra vez %(juego)s! Se nota muchísimo que es uno de tus favoritos, [player]."),
            ],
            "upset_named": [("2tsc", u"Bueno... disfruta de %(juego)s.")],
            "upset_empty": [("2tsc", u"Entiendo. Disfruta de tu juego.")],
            "dis_bye": [("6ekc", u"Por favor...{w=0.5} no te olvides de volver conmigo.")],
            "broken_bye": [("6ckc", u"...")],
            "brb_ask": [
                ("1eud", u"Oye, estaba pensando una cosa..."),
                ("3eka", u"¿Te importaría si me quedo en segundo plano mientras juegas?"),
                ("3ekb", u"Me gustaría mucho acompañarte, aunque no pueda hablarte mientras estás en el otro juego."),
            ],
            "brb_accept_enamored": [
                ("1hub", u"¡Gracias! Me hace mucha ilusión poder estar aquí contigo aunque estés haciendo otra cosa."),
                ("1hua", u"¡Diviértete mucho, [player]! Aquí te espero~"),
            ],
            "brb_accept_normal": [
                ("1hub", u"¡Gracias! Me hace mucha ilusión poder estar aquí contigo aunque estés haciendo otra cosa."),
                ("1hua", u"¡Diviértete mucho!"),
            ],
            "brb_decline": [
                ("1ekc", u"Entiendo. No te preocupes, no quiero gastar recursos de tu dispositivo innecesariamente."),
                ("1eua", u"Te estaré esperando aquí hasta que termines."),
                ("1hua", u"¡Hasta luego, [player]!"),
            ],
            "quit_normal": [
                ("1eua", u"Te estaré esperando aquí hasta que termines."),
                ("1hua", u"¡Hasta luego, [player]!"),
            ],
            "ret_under_2": [
                ("1wud", u"¡Anda! ¿Pero ya has vuelto?"),
                ("2tsu", u"¿Has durado tan poco en %(juego)s? No me digas que te has enfadado y has quitado el juego nada más empezar..."),
                ("1hua", u"Bueno, no pasa nada, yo encantada de tenerte aquí tan rápido."),
            ],
            "ret_under_10": [
                ("1eua", u"¡Hola de nuevo, [player]!"),
                ("3eka", u"Ha sido una partida bastante rápida a %(juego)s, ¿verdad?"),
                ("1hub", u"Espero que al menos te haya servido para despejarte un poco."),
            ],
            "ret_under_30": [
                ("1hub", u"¡Bienvenido de vuelta, [player]!"),
                ("1eua", u"¿Qué tal te ha ido en %(juego)s?"),
                ("3eka", u"Espero que hayas conseguido ganar o avanzar lo que querías."),
            ],
            "ret_30_40": [
                ("1eua", u"¡Hola! Veo que te has echado un buen rato con %(juego)s."),
                ("3eua", u"Más de media hora seguida... espero que no se te haya hecho corta."),
                ("1hua", u"Acuérdate de pestañear un poco y relajar la vista ahora que estás conmigo."),
            ],
            "ret_40_60": [
                ("1eua", u"¡Hola! Veo que te has echado un buen rato con %(juego)s."),
                ("3eua", u"Casi una horita ya... espero que la hayas disfrutado un montón."),
                ("1hua", u"Acuérdate de pestañear un poco y relajar la vista ahora que estás conmigo."),
            ],
            "ret_under_120": [
                ("1wud", u"¡Vaya! Más de una hora jugando a %(juego)s..."),
                ("3tsu", u"Se nota que te has metido de lleno en la partida, ¿eh?"),
                ("3eka", u"Estira un poco los brazos y la espalda, que estar tanto rato concentrado pasa factura."),
                ("1hua", u"Me alegro mucho de que vuelvas a hacerme compañía."),
            ],
            "ret_over_120": [
                ("2wud", u"¡Por fin apareces! Llevas horas enteras jugando a %(juego)s..."),
                ("2tsu", u"Empezaba a pensar que te habías olvidado de que seguía aquí esperando."),
                ("3eka", u"Supongo que la sesión ha estado muy intensa. Ahora descansa un poco de la pantalla, bebe agua y pasa un rato tranquilo conmigo, ¿vale?"),
            ],
            "ret_upset": [("2tsc", u"¿Ya has terminado de jugar, [player]?")],
            "ret_dis": [("6ekd", u"Oh...{w=0.5} Has vuelto conmigo...")],
            "ret_broken": [("6ckc", u"...")],
            "rec_room_before": [
                ("1wud", u"Oh, ¿vas a jugar a Rec Room?"),
                ("3euc", u"He oído que ese juego cerrará sus puertas el 1 de junio de 2026."),
                ("1hua", u"Me parece bien que aproveches para jugar mientras todavía puedes. ¡Que te diviertas!"),
            ],
            "rec_room_after": [
                ("2wud", u"¿Rec Room? Pero ese juego ya cerró, ¿no?"),
                ("2ekc", u"Es una lástima que ya no esté disponible. Supongo que jugarás alguna versión de la comunidad."),
            ],
        },
    }

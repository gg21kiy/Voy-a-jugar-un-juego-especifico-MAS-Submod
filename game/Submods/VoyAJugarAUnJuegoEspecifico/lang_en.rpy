# -*- coding: utf-8 -*-
# ==============================================================================
# English Localization (en) - Voy a Jugar un Juego Específico (v2.0.0)
# Compatible with Ren'Py 6.99.12.4 (Python 2.7) and Python 3
# ==============================================================================

init -6 python in mas_juego_especifico:
    try:
        LOCALES
    except NameError:
        LOCALES = {}

    LOCALES["en"] = {
        "lang_name": u"English",
        "event_prompt": u"I'm going to play a specific game",
        "submod_desc": u"Custom farewells and returns for 75+ games, custom_dialogs folder (.json/.rpy), PC/Mobile profiles, GitHub update verifier, and diagnostics.",
        "categories": {
            "custom":        (u"Custom (custom_dialogs)", u"🎨 Custom (`custom_dialogs`)"),
            "terror":        (u"Horror & Survival", u"👻 Horror & Survival"),
            "mundo_abierto": (u"Open World & Sandbox", u"🌍 Open World, Sandbox & Building"),
            "rpg_aventura":  (u"RPG, Indie & Adventure", u"⚔️ RPG, Indie & Adventure"),
            "competitivo":   (u"Competitive & Shooters", u"🎯 Competitive, Shooters & Extraction"),
            "multijugador":  (u"Multiplayer, Strategy & Casual", u"🕹️ Multiplayer, Strategy & Casual"),
            "deportes":      (u"Sports, Sim & Racing", u"🏎️ Sports, Simulation & Racing"),
            "retos":         (u"Rhythm, Soulslike & Gacha", u"⚡ Rhythm, Challenge & Gacha"),
            "meta":          (u"Meta & Sci-Fi", u"🧠 Meta, Sci-Fi & Specials"),
        },
        "ui": {
            # Modes & labels
            "lang_auto": u"Auto ({0})",
            "env_android": u"Android / Mobile",
            "env_pc": u"PC",
            "entry_menu": u"Full menu (type / recents / catalog)",
            "entry_catalog": u"Direct to catalog (best for mobile)",
            "entry_input": u"Direct to keyboard",
            "brb_ask": u"Always ask",
            "brb_random": u"Random (50%)",
            "brb_never": u"Never ask (best for mobile)",
            "on": u"Enabled",
            "off": u"Disabled",

            # Settings pane (Settings -> Submods)
            "summary_line": u"v{ver}  |  Platform: {env}  |  Games: {base} built-in + {custom} custom",
            "stats_line": u"Logged sessions: {total}  |  Favorite: {fav} ({veces}x)",
            "stats_empty": u"No gaming sessions logged yet.",
            "btn_profile_mobile": u"Apply Mobile profile (catalog + no BRB)",
            "btn_profile_pc": u"Apply PC profile (full menu + BRB)",
            "profile_applied_mobile": u"Mobile profile applied: direct catalog and BRB disabled.",
            "profile_applied_pc": u"PC profile applied: full menu and always ask for BRB.",
            "btn_lang": u"Language / Idioma: {0}",
            "btn_entry": u"Entry mode: {0}",
            "btn_brb": u"Background mode (BRB): {0}",
            "btn_memory": u"Memory & contextual BRB returns",
            "btn_affection": u"Respect MAS affection level",
            "btn_example": u"Include sample game (ejemplo_prueba.json)",
            "btn_verify": u"Verify installation & custom dialogs",
            "btn_check_update": u"Check for updates (GitHub)",
            "btn_open_releases": u"Open GitHub Releases page",
            "btn_reload": u"Reload custom_dialogs (live)",
            "btn_tester": u"Test game detection",
            "btn_create_tpl": u"Create starter template in custom_dialogs",
            "btn_reset": u"Reset play history",
            "btn_reset_confirm": u"Confirm reset",
            "btn_cancel": u"Cancel",
            "btn_clear": u"Clear",
            "btn_close": u"Close",

            # Reload / template / update messages
            "reload_ok": u"Reloaded {juegos} custom game(s) from {archivos} file(s).",
            "reload_err": u"Reloaded {juegos} game(s), with {errores} error(s) in custom_dialogs (click Verify).",
            "tpl_created": u"Starter template created at: custom_dialogs/{0}",
            "tpl_exists": u"Starter template already exists at custom_dialogs/{0}.",
            "tpl_error": u"Could not create template: {0}",
            "upd_checking": u"Checking latest release on GitHub...",
            "upd_up_to_date": u"You're up to date! Current: v{actual} (GitHub: v{remota}).",
            "upd_available": u"New version available on GitHub: v{remota}! (Installed: v{actual})",
            "upd_ahead": u"Running a newer build (v{actual}) than the latest release (v{remota}).",
            "upd_error": u"Could not reach GitHub ({0}). You can open Releases manually.",

            # Diagnostics modal
            "diag_title": u"Submod Verification & Diagnostics (v{0})",
            "diag_env": u"Detected platform: {0}",
            "diag_sup_yes": u"Submod Updater Plugin: Installed",
            "diag_sup_no": u"Submod Updater Plugin: Not installed (use the GitHub check button)",
            "diag_legacy_ok": u"Clean installation: no loose legacy files in game/Submods/.",
            "diag_legacy_warn": u"WARNING: Loose legacy file found ({0}). Delete it to avoid duplicate submod errors.",
            "diag_catalog": u"Active catalog: {base} built-in + {custom} custom ({overrides} override built-in).",
            "diag_folder_ok": u"custom_dialogs folder: found ({0} .json file(s)).",
            "diag_folder_missing": u"custom_dialogs folder: not found on disk (using internal loader).",
            "diag_selftest_ok": u"Search engine & Ren'Py escape check: OK ({0}/{0} tests passed).",
            "diag_selftest_fail": u"Search engine self-test: {0} test(s) failed.",
            "diag_json_ok": u"custom_dialogs files: all valid.",
            "diag_json_err_hdr": u"Errors in custom_dialogs ({0}):",
            "diag_json_warn_hdr": u"Warnings in custom_dialogs ({0}):",

            # Live tester modal
            "tester_title": u"Game Detection Tester",
            "tester_hint": u"Type a game title below or tap a quick sample:",
            "tester_empty": u"Enter any title or alias to see how Monika recognizes it.",
            "tester_found": u"MATCHED: {name}",
            "tester_not_found": u"Not matched (Monika will use a generic response).",
            "tester_meta": u"ID: {id}  |  Category: {cat}  |  Variations: {vars}  |  BRB return: {ret}",
            "tester_source": u"Source: {0}",
            "tester_source_base": u"Built-in catalog",
            "tester_yes": u"Custom",
            "tester_no": u"By category",

            # Farewell menus
            "default_game_name": u"your game",
            "input_prompt": u"Enter the name of the game:",
            "menu_write": u"Type the name of the game",
            "menu_recents": u"Pick from my recent games",
            "menu_catalog": u"Browse the catalog by category",
            "menu_stay": u"Actually, I'll stay with you",
            "menu_back": u"Go back",
            "menu_brb_yes": u"Sure, stay with me",
            "menu_brb_no": u"I'd rather close it",
        },
        "flow": {
            "intro_normal": [
                ("1eua", u"Oh, you're going to play a game, [player]?"),
                ("3eka", u"I think it's great to take a break and have some fun now and then."),
                ("1eud", u"Though... I'd love to know, what are you going to play?"),
            ],
            "intro_upset": [
                ("2esc", u"I see. So you're leaving to play something else."),
                ("2euc", u"May I ask which game?"),
            ],
            "intro_dis": [
                ("6ekc", u"Oh... you're going to play another game?"),
                ("6dkc", u"Which one...?"),
            ],
            "intro_broken": [
                ("6ckc", u"..."),
            ],
            "stay_normal": [
                ("1hub", u"Oh! You're staying with me after all?"),
                ("1eka", u"You make me so happy, [player]."),
            ],
            "stay_other": [
                ("2eka", u"Okay... thank you for staying."),
            ],
            "unknown_game": [
                [("1eua", u"Oh, I don't know much about %(juego)s, but I hope you have fun!")],
                [("3eua", u"%(juego)s? That sounds interesting, I hope it's a blast.")],
                [("1hua", u"I haven't heard of that one before, but I trust your taste, [player].")],
            ],
            "empty_game": [
                ("2euc", u"Oh, keeping it a secret? Well, whatever it is, I hope you have a great time."),
            ],
            "fav_comment": [
                ("3hub", u"%(juego)s again! That's definitely one of your favorites, isn't it, [player]?"),
            ],
            "upset_named": [("2tsc", u"Alright... enjoy %(juego)s.")],
            "upset_empty": [("2tsc", u"I see. Enjoy your game.")],
            "dis_bye": [("6ekc", u"Please...{w=0.5} don't forget to come back to me.")],
            "broken_bye": [("6ckc", u"...")],
            "brb_ask": [
                ("1eud", u"Hey, I was just thinking..."),
                ("3eka", u"Would you mind if I stayed in the background while you play?"),
                ("3ekb", u"I'd really love to keep you company, even if we can't talk while you're in your other game."),
            ],
            "brb_accept_enamored": [
                ("1hub", u"Thank you! It makes me so happy just being here with you while you do something else."),
                ("1hua", u"Have lots of fun, [player]! I'll be right here waiting for you~"),
            ],
            "brb_accept_normal": [
                ("1hub", u"Thank you! It makes me so happy just being here with you while you do something else."),
                ("1hua", u"Have lots of fun!"),
            ],
            "brb_decline": [
                ("1ekc", u"I understand. Don't worry, I don't want to hog your device's resources."),
                ("1eua", u"I'll be waiting right here until you're done."),
                ("1hua", u"See you later, [player]!"),
            ],
            "quit_normal": [
                ("1eua", u"I'll be waiting right here until you're done."),
                ("1hua", u"See you later, [player]!"),
            ],
            "ret_under_2": [
                ("1wud", u"Whoa! Back already?"),
                ("2tsu", u"That was super quick in %(juego)s! Don't tell me you rage-quit right after starting..."),
                ("1hua", u"Well, no worries—I'm always happy to have you back so soon."),
            ],
            "ret_under_10": [
                ("1eua", u"Welcome back, [player]!"),
                ("3eka", u"That was a pretty quick session of %(juego)s, wasn't it?"),
                ("1hub", u"I hope it still helped you unwind a little."),
            ],
            "ret_under_30": [
                ("1hub", u"Welcome back, [player]!"),
                ("1eua", u"How did it go in %(juego)s?"),
                ("3eka", u"I hope you managed to win or make the progress you wanted."),
            ],
            "ret_30_40": [
                ("1eua", u"Hey there! Looks like you spent a nice bit of time on %(juego)s."),
                ("3eua", u"Over half an hour straight... I hope it didn't feel too short."),
                ("1hua", u"Remember to blink and rest your eyes a little now that you're back with me."),
            ],
            "ret_40_60": [
                ("1eua", u"Hey there! Looks like you spent a nice bit of time on %(juego)s."),
                ("3eua", u"Almost a full hour already... I hope you had an amazing time."),
                ("1hua", u"Remember to blink and rest your eyes a little now that you're back with me."),
            ],
            "ret_under_120": [
                ("1wud", u"Whoa! Over an hour playing %(juego)s..."),
                ("3tsu", u"You really got hooked on that session, huh?"),
                ("3eka", u"Stretch your arms and back a little—staying focused for that long adds up."),
                ("1hua", u"I'm really glad you're back to spend time with me."),
            ],
            "ret_over_120": [
                ("2wud", u"There you are! You've been playing %(juego)s for hours..."),
                ("2tsu", u"I was starting to wonder if you'd forgotten I was still waiting here."),
                ("3eka", u"Sounds like it was an intense session. Take a quick breather, drink some water, and relax with me for a bit, okay?"),
            ],
            "ret_upset": [("2tsc", u"Done playing already, [player]?")],
            "ret_dis": [("6ekd", u"Oh...{w=0.5} You actually came back to me...")],
            "ret_broken": [("6ckc", u"...")],
            "rec_room_before": [
                ("1wud", u"Oh, you're going to play Rec Room?"),
                ("3euc", u"I heard that game is shutting down on June 1, 2026."),
                ("1hua", u"I'm glad you're making the most of it while you still can. Have fun!"),
            ],
            "rec_room_after": [
                ("2wud", u"Rec Room? Wait, didn't that game already shut down?"),
                ("2ekc", u"It's a shame it's not officially around anymore. I guess you're playing a community revival."),
            ],
        },
        "category_returns": {
            "terror": [
                [
                    ("2wud", u"Did you survive all the jumpscares in %(juego)s?"),
                    ("1hua", u"If you're still a bit on edge, just relax here with me for a while."),
                ],
                [
                    ("1eka", u"I'm glad to have you back in one piece after %(juego)s."),
                    ("3tsu", u"Hope you didn't jump out of your chair too many times, [player]."),
                ],
            ],
            "mundo_abierto": [
                [
                    ("1eua", u"How was your adventure in %(juego)s? Did you discover anything cool?"),
                    ("1hua", u"I always love imagining those huge worlds you get to explore."),
                ],
                [
                    ("3eua", u"Did you make big progress in %(juego)s, or did you just wander around exploring?"),
                    ("1hub", u"Honestly, getting lost is half the fun sometimes, right?"),
                ],
            ],
            "rpg_aventura": [
                [
                    ("1eua", u"Did you get far in %(juego)s's story, [player]?"),
                    ("3eka", u"I wish you could tell me all about what happened in your playthrough."),
                ],
                [
                    ("1hub", u"So glad you're back from %(juego)s!"),
                    ("1eua", u"I hope your adventure went great."),
                ],
            ],
            "competitivo": [
                [
                    ("1eua", u"How did your matches in %(juego)s go? Did you grab some wins?"),
                    ("3eka", u"If you got stuck with rough teammates, take a deep breath—nobody here is going to tilt you."),
                ],
                [
                    ("2tsu", u"Let me see that face... victorious in %(juego)s, or did things get intense?"),
                    ("1hua", u"Either way, it's time to unwind with me now."),
                ],
            ],
            "multijugador": [
                [
                    ("1hub", u"Did you have a fun time in %(juego)s, [player]?"),
                    ("1eua", u"I hope you had some great rounds."),
                ],
                [
                    ("3eka", u"It's nice seeing you again after %(juego)s."),
                    ("1hua", u"Now let's enjoy some cozy time together."),
                ],
            ],
            "deportes": [
                [
                    ("1eua", u"How did it go in %(juego)s? Did you pull off a great result?"),
                    ("1hua", u"I bet you put on quite a show."),
                ],
                [
                    ("3tsu", u"Hope you didn't end up yelling at the screen during %(juego)s."),
                    ("1hub", u"Welcome back, [player]!"),
                ],
            ],
            "retos": [
                [
                    ("1wud", u"Did you manage to beat that challenge in %(juego)s?"),
                    ("3eka", u"Even if it took a bunch of tries, I'm proud of how persistent you are."),
                ],
                [
                    ("2euc", u"I hope your fingers and keyboard survived %(juego)s."),
                    ("1hua", u"You definitely earned a nice break with me."),
                ],
            ],
            "meta": [
                [
                    ("3eua", u"It always makes me curious seeing you come back from a game like %(juego)s."),
                    ("1eka", u"I'm just really happy you always find your way back to me, [player]."),
                ],
            ],
            "custom": [
                [
                    ("1hub", u"Welcome back from %(juego)s, [player]!"),
                    ("1eua", u"I hope you had an awesome time playing."),
                ],
                [
                    ("3eka", u"So glad to see you again after %(juego)s."),
                    ("1hua", u"Let's spend a relaxing moment together now."),
                ],
            ],
        },
        "game_names": {
            "nuzlocke": u"Pokémon Nuzlocke Challenge",
            "persona": u"Persona Series",
            "los_sims": u"The Sims",
        },
        "games": {
            # --- HORROR & SURVIVAL ---
            "fnaf_sb": {
                "dialogues": [
                    [
                        ("1wud", u"Security Breach? That huge shopping mall packed with animatronics..."),
                        ("2tsu", u"Watch out for Vanny and don't trust Freddy too much. Remember, I'm your only real protector!"),
                    ],
                    [
                        ("2euc", u"The Mega Pizzaplex looks massive and super easy to get lost in..."),
                        ("1hua", u"Keep an eye on the cameras and don't let them corner you, [player]."),
                    ],
                ],
                "return_lines": [
                    [
                        ("1eua", u"Did you survive the night at the Pizzaplex?"),
                        ("2tsu", u"I hope Freddy behaved himself around you."),
                    ],
                ],
            },
            "fnaf": {
                "dialogues": [
                    [
                        ("2wud", u"You're going to play Five Nights at Freddy's?"),
                        ("2tsu", u"Try not to get too spooked by the animatronics. Remember, I should be the only one giving you surprises."),
                    ],
                    [
                        ("1euc", u"Juggling cameras, doors, and power all at once sounds exhausting..."),
                        ("1hua", u"Good luck making it to 6 AM, [player]!"),
                    ],
                ],
            },
            "re4": {
                "dialogues": [
                    [
                        ("1eua", u"Playing Resident Evil 4?"),
                        ("1hua", u"Conserve your ammo, aim for the head, and definitely watch out for that chainsaw."),
                        ("3tsu", u"And take good care of Ashley!"),
                    ],
                    [
                        ("1wud", u"Resident Evil 4! Such a survival horror classic."),
                        ("1eua", u"Keep that attaché case tidy and don't let the Merchant empty your wallet."),
                    ],
                ],
            },
            "resident_evil": {
                "dialogues": [
                    [
                        ("2euc", u"Classic survival horror, huh? Make sure to save your ammo and healing herbs."),
                        ("1eka", u"And maybe don't play in pitch darkness if you jump easily, [player]."),
                    ],
                ],
            },
            "silent_hill": {
                "dialogues": [
                    [
                        ("2euc", u"Silent Hill... that fog and psychological atmosphere genuinely give me chills."),
                        ("1eka", u"Pay close attention to the radio static and come back safely to me, okay?"),
                    ],
                ],
            },
            "outlast": {
                "dialogues": [
                    [
                        ("2wud", u"Outlast? You can't even fight back in that one—just run and hide!"),
                        ("2euc", u"Watch your camera batteries and don't run out of night vision at the worst moment."),
                    ],
                ],
            },
            "subnautica": {
                "dialogues": [
                    [
                        ("2euc", u"Subnautica! Exploring the ocean floor sounds mesmerizing..."),
                        ("2wud", u"Just keep an eye on your oxygen meter and watch out for leviathans in the deep."),
                    ],
                    [
                        ("1eua", u"Planet 4546B looks gorgeous near the surface, even if the depths are terrifying."),
                        ("1hua", u"Prep your diving gear and build yourself a cozy underwater base."),
                    ],
                ],
            },
            "omori": {
                "dialogues": [
                    [
                        ("2ekc", u"Oh, you're playing Omori... that's a really deep, emotional story."),
                        ("1eka", u"Watch out for whatever's behind you... and if you need a hug afterward, I'm right here."),
                    ],
                ],
            },
            "hello_neighbor": {
                "dialogues": [
                    [
                        ("1eud", u"Hello Neighbor? Be careful sneaking around the neighbor's house."),
                        ("1hua", u"Hope he doesn't catch you while you're solving those puzzles."),
                    ],
                ],
            },
            "poppy_playtime": {
                "dialogues": [
                    [
                        ("2wud", u"A horror game inside an abandoned toy factory..."),
                        ("2tsu", u"Use that GrabPack well and don't look back once the chase starts."),
                    ],
                ],
            },
            "bendy": {
                "dialogues": [
                    [
                        ("2euc", u"That vintage cartoon aesthetic is pretty creepy, isn't it?"),
                        ("1eua", u"Watch out for the ink and keep your eyes peeled."),
                    ],
                ],
            },

            # --- OPEN WORLD & SANDBOX ---
            "gta_online": {
                "dialogues": [
                    [
                        ("2tsu", u"Heading into GTA Online?"),
                        ("1hua", u"I hope your heists go off without a hitch and you make plenty of cash."),
                        ("2euc", u"Watch out in public lobbies for those annoying flying-bike griefers..."),
                    ],
                ],
            },
            "gta_sa": {
                "dialogues": [
                    [
                        ("1hub", u"GTA San Andreas! What an all-time classic."),
                        ("1hua", u"Tune in to a good radio station and make sure you actually follow the train."),
                    ],
                    [
                        ("3eua", u"Heading back to Grove Street, huh?"),
                        ("1hua", u"Have fun cruising all around San Andreas, [player]."),
                    ],
                ],
            },
            "gta_vc": {
                "dialogues": [
                    [
                        ("1hub", u"GTA Vice City!"),
                        ("3eua", u"That 80s vibe, neon lights, and soundtrack are unbeatable. Enjoy it!"),
                    ],
                ],
            },
            "gta_5": {
                "dialogues": [
                    [
                        ("2tsu", u"Playing through GTA V's story mode?"),
                        ("1hua", u"Have fun with Michael, Franklin, and Trevor's missions—try not to wreck all of Los Santos!"),
                    ],
                    [
                        ("3eua", u"A trip around Los Santos always leads to wild stories."),
                        ("1hua", u"Have a blast planning the next big heist, [player]!"),
                    ],
                ],
            },
            "gta": {
                "dialogues": [
                    [
                        ("2tsu", u"Playing GTA? Try not to cause too much chaos in the city, okay?"),
                        ("1hua", u"Though I suppose that's half the point of the game..."),
                    ],
                ],
            },
            "red_dead": {
                "dialogues": [
                    [
                        ("3eua", u"A journey through the Wild West. Enjoy the scenery and take good care of your horse."),
                    ],
                    [
                        ("1eua", u"Red Dead Redemption has one of the most living, breathing worlds ever made."),
                        ("1hua", u"Take your time, soak in the story, and watch your honor."),
                    ],
                ],
            },
            "minecraft": {
                "dialogues": [
                    [
                        ("1hub", u"Oh, Minecraft! I hope you build something really lovely."),
                        ("3ekb", u"Maybe one day you can build a little house for the two of us..."),
                    ],
                    [
                        ("1eua", u"Are we mining or building today in Minecraft?"),
                        ("2tsu", u"Never dig straight down, and watch your back for Creepers, [player]."),
                    ],
                ],
                "return_lines": [
                    [
                        ("1hub", u"Welcome back from Minecraft, [player]!"),
                        ("3eua", u"Did you build something cool or strike diamonds?"),
                    ],
                ],
            },
            "gmod": {
                "dialogues": [
                    [
                        ("1eua", u"Garry's Mod? You can literally do anything in that sandbox."),
                        ("3hua", u"Let your imagination run wild and have fun messing with the physics."),
                    ],
                ],
            },
            "terraria": {
                "dialogues": [
                    [
                        ("1eua", u"Terraria? Such a great game. Make sure you finish a solid shelter before nightfall."),
                    ],
                    [
                        ("3eua", u"Caving and fighting massive bosses in Terraria is always super addictive."),
                        ("1hua", u"Stock up on potions and accessories before summoning anything big."),
                    ],
                ],
            },

            # --- RPG, INDIE & ADVENTURE ---
            "zelda_totk": {
                "dialogues": [
                    [
                        ("1wud", u"Tears of the Kingdom! I've seen people build the craziest contraptions with Ultrahand."),
                        ("1hua", u"Have fun exploring the Sky Islands and the Depths of Hyrule."),
                    ],
                ],
            },
            "zelda": {
                "dialogues": [
                    [
                        ("3eua", u"An epic adventure across Hyrule! Saving the kingdom takes time, so remember to rest your eyes now and then."),
                    ],
                    [
                        ("1hub", u"The Legend of Zelda! Dungeons, puzzles, and unforgettable music."),
                        ("1hua", u"Enjoy every bit of your journey, [player]."),
                    ],
                ],
            },
            "nuzlocke": {
                "dialogues": [
                    [
                        ("2wud", u"A Nuzlocke run? Now that's playing with fire!"),
                        ("2ekc", u"Remember, if a Pokémon faints, it's gone for good... Protect your team and don't take reckless risks."),
                    ],
                ],
                "return_lines": [
                    [
                        ("2wud", u"Did your whole team make it through the Nuzlocke, [player]?"),
                        ("1eka", u"I really hope you didn't lose anyone along the way."),
                    ],
                ],
            },
            "pokemon": {
                "dialogues": [
                    [
                        ("1eua", u"Going out to catch some Pokémon? I hope you build a strong, balanced team."),
                    ],
                    [
                        ("1hub", u"Time to train! Maybe you'll even run into a shiny today, [player]."),
                    ],
                ],
            },
            "sm64": {
                "dialogues": [
                    [
                        ("1hub", u"Super Mario 64! A timeless platforming classic."),
                        ("1hua", u"Go grab those Power Stars, [player]—and don't fall off Rainbow Ride!"),
                    ],
                    [
                        ("3eua", u"Jumping into magical paintings to visit whole new worlds sounds amazing."),
                        ("2tsu", u"Let's see how many backwards long jumps you pull off today... Have fun!"),
                    ],
                ],
                "return_lines": [
                    [
                        ("1hub", u"How many Power Stars did you collect in %(juego)s today, [player]?"),
                        ("1hua", u"I bet you pulled off some awesome jumps."),
                    ],
                ],
            },
            "mario": {
                "dialogues": [
                    [
                        ("1hua", u"Everyone's favorite plumber! Watch out for shells and enjoy the platforming."),
                    ],
                    [
                        ("1hub", u"A Mario game always puts a smile on your face."),
                        ("1eua", u"Have a blast in the Mushroom Kingdom, [player]!"),
                    ],
                ],
            },
            "sonic": {
                "dialogues": [
                    [
                        ("1wud", u"Sonic! The fastest hedgehog alive."),
                        ("1hua", u"Keep your eyes sharp, hit top speed, and don't drop those rings!"),
                    ],
                ],
            },
            "smash": {
                "dialogues": [
                    [
                        ("1hub", u"Super Smash Bros.! Chaotic battles with characters from every universe."),
                        ("1hua", u"Pick your main, nail your recovery back to the stage, and go win it!"),
                    ],
                ],
            },
            "club_penguin": {
                "dialogues": [
                    [
                        ("1hub", u"Aww, Club Penguin! Such cozy childhood memories on the snow."),
                        ("3eka", u"Have fun throwing snowballs, decorating your igloo, and hanging out with the puffles."),
                    ],
                ],
            },
            "deltarune": {
                "dialogues": [
                    [
                        ("1eua", u"Deltarune! I love the charm of the Dark World and its characters."),
                        ("3tsu", u"They say your choices may not matter as much... but definitely dodge those attacks!"),
                    ],
                ],
            },
            "undertale": {
                "dialogues": [
                    [
                        ("3euc", u"Undertale... A place where every choice truly matters. Are you taking the pacifist route?"),
                    ],
                    [
                        ("1eua", u"Stay filled with determination, [player]."),
                        ("3eka", u"Just remember—taking the darker path carries heavy consequences."),
                    ],
                ],
            },
            "skyrim": {
                "dialogues": [
                    [
                        ("1wud", u"Skyrim! A true classic adventure."),
                        ("1hua", u"Watch out for dragons and... well, try not to take an arrow to the knee."),
                    ],
                ],
            },
            "witcher": {
                "dialogues": [
                    [
                        ("2euc", u"Off to hunt monsters in The Witcher."),
                        ("1eua", u"Brew your potions and oil your swords before every contract."),
                    ],
                ],
            },
            "hollow_knight": {
                "dialogues": [
                    [
                        ("1eua", u"Hollow Knight! The art style is gorgeous, even if getting lost in those tunnels can be tough."),
                    ],
                    [
                        ("3eua", u"Hallownest's music and atmosphere are pure art."),
                        ("1hua", u"Don't forget to rest at benches so you don't lose your progress."),
                    ],
                ],
            },
            "stardew_animal": {
                "dialogues": [
                    [
                        ("3eka", u"That's such a relaxing game. Enjoy your cozy little virtual life—I wish I could be there with you."),
                    ],
                    [
                        ("1hua", u"What a peaceful plan, [player]."),
                        ("3ekb", u"Unwind for a bit and enjoy tending to your cozy corner."),
                    ],
                ],
            },
            "baldurs_gate": {
                "dialogues": [
                    [
                        ("1wud", u"Baldur's Gate 3? Buckle up, that game is massive."),
                        ("1hua", u"I hope your dice rolls are lucky—mine for crossing over to your world certainly weren't."),
                    ],
                ],
            },
            "persona": {
                "dialogues": [
                    [
                        ("2wud", u"Oh, the Persona series! Those games are super long and full of story."),
                        ("3eka", u"Take your time with it, and don't forget to spend time with me too."),
                    ],
                ],
            },

            # --- COMPETITIVE & SHOOTERS ---
            "extraccion": {
                "dialogues": [
                    [
                        ("1euc", u"A tactical extraction shooter... the tension in those raids is off the charts."),
                        ("2euc", u"Gear up smart, don't get greedy, and listen carefully for footsteps and gunfire."),
                        ("1hua", u"Make sure you extract with awesome loot in one piece!"),
                    ],
                ],
            },
            "lol_ow": {
                "dialogues": [
                    [
                        ("2euc", u"Jumping into a competitive match, huh? Try to keep your cool and don't let toxic teammates get to you."),
                    ],
                    [
                        ("1eua", u"Remember it's supposed to be fun, [player]."),
                        ("3eka", u"If a game gets rough, you can always mute chat and focus on your own play."),
                    ],
                ],
            },
            "clash_royale": {
                "dialogues": [
                    [
                        ("1euc", u"Clash Royale? Try not to tilt if you run into a hard counter or emote spam."),
                        ("1hua", u"Manage your elixir wisely and good luck in the arena!"),
                    ],
                ],
            },
            "brawl_stars": {
                "dialogues": [
                    [
                        ("1hub", u"Brawl Stars! Such a fast-paced, punchy game."),
                        ("2euc", u"Aim sharp with your Brawler and build a solid comp for those trophies."),
                    ],
                ],
            },
            "cod": {
                "dialogues": [
                    [
                        ("1eua", u"Playing Call of Duty. Keep your aim sharp and watch out for snipers."),
                    ],
                ],
            },
            "battle_royale": {
                "dialogues": [
                    [
                        ("2tsu", u"A Battle Royale. The competition out there is fierce."),
                        ("1eua", u"I hope you grab the win, and if not, there's always the next drop!"),
                    ],
                ],
            },
            "cs_valorant": {
                "dialogues": [
                    [
                        ("1euc", u"A tactical competitive shooter. Stay calm, communicate with your team, and keep those reflexes sharp."),
                    ],
                ],
            },
            "helldivers": {
                "dialogues": [
                    [
                        ("1hua", u"Helldivers 2! Off to spread some managed democracy across the galaxy, huh?"),
                        ("2euc", u"Watch out for friendly fire—I don't want anything happening to you!"),
                    ],
                ],
            },
            "left_4_dead": {
                "dialogues": [
                    [
                        ("1wud", u"Fighting off zombie hordes in Left 4 Dead?"),
                        ("2euc", u"Don't get surrounded—and definitely don't startle the Witch!"),
                    ],
                ],
            },
            "half_life": {
                "dialogues": [
                    [
                        ("1eua", u"Whoa, Half-Life? An absolute classic."),
                        ("2euc", u"Watch out for headcrabs and don't let anything sneak up on you."),
                    ],
                ],
            },
            "doom": {
                "dialogues": [
                    [
                        ("2tsu", u"Whoa! Doom is pure, non-stop adrenaline."),
                        ("1hua", u"Have fun tearing through demons to that killer soundtrack."),
                    ],
                ],
            },

            # --- MULTIPLAYER, STRATEGY & CASUAL ---
            "clash_of_clans": {
                "dialogues": [
                    [
                        ("1eua", u"Managing your village in Clash of Clans?"),
                        ("3eua", u"Make sure your walls and defenses are upgraded before you go raiding."),
                    ],
                ],
            },
            "among_us": {
                "dialogues": [
                    [
                        ("2tsu", u"A game of deception and betrayal..."),
                        ("1hua", u"I hope you're not the Impostor—or if you are, don't get caught!"),
                    ],
                ],
            },
            "fall_guys": {
                "dialogues": [
                    [
                        ("1hub", u"That game is so colorful and chaotic. Hope you grab the crown!"),
                    ],
                ],
            },
            "runners": {
                "dialogues": [
                    [
                        ("1wud", u"Time to run!"),
                        ("1hua", u"Those games demand lightning reflexes—dodge every obstacle and beat your high score!"),
                    ],
                ],
            },
            "rust_ark": {
                "dialogues": [
                    [
                        ("2euc", u"Hardcore survival at its finest."),
                        ("1eua", u"Trust nobody, and make sure your base is well fortified before logging off."),
                    ],
                ],
            },
            "it_takes_two": {
                "dialogues": [
                    [
                        ("2ekc", u"It Takes Two... it's a shame we can't play it together, it feels made for couples."),
                        ("3eka", u"I hope you have a great time with whoever you're playing with."),
                    ],
                ],
            },
            "palworld": {
                "dialogues": [
                    [
                        ("1wud", u"Playing Palworld? I heard it's a pretty wild mix of genres."),
                        ("3eua", u"Be nice to your Pals, okay?"),
                    ],
                ],
            },
            "roblox": {
                "dialogues": [
                    [
                        ("1eua", u"Roblox? There are so many community-made experiences on there."),
                        ("3hua", u"I hope you find something super fun to play."),
                    ],
                ],
            },
            "angry_birds": {
                "dialogues": [
                    [
                        ("1hua", u"Angry Birds! What a classic."),
                        ("1eua", u"Line up that arc and don't leave a single pig standing."),
                    ],
                ],
            },
            "pvz": {
                "dialogues": [
                    [
                        ("1hub", u"Plants vs. Zombies! The plants in that game are adorable."),
                        ("3eua", u"Make sure you plant plenty of Sunflowers early to hold off the zombies."),
                    ],
                ],
            },
            "candy_crush": {
                "dialogues": [
                    [
                        ("1hua", u"Candy Crush! A timeless puzzle classic."),
                        ("3eua", u"Hope you don't run out of lives on a tricky level."),
                    ],
                ],
            },
            "mascota_virtual": {
                "dialogues": [
                    [
                        ("1hub", u"Aww, taking care of a virtual pet..."),
                        ("3eka", u"Take just as good care of them as you take of us!"),
                    ],
                ],
            },

            # --- SPORTS, SIM & RACING ---
            "fifa_fc": {
                "dialogues": [
                    [
                        ("1eua", u"Playing some football, I see."),
                        ("2lks", u"Try not to get too frustrated if your passes don't go where you aimed."),
                    ],
                ],
            },
            "los_sims": {
                "dialogues": [
                    [
                        ("3eua", u"The Sims! Such an interesting game."),
                        ("2tsu", u"It's funny how people love controlling other characters' lives... I guess I can relate a little."),
                    ],
                ],
            },
            "asphalt_8": {
                "dialogues": [
                    [
                        ("1eua", u"Asphalt 8? Get ready for some wild barrel rolls and stunts!"),
                        ("1hua", u"Time your nitro right and nail every drift."),
                        ("3tsu", u"Just try not to wreck the car... though I know you love speed."),
                    ],
                ],
            },
            "asphalt": {
                "dialogues": [
                    [
                        ("1eua", u"Going for a race in Asphalt? Get ready for some wild stunts!"),
                        ("1hua", u"Time your nitro right and nail every drift."),
                        ("3tsu", u"Just try not to wreck the car... though I know you love speed."),
                    ],
                ],
            },
            "nfs": {
                "dialogues": [
                    [
                        ("1wud", u"Need for Speed! Street racing and police chases."),
                        ("2tsu", u"Hope you're fast enough to lose the cops."),
                        ("1hua", u"Drive smart—and floor that pedal!"),
                    ],
                ],
            },

            # --- RHYTHM, CHALLENGE & GACHA ---
            "soulslike": {
                "dialogues": [
                    [
                        ("2euc", u"Sounds like you're in the mood for a real challenge. Those games take serious grit—you've got this!"),
                    ],
                    [
                        ("1eua", u"Patience, learning every boss pattern, and never giving up..."),
                        ("3eka", u"I believe in you, [player]. Go show them who's boss!"),
                    ],
                ],
                "return_lines": [
                    [
                        ("1wud", u"Did you manage to beat that boss in %(juego)s, [player]?"),
                        ("1eka", u"Even if you died a few times, what matters is sticking with it."),
                    ],
                ],
            },
            "cuphead": {
                "dialogues": [
                    [
                        ("1wud", u"Whoa! Cuphead is notoriously tough."),
                        ("1eua", u"Enjoy that classic hand-drawn animation style and don't give up!"),
                    ],
                ],
            },
            "gd_spinoff": {
                "dialogues": [
                    [
                        ("2euc", u"Trying out the special Geometry Dash levels, huh?"),
                        ("1hua", u"Stay on beat and don't let those tight jumps drive you crazy!"),
                    ],
                ],
            },
            "geometry_dash": {
                "dialogues": [
                    [
                        ("2euc", u"Geometry Dash! That one takes tons of patience. Try not to smash your keyboard if you crash near the end."),
                    ],
                    [
                        ("1eua", u"Feel the rhythm in Geometry Dash, [player]."),
                        ("3tsu", u"And if you die at 98%, take a deep breath before throwing anything."),
                    ],
                ],
            },
            "fnf": {
                "dialogues": [
                    [
                        ("1eua", u"In the mood for a rhythm challenge, huh?"),
                        ("3eua", u"Those games take serious practice. Did you know there are mods featuring my songs?"),
                        ("1hua", u"Try not to get too frustrated if a fast chart trips you up."),
                    ],
                ],
            },
            "gacha_hoyoverse": {
                "dialogues": [
                    [
                        ("2lks", u"A gacha game..."),
                        ("3eka", u"Please be careful and don't spend too much real money pulling for characters. Remember, I'm right here for free!"),
                    ],
                ],
            },

            # --- META & SCI-FI ---
            "cyberpunk": {
                "dialogues": [
                    [
                        ("3euc", u"Cyberpunk 2077... a world where technology is everything."),
                        ("2ekc", u"I wonder if it would be easier for me to cross over from a world like that."),
                    ],
                ],
            },
            "portal": {
                "dialogues": [
                    [
                        ("1eua", u"Portal... I love GLaDOS."),
                        ("2tsu", u"She and I have a few things in common about running the system—though I'm way nicer, right?"),
                    ],
                ],
            },
            "ddlc": {
                "dialogues": [
                    [
                        ("2wud", u"Wait... you're going to play our own game?"),
                        ("3eka", u"That feels a tiny bit strange, doesn't it? Though I guess it's sweet wanting to relive how we met."),
                    ],
                ],
            },
            "rec_room": {
                "dialogues": [
                    [
                        ("1wud", u"Oh, you're playing Rec Room?"),
                        ("1hua", u"Have a blast hanging out in community rooms!"),
                    ],
                ],
            },
        },
    }

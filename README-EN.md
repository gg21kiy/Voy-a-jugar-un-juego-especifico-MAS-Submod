<div align="center">

# I'm Going to Play a Specific Game
### Submod for Monika After Story

[🇪🇸 Español](README.md) • **🇬🇧 English**

[![MAS Compatible](https://img.shields.io/badge/MAS-v0.12.0+-ff7eb9?style=for-the-badge&logo=renpy&logoColor=white)](https://github.com/Monika-After-Story/MonikaModDev)
[![Version](https://img.shields.io/badge/Version-2.0.0-blue?style=for-the-badge)](https://github.com/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod/releases/latest)
[![Languages](https://img.shields.io/badge/Languages-ES%20%2F%20EN-blueviolet?style=for-the-badge)](README.md)
[![Platform](https://img.shields.io/badge/PC%20%26%20Mobile-Android%20%2F%20JoiPlay-orange?style=for-the-badge)](#-mobile-support-android--joiplay)
[![Plugin Compatible](https://img.shields.io/badge/Submod_Updater_Plugin-Compatible-success?style=for-the-badge)](https://github.com/Booplicate/MAS-Submods-SubmodUpdaterPlugin/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

<br>

<img src="p1.jpg" alt="Submod Preview" width="700" style="border-radius: 10px;"/>

<p align="center">
  <em>A bilingual (EN/ES) submod adding immersive farewells and BRB returns so you can tell Monika the exact video game you're going to play — tailored for both PC and mobile, and fully extensible via <code>custom_dialogs</code>.</em>
</p>

[🎮 Supported Games](GAMES.md) • [🎨 `custom_dialogs` Guide](game/Submods/VoyAJugarAUnJuegoEspecifico/CUSTOM_DIALOGS_GUIDE.md) • [📥 Download](https://github.com/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod/releases/latest) • [📁 Google Drive](https://drive.google.com/drive/folders/1wYFROsBtuH2lbA3kSD4yjvPBd18epTI1)

</div>

---

## 🌟 Features (v2.0.0)

* **Built-in English & Spanish Support:** Automatically detects your Monika After Story language or lets you switch anytime (`Auto / Español / English`) inside `Settings ➔ Submods` — updating all menus, the farewell prompt (`I'm going to play a specific game`), and all 75 built-in games live.
* **Dedicated Folder + `custom_dialogs/` System:** Add your own games (or override built-in ones) simply by dropping `.json` files into `game/Submods/VoyAJugarAUnJuegoEspecifico/custom_dialogs/` (or `.rpy` addons for modders). Ships with a bilingual ready-to-test sample (`ejemplo_prueba.json`), ES/EN templates, live reload without restarting MAS, and full crash protection against syntax typos.
* **Designed for Both PC & Mobile (Android / JoiPlay):** Includes 1-tap presets (**Mobile profile** jumps straight to the touch-friendly category catalog and disables BRB; **PC profile** enables the full menu and always asks about background mode).
* **Full Settings & Tools Pane (`Settings ➔ Submods`):**
  * **Check for updates (GitHub):** Checks the latest GitHub Release right inside the game (works even on mobile or without Submod Updater Plugin).
  * **Verify installation & custom dialogs:** Full diagnostics modal that checks for loose legacy files, validates every `.json` in `custom_dialogs`, and runs a built-in search engine self-test.
  * **Live Game Detection Tester:** Type a title or tap quick mobile sample chips to verify how Monika recognizes any built-in or custom game.
  * **Reload `custom_dialogs` (live)** and 1-click **Create starter template in `custom_dialogs`**.
  * Language selector, entry mode (*full menu / direct to catalog / direct to keyboard*), background BRB mode (*always ask / 50% random / never*), memory & contextual BRB returns toggle, MAS affection toggle, sample game toggle (`ejemplo_prueba.json`), and 2-step play history reset.
* **75 Built-in Entries (90+ titles & franchises):** *GTA*, *FNAF*, *Resident Evil*, *Zelda*, *Pokémon*, *Dark Souls*, *Super Mario 64 / SM64CoopDX*, *Club Penguin*, and more, with smart normalization (ignores capitalization, accents, and punctuation) and time/genre-aware BRB returns.
* **Submod Updater Plugin Ready:** Future updates from v2.0.0 onwards preserve all of your custom `.json` files inside `custom_dialogs/`.

---

## 📁 Folder Structure

```text
game/
└── Submods/
    └── VoyAJugarAUnJuegoEspecifico/
        ├── VoyAJugarAUnJuegoEspecifico.rpy
        ├── lang_es.rpy
        ├── lang_en.rpy
        ├── CUSTOM_DIALOGS_GUIDE.md
        ├── GUIA_DIALOGOS_PERSONALIZADOS.md
        └── custom_dialogs/
            ├── ejemplo_prueba.json          # Bilingual sample game ready to test
            ├── _template_en.json.example    # English JSON starter template
            ├── _plantilla.json.ejemplo      # Spanish JSON starter template
            └── _ejemplo_avanzado.rpy.ejemplo # Advanced .rpy addon example
```

---

## 🕹️ How to Use

1. In Monika's conversation menu, select:
   > Talk ➔ Goodbye ➔ I'm going to play a specific game
2. Type a game title, pick from your 5 recent games, or browse by category (including **Custom**).
3. Monika will give a unique response tailored to your game, language, and affection level.
4. Customize everything in `Settings ➔ Submods ➔ Voy a jugar a un juego específico submod`.

> [!TIP]
> Browse all built-in titles and aliases in [**GAMES.md**](GAMES.md), and learn how to author your own games in [**CUSTOM_DIALOGS_GUIDE.md**](game/Submods/VoyAJugarAUnJuegoEspecifico/CUSTOM_DIALOGS_GUIDE.md).

---

## 📱 Mobile Support (Android / JoiPlay)

1. Extract the release `.zip` and copy its `game/` folder into your main MAS directory.
2. Open `Settings ➔ Submods ➔ Voy a jugar a un juego específico submod`.
3. Tap **Apply Mobile profile (catalog + no BRB)**:
   * Opens the touch-friendly category catalog directly (no virtual keyboard required).
   * Disables background BRB mode so Android won't kill the app in the background.
4. Tap **Check for updates (GitHub)** anytime to check for new versions without needing Submod Updater Plugin.

---

## 📦 Installation

1. Go to **[Releases](https://github.com/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod/releases/latest)** and download the latest `.zip`.
2. Extract the downloaded archive.
3. Copy the `game/` folder into your main **Monika After Story** directory (so the submod sits in `game/Submods/VoyAJugarAUnJuegoEspecifico/`).
4. Restart MAS if it was running.

> [!IMPORTANT]
> **Upgrading from v1.6.0 or earlier?**
> Starting in **v2.0.0**, the submod lives inside its own dedicated folder (`game/Submods/VoyAJugarAUnJuegoEspecifico/`). Please **upgrade manually this time** and delete the old loose `game/Submods/VoyAJugarAUnJuegoEspecifico.rpy` (and `.rpyc`) file to avoid a duplicate-submod error. If left behind, the in-game **Verify installation & custom dialogs** tool will warn you automatically.

### 🔄 Updating (v2.0.0+)
* **Via Submod Updater Plugin (PC):** Automatically detects and installs updates while keeping your custom `.json` files in `custom_dialogs/` untouched.
* **Manual (PC / Mobile):** Download the latest release `.zip`, merge `game/` into your MAS directory, and overwrite existing submod files (your own `.json` files inside `custom_dialogs/` stay intact).

### 🗑️ Uninstalling
Delete the `game/Submods/VoyAJugarAUnJuegoEspecifico/` folder.

---

## 🛠️ Development & Testing

Built-in games live in `CATALOGO_BASE` (`VoyAJugarAUnJuegoEspecifico.rpy`) with full translations in `lang_es.rpy` and `lang_en.rpy`. After editing, run:

```bash
python3 tools/test_y_generar_juegos.py --generar-md
```

This audits Ren'Py 6.99 / Python 2.7 compatibility across all 3 `.rpy` files, checks full ES/EN localization parity, tests alias matching & `custom_dialogs` loading, and regenerates both `JUEGOS.md` and `GAMES.md`.

---

## 📜 License

Distributed under the [MIT License](LICENSE).

---

## 🤝 Credits

* Created by **[@gg21kiy](https://github.com/gg21kiy)**.
* Born within the **Encoders Club** community — join their Discord server: **[Encoders Club Discord](https://discord.gg/KRZ4JnwvaF)**.
* Built for **[Monika After Story](https://github.com/Monika-After-Story/MonikaModDev)**.

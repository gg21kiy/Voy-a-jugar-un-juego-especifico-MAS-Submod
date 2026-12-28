# 🎨 Custom Dialogues Guide (`custom_dialogs`)

This guide walks you through adding your own video games (or overriding built-in ones) on both **PC** and **Mobile (Android / JoiPlay)** without risking a Monika After Story crash.

---

## 📁 Where do custom files go?

Place all custom dialogue files inside:

```text
game/Submods/VoyAJugarAUnJuegoEspecifico/custom_dialogs/
```

The submod automatically loads **every `.json` file** inside that folder.

- `.example` / `.ejemplo` files are ignored (reference templates).
- If a `.json` file has a syntax error (like a missing comma or quote), **MAS will NOT crash**: the submod safely skips it and reports the exact error inside `Settings → Submods → Verify installation & custom dialogs`.

---

## ⚡ Quick Start (3 steps)

1. Copy `_template_en.json.example` inside `custom_dialogs/` and rename it to end with `.json` (for example, `my_games.json`).
   - *(Or click **"Create starter template in custom_dialogs"** right inside `Settings → Submods`!)*
2. Edit it with any UTF-8 text editor (Notepad, VS Code, or QuickEdit / Acode on Android).
3. Inside MAS, open `Settings → Submods → Voy a jugar a un juego específico submod` and press **"Reload custom_dialogs (live)"**—no restart needed!

---

## 🧩 JSON Format

You can define a **single game**, a **list of games**, or a **pack** (recommended):

```json
{
  "pack_name": "My Game Pack",
  "author": "YourName",
  "games": [
    {
      "id": "outer_wilds",
      "name": "Outer Wilds",
      "category": "rpg_aventura",
      "priority": 2,
      "aliases": ["outer wilds"],
      "exact_aliases": ["ow"],
      "dialogues": [
        [
          ["1hub", "Outer Wilds! What a magical space adventure, [player]."],
          ["3eka", "Enjoy exploring every planet before the loop resets."]
        ],
        [
          ["1eua", "Pack your marshmallows and your spacesuit."],
          ["1hua", "Safe travels across the solar system!"]
        ]
      ],
      "return_lines": [
        [
          ["1eua", "Did you uncover any new mysteries in %(juego)s, [player]?"],
          ["1hua", "So glad to have you back."]
        ]
      ]
    }
  ]
}
```

### Fields reference

| Field | Required | Description |
| :--- | :---: | :--- |
| `name` | **Yes** | Display name shown in the catalog and when Monika mentions the game. (Optional `name_en` for bilingual packs.) |
| `aliases` | **Yes** | Keywords/phrases that match the game. Case, accents, and punctuation are normalized automatically. |
| `dialogues` | **Yes** | List of farewell variations. Each variation is a list of `["expression", "text"]` pairs (or plain `"text"` to default to `1eua`). Optional `dialogues_en` for bilingual packs. |
| `id` | No | Unique lowercase identifier (auto-generated from `name` if omitted). **Tip:** matching a built-in `id` (e.g. `"minecraft"`) overrides that built-in game with your custom dialogue. |
| `category` | No | Catalog category (`custom` by default). Valid IDs: `custom`, `terror`, `mundo_abierto`, `rpg_aventura`, `competitivo`, `multijugador`, `deportes`, `retos`, `meta`. |
| `exact_aliases` | No | Short 2–3 letter acronyms (`"ow"`, `"mc"`, `"re"`) that only match when typed by themselves, preventing false positives. |
| `priority` | No | `2` (default for custom games, beats general sagas) or `1` (general saga). |
| `return_lines` | No | Optional BRB return variations. Supports `%(juego)s` (game name) and `[player]`. Optional `return_lines_en` for bilingual packs. |

---

## 😊 Common Monika Expression Codes

| Code | Expression |
| :--- | :--- |
| `1eua` | Calm smile |
| `1hua` | Happy closed-eye smile |
| `1hub` | Very happy / laughing |
| `1eud` | Curious / thoughtful |
| `1wud` | Surprised |
| `1eka` | Warm / caring |
| `2euc` | Serious / focused |
| `2tsu` | Teasing / playful |
| `3eua` | Cheerful talking (hand raised) |
| `3eka` | Sweet / attentive |
| `3ekb` | Excited / affectionate |

> Invalid expression codes never crash the game—they safely fall back to `1eua` and show a warning in the Verify screen.

---

## 🧪 Testing & Mobile Tips

1. Open **Settings → Submods → Voy a jugar a un juego específico submod**.
2. Tap **Apply Mobile profile** on Android/JoiPlay to jump straight into the touch-friendly catalog and disable background BRB.
3. Use **Reload custom_dialogs**, **Verify installation & custom dialogs**, and **Test game detection** to validate your JSON files live.
4. *(Advanced)* Modders can also register dynamic `.rpy` games using `store.mas_juego_especifico.registrar_juego(...)` (see `custom_dialogs/_ejemplo_avanzado.rpy.ejemplo`).

# 🎨 Guía para Crear tus Propios Diálogos (`custom_dialogs`)

Esta guía te explica paso a paso cómo añadir tus propios videojuegos (o cambiar los diálogos de juegos ya incluidos) tanto en **PC** como en **móvil (Android / JoiPlay)** sin riesgo de romper Monika After Story.

---

## 📁 ¿Dónde van los archivos?

Todos los diálogos personalizados se guardan dentro de:

```text
game/Submods/VoyAJugarAUnJuegoEspecifico/custom_dialogs/
```

El submod detecta automáticamente **cualquier archivo terminado en `.json`** que coloques dentro de esa carpeta.

- Los archivos `.ejemplo` se ignoran automáticamente (son solo plantillas de referencia).
- Si un `.json` tiene un error de sintaxis (una coma faltante o unas comillas sin cerrar), **el juego NO crasheará**: el submod ignorará ese archivo y te mostrará el error exacto dentro de `Ajustes → Submods → Verificar instalación y diálogos`.

---

## ⚡ Inicio rápido (en 3 pasos)

1. Copia el archivo `_plantilla.json.ejemplo` dentro de `custom_dialogs/` y renómbralo a algo terminado en `.json`, por ejemplo `mis_juegos.json`.
   - *(También puedes pulsar **"Crear plantilla en custom_dialogs"** desde `Ajustes → Submods` dentro del propio juego).*
2. Ábrelo con cualquier editor de texto (Bloc de notas, VS Code, o un editor de texto en Android como QuickEdit / Acode) y cambia el nombre, los alias y los diálogos.
3. Guarda el archivo en formato **UTF-8**. Dentro de MAS entra en `Ajustes → Submods → Voy a jugar a un juego específico submod` y pulsa **"Recargar custom_dialogs"** (¡ni siquiera necesitas reiniciar el juego!).

---

## 🧩 Estructura de un archivo `.json`

Puedes poner **un solo juego**, **una lista de juegos**, o un **pack** con varios juegos (formato recomendado):

```json
{
  "pack_name": "Mi Pack de Juegos",
  "author": "TuNombre",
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
          ["1hub", "¡Outer Wilds! Qué aventura espacial tan especial, [player]."],
          ["3eka", "Disfruta explorando cada planeta antes de que acabe el bucle."]
        ],
        [
          ["1eua", "Prepara tus malvaviscos y tu traje espacial."],
          ["1hua", "¡Buen viaje por el sistema solar!"]
        ]
      ],
      "return_lines": [
        [
          ["1eua", "¿Descubriste algún misterio nuevo en %(juego)s, [player]?"],
          ["1hua", "Me alegra mucho volver a verte."]
        ]
      ]
    }
  ]
}
```

### Explicación de cada campo

| Campo | Obligatorio | Descripción |
| :--- | :---: | :--- |
| `name` | **Sí** | Nombre bonito del juego (es el que aparece en el catálogo y cuando Monika te recuerda el título). *(Opcional: `name_en` para packs bilingües).* |
| `aliases` | **Sí** | Lista de palabras o frases que activan este juego. Se ignoran mayúsculas, tildes y puntuación automáticamente. |
| `dialogues` | **Sí** | Lista de variaciones de despedida. Cada variación es una lista de líneas `["expresión", "texto"]` (o solo `"texto"` si quieres usar `1eua` por defecto). *(Opcional: `dialogues_en` para packs bilingües).* |
| `id` | No | Identificador único en minúsculas (si lo omites, se genera automáticamente desde `name`). **Truco:** si pones el `id` de un juego del catálogo base (p. ej. `"minecraft"`), **sobrescribirás** sus diálogos con los tuyos. |
| `category` | No | Categoría del catálogo donde aparecerá. Por defecto `"custom"` (**Personalizados**). Valores válidos: `custom`, `terror`, `mundo_abierto`, `rpg_aventura`, `competitivo`, `multijugador`, `deportes`, `retos`, `meta`. |
| `exact_aliases` | No | Siglas cortas (2–3 letras como `"ow"`, `"mc"`, `"re"`) que solo coinciden si el jugador escribe **exactamente** esa sigla, evitando falsos positivos con otros juegos. |
| `priority` | No | `2` (por defecto en custom, gana a sagas generales) o `1` (saga general). |
| `return_lines` | No | Lista de variaciones que dice Monika cuando vuelves del modo en segundo plano (BRB). Puedes usar `%(juego)s` para insertar el nombre del juego y `[player]` para tu nombre. *(Opcional: `return_lines_en` para packs bilingües).* |

---

## 😊 Códigos de expresión de Monika más usados

| Código | Expresión |
| :--- | :--- |
| `1eua` | Sonrisa normal / tranquila |
| `1hua` | Sonrisa alegre con ojos cerrados |
| `1hub` | Muy feliz / riendo |
| `1eud` | Curiosa / pensativa |
| `1wud` | Sorprendida |
| `1eka` | Cariñosa / comprensiva |
| `1ekc` | Un poco triste / preocupada |
| `2euc` | Seria / atenta |
| `2wud` | Sorprendida (brazos cruzados) |
| `2tsu` | Bromeando / traviesa |
| `2ekc` | Preocupada / empática |
| `3eua` | Hablando animada (mano levantada) |
| `3eka` | Dulce / atenta (mano levantada) |
| `3ekb` | Ilusionada / cariñosa |
| `3hua` | Alegre (mano levantada) |
| `3tsu` | Traviesa (mano levantada) |

> Si escribes por error un código de expresión que no existe, el submod usará `1eua` de forma segura para evitar errores y te avisará en el panel de verificación.

---

## 🧪 Cómo probar y verificar tu diálogo

1. Abre **Monika After Story** y ve a **Ajustes → Submods → Voy a jugar a un juego específico submod**.
2. Pulsa **Recargar `custom_dialogs`** para cargar cambios recientes sin reiniciar.
3. Pulsa **Verificar instalación y diálogos** para confirmar que tu archivo aparece como `OK` y sin errores de sintaxis.
4. Pulsa **Probar detección de juegos** y escribe (o toca) el nombre/alias de tu juego para confirmar al instante que Monika lo reconoce desde tu archivo `.json`.

---

## 📱 Consejos para móvil (Android / JoiPlay)

- En **Ajustes → Submods**, pulsa **Aplicar perfil Móvil**: configura automáticamente la entrada directa al catálogo (sin depender del teclado táctil) y desactiva el modo en segundo plano (BRB) para evitar que Android cierre la app.
- Guarda tus archivos `.json` siempre con codificación **UTF-8** para que las tildes y `ñ` se vean bien.
- Si estás actualizando desde la v1.6.0 o anterior, recuerda borrar el archivo antiguo suelto `game/Submods/VoyAJugarAUnJuegoEspecifico.rpy` (y su `.rpyc`) para evitar el aviso de submod duplicado.

---

## 💻 Opción avanzada (`.rpy`)

Si eres creador de submods y necesitas lógica dinámica en Python/Ren'Py, revisa el archivo `custom_dialogs/_ejemplo_avanzado.rpy.ejemplo` para usar la API `store.mas_juego_especifico.registrar_juego(...)`.

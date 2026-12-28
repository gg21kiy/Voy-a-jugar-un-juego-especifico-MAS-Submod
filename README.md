<div align="center">

# Voy a Jugar un Juego Específico
### Submod para Monika After Story

**🇪🇸 Español** • [🇬🇧 English](README-EN.md)

[![MAS Compatible](https://img.shields.io/badge/MAS-v0.12.0+-ff7eb9?style=for-the-badge&logo=renpy&logoColor=white)](https://github.com/Monika-After-Story/MonikaModDev)
[![Version](https://img.shields.io/badge/Versi%C3%B3n-2.0.0-blue?style=for-the-badge)](https://github.com/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod/releases/latest)
[![Languages](https://img.shields.io/badge/Idiomas-ES%20%2F%20EN-blueviolet?style=for-the-badge)](README-EN.md)
[![Platform](https://img.shields.io/badge/PC%20%26%20M%C3%B3vil-Android%20%2F%20JoiPlay-orange?style=for-the-badge)](#-uso-en-móvil-android--joiplay)
[![Plugin Compatible](https://img.shields.io/badge/Submod_Updater_Plugin-Compatible-success?style=for-the-badge)](https://github.com/Booplicate/MAS-Submods-SubmodUpdaterPlugin/)
[![License](https://img.shields.io/badge/Licencia-MIT-green?style=for-the-badge)](LICENSE)

<br>

<img src="p1.jpg" alt="Preview del Submod" width="700" style="border-radius: 10px;"/>

<p align="center">
  <em>Un submod bilingüe (ES/EN) con despedidas y regresos inmersivos para contarle a Monika con precisión a qué videojuego vas a jugar — optimizado para PC y móvil, y totalmente extensible mediante <code>custom_dialogs</code>.</em>
</p>

[🎮 Lista de Juegos](JUEGOS.md) • [🎨 Guía `custom_dialogs`](game/Submods/VoyAJugarAUnJuegoEspecifico/GUIA_DIALOGOS_PERSONALIZADOS.md) • [📥 Descargar](https://github.com/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod/releases/latest) • [📁 Google Drive](https://drive.google.com/drive/folders/1wYFROsBtuH2lbA3kSD4yjvPBd18epTI1)

</div>

---

## 🌟 Características (v2.0.0)

* **Bilingüe Español e Inglés integrado:** Detecta automáticamente el idioma de tu Monika After Story o te permite cambiarlo al instante (`Automático / Español / English`) desde `Ajustes ➔ Submods` — actualizando menús, el prompt de despedida y los 75 juegos integrados.
* **Carpeta dedicada + sistema `custom_dialogs/`:** Añade tus propios juegos (o sobrescribe los diálogos de juegos base) simplemente soltando archivos `.json` en `game/Submods/VoyAJugarAUnJuegoEspecifico/custom_dialogs/` (o usando `.rpy` avanzados). Incluye un ejemplo bilingüe listo para probar (`ejemplo_prueba.json`), plantillas en español e inglés, recarga en vivo sin reiniciar y protección total anti-crashes ante errores de sintaxis.
* **Pensado para PC y Móvil (Android / JoiPlay):** Incluye perfiles rápidos de 1 toque (**Perfil Móvil** abre directamente el catálogo táctil sin teclado y desactiva BRB; **Perfil PC** usa el menú completo y pregunta por el modo en segundo plano).
* **Panel completo en `Ajustes ➔ Submods`:**
  * **Verificar actualizaciones (GitHub):** Comprueba desde el propio juego si hay una nueva Release en GitHub (funciona incluso en móvil o sin Submod Updater Plugin).
  * **Verificar instalación y diálogos:** Diagnóstico completo que detecta archivos antiguos sueltos, valida tus `.json` de `custom_dialogs` y ejecuta un autotest del motor de búsqueda.
  * **Probador de detección en vivo:** Escribe o toca ejemplos rápidos para ver al instante cómo Monika detecta cualquier título (base o personalizado).
  * **Recargar `custom_dialogs` en vivo** y botón **Crear plantilla en `custom_dialogs`** con un toque.
  * Ajustes de idioma, modo de entrada (*menú completo / directo al catálogo / directo al teclado*), segundo plano BRB (*siempre / 50% / nunca*), memoria y regresos contextuales, respeto al nivel de afecto de MAS, interruptor para `ejemplo_prueba.json` y reinicio de historial con confirmación.
* **75 entradas integradas (más de 90 títulos y sagas):** *GTA*, *FNAF*, *Resident Evil*, *Zelda*, *Pokémon*, *Dark Souls*, *Super Mario 64 / SM64CoopDX*, *Club Penguin* y más, con normalización inteligente (ignora mayúsculas, tildes y puntuación) y regresos BRB contextuales según tiempo y género.
* **Soporte mejorado para Submod Updater Plugin:** Las actualizaciones futuras a partir de la v2.0.0 mantienen intactos tus archivos `.json` dentro de `custom_dialogs/`.

---

## 📁 Estructura del Submod

```text
game/
└── Submods/
    └── VoyAJugarAUnJuegoEspecifico/
        ├── VoyAJugarAUnJuegoEspecifico.rpy
        ├── lang_es.rpy
        ├── lang_en.rpy
        ├── GUIA_DIALOGOS_PERSONALIZADOS.md
        ├── CUSTOM_DIALOGS_GUIDE.md
        └── custom_dialogs/
            ├── ejemplo_prueba.json          # Ejemplo bilingüe listo para probar
            ├── _plantilla.json.ejemplo      # Plantilla JSON en Español
            ├── _template_en.json.example    # Plantilla JSON en Inglés
            └── _ejemplo_avanzado.rpy.ejemplo # Ejemplo avanzado para modders (.rpy)
```

---

## 🕹️ Instrucciones de Uso

1. En el menú de conversación con Monika, selecciona:
   > Hablar ➔ Adiós ➔ Voy a jugar a un juego específico
2. Escribe el título, elige uno de tus juegos recientes o explora las categorías disponibles (incluida **Personalizados**).
3. Monika reaccionará de forma única según tu juego, tu idioma y vuestro nivel de afecto.
4. Personaliza todo desde `Ajustes ➔ Submods ➔ Voy a jugar a un juego específico submod`.

> [!TIP]
> Consulta el catálogo completo en [**JUEGOS.md**](JUEGOS.md) y aprende a crear tus propios diálogos en [**GUIA_DIALOGOS_PERSONALIZADOS.md**](game/Submods/VoyAJugarAUnJuegoEspecifico/GUIA_DIALOGOS_PERSONALIZADOS.md).

---

## 📱 Uso en Móvil (Android / JoiPlay)

1. Copia la carpeta `game/` del `.zip` en la carpeta principal de tu instalación de MAS.
2. Abre `Ajustes ➔ Submods ➔ Voy a jugar a un juego específico submod`.
3. Pulsa **Aplicar perfil Móvil (catálogo + sin BRB)**:
   * Abre directamente el catálogo por categorías al despedirte (sin depender del teclado virtual).
   * Desactiva el modo en segundo plano (BRB) para evitar que Android cierre la app.
4. Usa **Verificar actualizaciones (GitHub)** cuando quieras comprobar si hay una nueva versión sin necesidad de instalar Submod Updater Plugin.

---

## 📦 Instalación

1. Ve a **[Releases](https://github.com/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod/releases/latest)** y descarga el archivo `.zip` de la última versión.
2. Descomprime el archivo descargado.
3. Copia la carpeta `game/` dentro del directorio principal de **Monika After Story** (de modo que quede en `game/Submods/VoyAJugarAUnJuegoEspecifico/`).
4. Reinicia el juego si lo tenías abierto.

> [!IMPORTANT]
> **¿Actualizas desde la v1.6.0 o anterior?**
> Como a partir de la **v2.0.0** el submod usa su propia carpeta dedicada (`game/Submods/VoyAJugarAUnJuegoEspecifico/`), **actualiza manualmente esta vez** y borra el archivo antiguo suelto `game/Submods/VoyAJugarAUnJuegoEspecifico.rpy` (y su `.rpyc`) para evitar un error de submod duplicado. Si se te olvida, el botón **Verificar instalación y diálogos** te avisará automáticamente.

### 🔄 Cómo Actualizar (desde v2.0.0 en adelante)
* **Vía Submod Updater Plugin (PC):** El plugin detectará nuevas versiones y actualizará la carpeta manteniendo tus archivos `.json` personalizados en `custom_dialogs/`.
* **Vía Manual (PC / Móvil):** Descarga la última Release, copia `game/` sobre tu directorio de MAS y reemplaza los archivos del submod (tus `.json` propios en `custom_dialogs/` no se borran).

### 🗑️ Desinstalación
Borra la carpeta completa `game/Submods/VoyAJugarAUnJuegoEspecifico/`.

---

## 🛠️ Desarrollo y pruebas

El catálogo base está en `CATALOGO_BASE` (`VoyAJugarAUnJuegoEspecifico.rpy`) con localizaciones en `lang_es.rpy` y `lang_en.rpy`. Tras realizar cambios, ejecuta:

```bash
python3 tools/test_y_generar_juegos.py --generar-md
```

Esto verifica la compatibilidad con Ren'Py 6.99 / Python 2.7 en los 3 archivos `.rpy`, la paridad ES/EN completa, los alias sin falsos positivos, el cargador de `custom_dialogs`, y regenera automáticamente `JUEGOS.md` y `GAMES.md`.

---

## 📜 Licencia

Este proyecto se distribuye bajo la [Licencia MIT](LICENSE).

---

## 🤝 Créditos y Agradecimientos

* Desarrollado por **[@gg21kiy](https://github.com/gg21kiy)**.
* Este submod surgió dentro de la comunidad de **Encoders Club**. Únete a su servidor de Discord aquí: **[Discord de Encoders Club](https://discord.gg/KRZ4JnwvaF)**.
* Hecho para la plataforma de **[Monika After Story](https://github.com/Monika-After-Story/MonikaModDev)**.

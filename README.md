<div align="center">

# Voy a Jugar un Juego Específico
### Submod para Monika After Story

[![MAS Compatible](https://img.shields.io/badge/MAS-v0.12.0+-ff7eb9?style=for-the-badge&logo=renpy&logoColor=white)](https://github.com/Monika-After-Story/MonikaModDev)
[![Version](https://img.shields.io/badge/Versi%C3%B3n-1.6.0-blue?style=for-the-badge)](https://github.com/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod/releases/latest)
[![Plugin Compatible](https://img.shields.io/badge/Submod_Updater_Plugin-Compatible-success?style=for-the-badge)](https://github.com/Booplicate/MAS-Submods-SubmodUpdaterPlugin/)
[![License](https://img.shields.io/badge/Licencia-MIT-green?style=for-the-badge)](LICENSE)

<br>

<img src="p1.jpg" alt="Preview del Submod" width="700" style="border-radius: 10px;"/>

<p align="center">
  <em>Un submod que añade despedidas y regresos inmersivos para contarle a Monika con precisión a qué videojuego vas a jugar.</em>
</p>

[🎮 Lista de Juegos](JUEGOS.md) • [📥 Descargar](https://github.com/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod/releases/latest) • [📁 Google Drive](https://drive.google.com/drive/folders/1wYFROsBtuH2lbA3kSD4yjvPBd18epTI1)

</div>

---

## 🌟 Características

* **Diálogos personalizados con variaciones:** Respuestas únicas adaptadas al juego que elijas (sin repetir la misma variación dos veces seguidas en títulos con múltiples líneas).
* **Detección inteligente:** Reconoce **75 entradas** (más de 90 títulos y sagas como *GTA*, *FNAF*, *Resident Evil*, *Zelda*, *Pokémon*, *Dark Souls*, *Super Mario 64 / SM64CoopDX*, *Club Penguin* y más) ignorando mayúsculas, tildes y signos de puntuación, sin falsos positivos ni conflictos de subcadenas.
* **Selector rápido, recientes y catálogo:** Puedes escribir el juego a mano, elegir entre tus **5 juegos recientes** o explorar el **catálogo por categorías** directamente dentro del juego.
* **Regresos (BRB) contextuales y memoria:** Si dejas a Monika en segundo plano, al volver reacciona según el tiempo jugado y el juego/género elegido, y recuerda tus títulos favoritos.
* **Integración con el afecto de MAS:** Las despedidas y regresos se adaptan al nivel de afecto actual con Monika.
* **Panel de ajustes integrado:** Configura en `Ajustes ➔ Submods` si Monika pregunta por el modo en segundo plano (*siempre / 50% / nunca*), activa o desactiva el menú rápido y consulta o reinicia tu historial de partidas.
* **Soporte para Submod Updater Plugin:** Recibe avisos y actualiza el submod directamente desde el menú del juego.

---

## 🕹️ Instrucciones de Uso

1. En el menú de conversación con Monika, selecciona:
   > Hablar ➔ Adiós ➔ Voy a jugar a un juego específico
2. Escribe el título, elige uno de tus juegos recientes o explora las categorías disponibles.
3. Monika reaccionará de manera única dependiendo de tu elección y de vuestro nivel de afecto.
4. *(Opcional)* Personaliza el comportamiento desde `Ajustes ➔ Submods ➔ Voy a jugar a un juego específico submod`.

> [!TIP]
> Puedes consultar el catálogo completo de títulos y alias admitidos en [**JUEGOS.md**](JUEGOS.md).

---

## 📦 Instalación

1. Dirígete a la sección de **[Releases](https://github.com/gg21kiy/Voy-a-jugar-un-juego-especifico-MAS-Submod/releases/latest)** y descarga el archivo `.zip` de la última versión.
2. Descomprime el archivo descargado.
3. Copia la carpeta `game/` dentro de tu directorio principal de **Monika After Story** (de modo que el archivo quede en `game/Submods/VoyAJugarAUnJuegoEspecifico.rpy`).
4. Reinicia el juego si lo tenías abierto para aplicar los cambios.

### 🔄 Cómo Actualizar
* **Vía Submod Updater Plugin (Recomendado):** Si tienes este plugin instalado, el juego detectará automáticamente las nuevas versiones y podrás actualizar con un solo clic desde el menú de submods.
* **Vía Manual:** Descarga la nueva versión desde Releases, arrastra la carpeta `game/` a tu directorio de **Monika After Story** y **reemplaza** los archivos existentes cuando tu sistema te lo pregunte.

### 🗑️ Desinstalación
Para eliminar el submod, borra `VoyAJugarAUnJuegoEspecifico.rpy` (y su `.rpyc` generado) dentro de `game/Submods/`.

---

## 🛠️ Desarrollo y pruebas

El catálogo de juegos está centralizado en `CATALOGO_JUEGOS` dentro de `game/Submods/VoyAJugarAUnJuegoEspecifico.rpy`. Tras añadir o editar títulos, ejecuta:

```bash
python3 tools/test_y_generar_juegos.py --generar-md
```

Esto verifica la compatibilidad con Ren'Py 6.99 / Python 2.7, comprueba que no haya colisiones ni falsos positivos en los alias y actualiza automáticamente `JUEGOS.md`.

---

## 📜 Licencia

Este proyecto se distribuye bajo la [Licencia MIT](LICENSE).

---

## 🤝 Créditos y Agradecimientos

* Desarrollado por **[@gg21kiy](https://github.com/gg21kiy)**.
* Este submod surgió dentro de la comunidad de **Encoders Club**. Únete a su servidor de Discord aquí: **[Discord de Encoders Club](https://discord.gg/KRZ4JnwvaF))**.
* Hecho para la plataforma de **[Monika After Story](https://github.com/Monika-After-Story/MonikaModDev)**.

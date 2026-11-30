---
name: primordia-lobby-design
description: "EN DISEÑO (2026-11-30, Opus): lobby jugable tras «Jugar», sala central de sopa primordial con arte NUEVO y ramas con la estética de cada piso, bloqueadas hasta llegar a ese piso; boceto de distribución primero, sprites después"
metadata:
  type: project
---

Idea de la usuaria (2026-11-30), inspirada en el Breach de Enter the Gungeon. Al pulsar «Jugar» en el menú inicial se entra a un **lobby jugable** (la criatura se mueve; se interactúa acercándose).

Decisiones de la usuaria:
- **Sala central grande de sopa primordial con arte NUEVO y mucho más trabajado**: el arte de sopa del piso 1 es demasiado sencillo.
- **Ramificaciones** en distintas direcciones que se funden con la estética de cada piso (2 océano cámbrico, 3 pantano carbonífero, 4 desierto pérmico…). Ejemplo suyo: la rama del piso 4 tiene los **fósiles que muestran el bestiario**.
- Cada rama está **bloqueada hasta que el jugador llega a ese piso** (habitaciones cerradas al principio).
- **La configuración se queda en los menús** (principal y pausa), no va al lobby.
- Progreso entre partidas: sí, más adelante, con la moneda [[primordia-dna-currency]].
- Orden: **primero un boceto de distribución**; los sprites se deciden cuando estén claras las implementaciones. Preguntar antes de cada sprite.

**Boceto de distribución APROBADO (2026-11-30):** centro = charca de inicio (zambullirse empieza la partida, transición de agua como las salas de paso), punto de aparición, zona de prácticas y salida al menú; piso 2 al oeste, piso 3 al este, piso 4 al sur, norte reservado (sellado) para los pisos 5-6. La sala central mide unas 2×2 pantallas, con cámara que sigue a la criatura; las ramas bloqueadas se ven selladas con un indicio y se abren con una animación la primera vez. Las fusiones entre temas siguen [[primordia-theme-transitions]] (nunca línea de corte).

Función de cada rama (decidida):
- **Piso 2 (océano cámbrico): registro de linajes.** Menú NUEVO con todos los linajes desbloqueados, separados por piso.
- **Piso 3 (pantano carbonífero): ámbar con ADN conservado**, donde se gasta el ADN ([[primordia-dna-currency]]).
- **Piso 4 (desierto pérmico): pared de fósiles = bestiario.** El bestiario queda **BLOQUEADO hasta llegar por primera vez al piso 4**; desde entonces se puede abrir con el botón del menú de pausa y con los fósiles como acceso físico. **El botón «Bestiario» del menú inicial se QUITA** (`MainMenuBestiary`).

**Zona de prácticas (sala central), idea de la usuaria del 2026-11-30:**
- **NPC por diseñar que te «evoluciona» a la Boca que elijas.** Solo se ofrecen las Bocas que ya hayas usado en alguna partida, para animar a probar Bocas distintas.
- En el centro, una **diana de modelo nuevo** para hacerle daño.
- **Mecánica nueva: números de daño.** Al golpear salta sobre el enemigo un número con el daño hecho; su aspecto cambia según la cantidad (poco o mucho) y el tipo (golpe normal, veneno, fuego…). Quizá llegue a ser una opción del menú de pausa para las partidas. Decidido (2026-11-30): blanco = golpe normal, verde = veneno, naranja = fuego; tamaño por tramos; los ticks se suman en un número que sube; al llegar al **límite de daño del jefe, el número se agrisa (mismo tono, apagado)**, no un gris único, para no confundir tipos. Siempre visibles en el lobby; en partida, opción «Números de daño» en la configuración (desactivada por defecto). **Contador de daño por segundo junto a la diana: SÍ.**
- **NPC: FEMENINO** (Darwin, el tendero, ya es el NPC masculino). **Lynn Margulis (APROBADA)**: endosimbiosis, hace pareja con Darwin.
- **Diana:** grande y fácil de golpear, viva y que se regenera (colonia gelatinosa o estromatolito); diseño exacto más adelante.
- **Cuerpo:** en el lobby siempre eres la célula del piso 1. Al elegir una Boca con el NPC hay **animación de metamorfosis** al cuerpo de esa Boca (criatura de su piso y familia). **Al salir de la zona de prácticas vuelves a ser la célula**; la Boca NO se lleva a la partida.
- Base en el código: `Health.DamageKind` (Hit/Tick/Fall) y `DamageSource` (Jet, Spin, Spit, veneno…) en `Scripts/Core/Health.cs`; el fuego y otros tipos quizá haya que etiquetarlos.

**Plan aprobado (2026-11-30), bloques:** A flujo (Jugar → lobby → charca → partida; salida → menú; quitar Bestiario del menú inicial) · B progreso guardado (pisos alcanzados, Bocas usadas, linajes; luego ADN) · C sala central ~2×2 pantallas + ramas 2/3/4 + norte sellado, puertas con apertura · D interacción común «acércate y pulsa» · E zona de prácticas (Margulis, menú de Bocas usadas, metamorfosis ida/vuelta, diana, números de daño, contador DPS, opción en configuración) · F registro de linajes por piso · G bestiario bloqueado hasta piso 4 + fósiles · H ámbar/ADN inactivo · I audio.
**Orden:** A-D con ARTE PROVISIONAL por código (formas) para probar tamaño y recorrido → E, F, G → arte definitivo con Opus cuando las medidas estén probadas. Implementación con Sonnet en la rama `feature/lobby` (sale de `feature/floor3-boss-hook`). Prompt de A-D dado a la usuaria el 2026-11-30.

**HECHO 2026-11-30 (Opus, rama `feature/lobby`, SIN commit, falta que la usuaria lo pruebe): bloques A-D con arte provisional.**
- A: `SceneNames.Lobby`, `GameManager.GoToLobby()`; «Jugar» (`FlowAction.Play`) va al lobby; la charca llama a `StartGame()`; la salida, a `GoToMainMenu()`. Botón Bestiario quitado del menú principal (menú `Primordia/UI/Quitar bestiario del menú principal`; `ImportPauseMenu` ya no lo vuelve a poner; `MainMenuBestiary.cs` queda sin uso). La pausa oculta BESTIARIO hasta `MetaProgress.BestiaryUnlocked` (piso 4).
- B: `Scripts/Core/MetaProgress.cs` (PlayerPrefs `Primordia.Meta.*`: HighestFloor, Mouths, Lineages, Dna, GateSeen.N). `Scripts/UI/MetaProgressTracker.cs` lo añade `GameUI` (como `BestiaryTracker`): piso por `FloorGenerator.FloorChanged`, Bocas por `PlayerMutations.Changed`, linajes por `PlayerLineage.ActiveChanged`.
- C: `Scripts/Rooms/Lobby/LobbyBuilder.cs` monta todo en Awake (centro 56×32 u, ramas 30×18 u: oeste piso 2, este piso 3, sur piso 4; pasillos de 6 u; norte sellado para siempre). `LobbyGate`: sello con letrero; se abre al alcanzar el piso, con temblor y disolución la primera vez. Escena `Scenes/Lobby.unity` con `Primordia/Lobby/Crear escena del lobby (borra la actual)`; añadida a Build Settings detrás de MainMenu.
- D: ya existía (`Interactable`/`PromptInteractable`/`PlayerInteractor`, tecla E + `ShopTooltip`); `LobbyStation` lo usa. Marcadores sin función: Margulis, diana, registro de linajes, ámbar, fósiles.
- Depuración: `Primordia/Lobby/Progreso: ningún piso … piso 4` (también vuelve a mostrar las aperturas), `Borrar progreso del lobby`, `Mostrar progreso en la consola`.
- Pruebas: `LobbyTests` (5) en verde; una prueba temporal (borrada) cargó la escena entera sin errores.
- **ARTE PROVISIONAL (sustituir con Opus):** todo el lobby (suelos, muros, sellos, charca, salida, zona de prácticas, Margulis, diana, registro, ámbar, fósiles); los pasillos son de color intermedio, sin fusión real de temas.
- Abierto: desde una partida, «Salir» de la pausa y la muerte siguen llevando al menú principal / reintentar, no al lobby.

**ARTE (2026-11-30, Opus), dirección A (fuente hidrotermal alcalina), APROBADA la dirección.** Primer intento: sala pintada como una sola imagen orgánica (`docs/multimedia-temp/lobby/generar_sala_lobby.py`) → **RECHAZADO**: «luce demasiado bien/raro» comparado con los pisos. **Regla:** el lobby debe parecer una sala más del juego: rectángulo con irregularidades sobre la cuadrícula de 16 px, con las mismas piezas de tema que los pisos. En curso: tema de baldosas `Hydro` (`lobby/generar_tema_hidrotermal.py` → `lobby/Hydro/`: 31 tiles con los nombres de los temas del piso 3, `Doorway_Top`, `props/Prop_HydroPool.png` 112×80) y escena de prueba `escena_hydro*.png` (sala de 36×19 celdas con alcoba de prácticas arriba a la derecha, entrante con el arco de salida arriba a la izquierda, columna, saliente y esquina cortada; salidas de 2 celdas a O/E/S y arco al N). **Tema Hydro y escena de prueba APROBADOS por la usuaria (2026-11-30).** SIGUIENTE (arte, Opus): animar la charca (agua y burbujas), decoraciones (chimeneas blancas humeantes, columnas de burbujas, células que nadan), puertas/fusiones con las ramas; preguntar antes de cada pieza. Luego (código, Sonnet): importar el tema con un menú `Primordia > Art > Importar …` y que `LobbyBuilder` monte la sala de `room_grid()` con estas baldosas y las reglas de pared de los pisos (`WallRules`), sustituyendo el arte provisional y ajustando posiciones (charca, alcoba de prácticas, arco de salida, puertas O/E/S y N sellada). La forma de la sala de prueba es la propuesta para el juego.

**Why:** el menú inicial se siente vacío; quiere un inicio de partida más interactivo.
**How to apply:** diseño y arte con Opus, implementación con Sonnet; rama propia (p. ej. `feature/lobby`); no empezar sprites sin el boceto aprobado.

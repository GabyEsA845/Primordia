---
name: primordia-ui-scaling-pending
description: "Escalado de menús IMPLEMENTADO (2026-11-30, rama feature/ui-scaling), con commit y en origin; falta probarlo en la vista Game"
metadata:
  type: project
---

**Problema:** los lienzos usaban `CanvasScaler` 480×270 ajustado por altura; en 16:10 se cortaban ~24 px por lado y en 4:3, 60.

**Hecho (con commit y en origin, pedido antes de la prueba en la vista Game):**
- `Scripts/UI/PixelCanvasScaler.cs`: ConstantPixelSize con la mayor escala entera en la que cabe la caja; si no llena el 85 % en ningún eje, la fraccionaria; mínimo 1.
- Menú `Primordia/UI/Aplicar escalado de menús` (también lo llama «Actualizar prefabs de interfaz»): pone el componente en `GameUI` y `MainMenuUI` y centra `MainPanel` en 480×270.
- `GameUI` tiene un solo lienzo, así que el HUD escala igual que la pausa (en 16:9 no cambia).
- `RewardPresenter` usa el componente. `RoomSignBanner` sigue igual (va anclado arriba y cabe). `ArthropleuraEdgeArrows` usa ahora el tamaño real del lienzo.
- `PixelCanvasScalerTests` en verde. Suite completa: solo los fallos conocidos y su cascada (ver [[primordia-unity-batchmode]]); las clases afectadas repetidas aparte, 220/221 (`LepidodendronBossTests.LasAparicionesUsanElTramoOeste…` pasó en la suite completa y falló en la repetición).

**Falta:** probar en la vista Game 1920×1080, 1366×768, 1920×1200, 1280×800, 1024×768 y 2560×1080 (menú, pausa, bestiario, HUD). Los fondos del menú principal se estiran a la pantalla, así que fuera de 16:9 se deforman un poco (ya pasaba).

**How to apply:** las correcciones que salgan de la prueba van en `feature/ui-scaling`. Hay otra sesión trabajando en el mismo repositorio: añadir al commit solo los archivos propios.

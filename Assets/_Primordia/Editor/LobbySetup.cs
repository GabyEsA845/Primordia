using System.Linq;
using Primordia.Core;
using Primordia.Player;
using Primordia.Rooms;
using Primordia.Rooms.Lobby;
using Unity.Cinemachine;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Primordia.Editor
{
    /// <summary>
    /// Escena del lobby (se entra con «Jugar») y menús de depuración de su progreso. El lobby en sí lo monta
    /// <see cref="LobbyBuilder"/> al cargar la escena, con arte provisional.
    /// </summary>
    public static class LobbySetup
    {
        const string ScenePath = "Assets/_Primordia/Scenes/" + SceneNames.Lobby + ".unity";
        const string CameraRigPath = "Assets/_Primordia/Prefabs/Core/CameraRig.prefab";
        const string GameManagerPath = "Assets/_Primordia/Prefabs/Core/GameManager.prefab";

        [MenuItem("Primordia/Lobby/Crear escena del lobby (borra la actual)")]
        internal static void CreateScene()
        {
            if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
                return;

            // Abrir otra escena antes de borrar, por si el lobby era la abierta.
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            AssetDatabase.DeleteAsset(ScenePath);

            var cameraRig = AssetDatabase.LoadAssetAtPath<GameObject>(CameraRigPath);
            var gameManager = AssetDatabase.LoadAssetAtPath<GameObject>(GameManagerPath);
            if (!CoreSetup.TryCreateSceneFromTemplate(ScenePath, cameraRig, gameManager, out var scene, out var rig))
            {
                Debug.LogError("LobbySetup: no se pudo crear la escena.");
                return;
            }

            // Los assets cargados antes de crear la escena se descargan: volver a cargarlos.
            var playerPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(PlayerSetup.PlayerPath);
            var config = AssetDatabase.LoadAssetAtPath<FloorConfig>(FloorSetup.FloorConfigPath);

            var player = (GameObject)PrefabUtility.InstantiatePrefab(playerPrefab, scene);
            player.transform.position = LobbyBuilder.SpawnPoint;

            var cameraTarget = new GameObject("CameraTarget").AddComponent<CameraLookAhead>();
            cameraTarget.Configure(player.GetComponent<PlayerController>());
            cameraTarget.transform.position = LobbyBuilder.SpawnPoint;
            if (rig == null)
                rig = Object.FindObjectsByType<CinemachineCamera>().First().transform.root.gameObject;
            var vcam = rig.GetComponentInChildren<CinemachineCamera>();
            vcam.Follow = cameraTarget.transform;

            var builder = new GameObject("Lobby").AddComponent<LobbyBuilder>();
            builder.Configure(config != null ? config.Pieces.keyPrompt : null, player.transform);

            PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(UISetup.GameUIPath), scene);
            UISetup.CreateEventSystem();
            EditorSceneManager.SaveScene(scene);

            AddToBuildSettings();
            AssetDatabase.SaveAssets();
            Debug.Log("LobbySetup: escena del lobby creada.");
        }

        static void AddToBuildSettings()
        {
            var scenes = EditorBuildSettings.scenes.ToList();
            if (scenes.Any(s => s.path == ScenePath))
                return;
            // Detrás del menú principal.
            int index = scenes.FindIndex(s => s.path.EndsWith("/" + SceneNames.MainMenu + ".unity"));
            scenes.Insert(index >= 0 ? index + 1 : scenes.Count, new EditorBuildSettingsScene(ScenePath, true));
            EditorBuildSettings.scenes = scenes.ToArray();
        }

        // ---------- Depuración del progreso ----------

        [MenuItem("Primordia/Lobby/Progreso: ningún piso")] static void Floor0() => SetFloor(0);
        [MenuItem("Primordia/Lobby/Progreso: piso 1")] static void Floor1() => SetFloor(1);
        [MenuItem("Primordia/Lobby/Progreso: piso 2")] static void Floor2() => SetFloor(2);
        [MenuItem("Primordia/Lobby/Progreso: piso 3")] static void Floor3() => SetFloor(3);
        [MenuItem("Primordia/Lobby/Progreso: piso 4")] static void Floor4() => SetFloor(4);

        /// <summary>Fija el piso alcanzado y olvida las aperturas vistas, para volver a ver la animación de cada rama.</summary>
        static void SetFloor(int floor)
        {
            MetaProgress.SetHighestFloor(floor);
            for (int f = 1; f <= 6; f++)
                PlayerPrefs.DeleteKey(MetaProgress.Prefix + "GateSeen." + f);
            MetaProgress.Save();
            Debug.Log($"Lobby: piso alcanzado = {floor}; las ramas abiertas volverán a hacer su animación.");
        }

        [MenuItem("Primordia/Lobby/Borrar progreso del lobby")]
        static void ResetProgress()
        {
            MetaProgress.ResetAll();
            Debug.Log("Lobby: progreso borrado (pisos, Bocas, linajes, ADN y aperturas).");
        }

        [MenuItem("Primordia/Lobby/Mostrar progreso en la consola")]
        static void LogProgress() =>
            Debug.Log($"Lobby: piso {MetaProgress.HighestFloor}, ADN {MetaProgress.Dna}, " +
                      $"Bocas [{string.Join(", ", MetaProgress.MouthsUsed)}], linajes [{string.Join(", ", MetaProgress.Lineages)}].");
    }
}

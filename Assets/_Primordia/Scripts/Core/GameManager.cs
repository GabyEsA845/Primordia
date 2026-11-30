using System;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

namespace Primordia.Core
{
    public enum GameState
    {
        MainMenu,
        Playing,
        Paused,
        MutationChoice,
        Victory,
        Defeat,
        /// <summary>Mapa grande abierto (TAB): el juego está detenido.</summary>
        Map,
        /// <summary>El jugador evoluciona al completar un linaje: el juego se congela unos segundos, sin menú.</summary>
        Evolution,
        /// <summary>
        /// Escena de un jefe: el tiempo sigue corriendo, pero el jugador no puede hacer nada; se ocultan el HUD
        /// del jugador y salen franjas de cine.
        /// </summary>
        Cinematic
    }

    /// <summary>
    /// Estado global de la partida. Hay una sola instancia y sobrevive a los cambios de escena.
    /// Pausa el tiempo en <see cref="GameState.Paused"/>, <see cref="GameState.MutationChoice"/>, <see cref="GameState.Map"/> y
    /// <see cref="GameState.Evolution"/>.
    /// Esc (o P) pausa; TAB va del minimapa al mapa grande, de ahí a jugar sin mapa (para concentrarse en un combate) y
    /// vuelve al minimapa; Esc también cierra el mapa grande.
    /// </summary>
    [DefaultExecutionOrder(-100)]
    public class GameManager : MonoBehaviour
    {
        public static GameManager Instance { get; private set; }

        [Tooltip("Estado al cargar la escena. Usa Playing en escenas de prueba y MainMenu en el menú.")]
        [SerializeField] GameState initialState = GameState.Playing;

        [Tooltip("Escribe en la Console cada cambio de estado. Útil durante el desarrollo.")]
        [SerializeField] bool logStateChanges = true;

        public GameState State { get; private set; }

        /// <summary>True si el jugador ha ocultado el minimapa con TAB (sigue así al cambiar de sala hasta volver a pulsar).</summary>
        public bool MinimapHidden { get; private set; }

        /// <summary>Se lanza al cambiar de estado: (anterior, nuevo).</summary>
        public event Action<GameState, GameState> StateChanged;

        /// <summary>
        /// Lo pone el menú de pausa: Esc le pide volver un paso atrás. Si devuelve false (está en la raíz), reanuda.
        /// </summary>
        public Func<bool> PauseBack { get; set; }

        InputAction pauseAction;
        InputAction mapAction;

        // El proyecto entra en Play sin recargar el dominio, así que los static hay que limpiarlos a mano.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() => Instance = null;

        void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(gameObject);
                return;
            }

            Instance = this;
            DontDestroyOnLoad(gameObject);

            State = initialState;
            ApplyTimeScale(State);
            pauseAction = InputSystem.actions?.FindAction("Player/Pause");
            mapAction = InputSystem.actions?.FindAction("Player/Map");
        }

        void OnEnable()
        {
            if (pauseAction != null)
                pauseAction.performed += OnPausePerformed;
            if (mapAction != null)
                mapAction.performed += OnMapPerformed;
        }

        void OnDisable()
        {
            if (pauseAction != null)
                pauseAction.performed -= OnPausePerformed;
            if (mapAction != null)
                mapAction.performed -= OnMapPerformed;
        }

        void OnDestroy()
        {
            if (Instance != this)
                return;

            Instance = null;
            Time.timeScale = 1f;
        }

        public void SetState(GameState newState)
        {
            if (newState == State)
                return;

            var previous = State;
            State = newState;
            ApplyTimeScale(newState);

            if (logStateChanges)
                Debug.Log($"GameManager: {previous} → {newState} (Time.timeScale = {Time.timeScale})", this);

            StateChanged?.Invoke(previous, newState);
        }

        public void TogglePause()
        {
            if (State == GameState.Playing)
                SetState(GameState.Paused);
            else if (State is GameState.Paused or GameState.Map)
                SetState(GameState.Playing);
        }

        /// <summary>
        /// TAB mientras se juega: minimapa → mapa grande (pausa) → sin mapa → minimapa. Desde la pausa no hace nada.
        /// </summary>
        public void ToggleMap()
        {
            if (State == GameState.Playing)
            {
                if (MinimapHidden)
                    MinimapHidden = false;
                else
                    SetState(GameState.Map);
            }
            else if (State == GameState.Map)
            {
                MinimapHidden = true;
                SetState(GameState.Playing);
            }
        }

        public void Resume()
        {
            if (State == GameState.Paused)
                SetState(GameState.Playing);
        }

        /// <summary>«Jugar» del menú inicial: al lobby, desde donde empieza la partida.</summary>
        public void GoToLobby()
        {
            ResetRun();
            LoadScene(SceneNames.Lobby, GameState.Playing);
        }

        public void StartGame()
        {
            ResetRun();
            LoadScene(SceneNames.Game, GameState.Playing);
        }

        /// <summary>Vuelve a cargar la escena actual desde el principio.</summary>
        public void RestartLevel()
        {
            ResetRun();
            LoadScene(SceneManager.GetActiveScene().name, GameState.Playing);
        }

        public void GoToMainMenu()
        {
            ResetRun();
            LoadScene(SceneNames.MainMenu, GameState.MainMenu);
        }

        public void QuitGame()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }

        // El estado se fija antes de cargar: el GameManager sobrevive al cambio de escena
        // y el de la escena nueva se destruye por ser un duplicado.
        void LoadScene(string sceneName, GameState stateAfterLoad)
        {
            SetState(stateAfterLoad);
            SceneManager.LoadScene(sceneName);
        }

        static void ResetRun()
        {
            RunInventory.Reset();
            RunStats.Reset();
        }

        // El tiempo de la partida solo corre mientras se juega.
        void Update()
        {
            if (State is GameState.Playing or GameState.Cinematic)
                RunStats.AddTime(Time.unscaledDeltaTime);
        }

        void OnPausePerformed(InputAction.CallbackContext _)
        {
            if (State == GameState.Paused && PauseBack != null && PauseBack())
                return;
            TogglePause();
        }

        void OnMapPerformed(InputAction.CallbackContext _) => ToggleMap();

        static void ApplyTimeScale(GameState state)
        {
            // Cuando el juego corre, a la escala de la cámara lenta (1 sin ella).
            Time.timeScale = state is GameState.Paused or GameState.MutationChoice or GameState.Map or GameState.Evolution || TimeWarp.Frozen ? 0f : TimeWarp.Scale;
        }
    }
}

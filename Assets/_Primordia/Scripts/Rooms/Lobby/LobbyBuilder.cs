using System.Collections.Generic;
using Primordia.Core;
using UnityEngine;

namespace Primordia.Rooms.Lobby
{
    /// <summary>
    /// Monta el lobby al cargar la escena: sala central de sopa primordial (unas 2×2 pantallas), ramas de los pisos 2 (oeste),
    /// 3 (este) y 4 (sur), y el paso norte sellado (pisos 5-6, futuro). Cada rama se abre al llegar a su piso.
    /// ARTE PROVISIONAL: rectángulos y círculos de colores planos, para probar tamaños y recorrido (ver primordia-lobby-design).
    /// </summary>
    public sealed class LobbyBuilder : MonoBehaviour
    {
        // 1 unidad = 16 px; una pantalla de 480×270 = 30×16,9 unidades.
        static readonly RectInt Center = new(-28, -16, 56, 32);
        static readonly RectInt WestHall = new(-34, -3, 6, 6);
        static readonly RectInt WestRoom = new(-64, -9, 30, 18);
        static readonly RectInt EastHall = new(28, -3, 6, 6);
        static readonly RectInt EastRoom = new(34, -9, 30, 18);
        static readonly RectInt SouthHall = new(-3, -22, 6, 6);
        static readonly RectInt SouthRoom = new(-15, -40, 30, 18);
        static readonly RectInt NorthHall = new(-3, 16, 6, 4);

        internal static readonly Vector2 SpawnPoint = new(0f, -8f);
        internal static readonly Vector2 PoolPoint = new(0f, 3f);
        internal static readonly Vector2 ExitPoint = new(-24f, -12.5f);
        internal static readonly RectInt PracticeZone = new(8, 3, 18, 11);

        static readonly Color Soup = new(0.16f, 0.32f, 0.26f);
        static readonly Color SoupWall = new(0.06f, 0.13f, 0.11f);
        static readonly Color Cambrian = new(0.14f, 0.27f, 0.42f);
        static readonly Color Carboniferous = new(0.22f, 0.27f, 0.13f);
        static readonly Color Permian = new(0.55f, 0.4f, 0.22f);
        static readonly Color Future = new(0.35f, 0.38f, 0.42f);

        [Tooltip("Tecla E (normal y pulsada) para los puntos con acción.")]
        [SerializeField] Sprite[] keyPrompt = System.Array.Empty<Sprite>();
        [SerializeField] Transform player;

        readonly List<LobbyGate> gates = new();
        Sprite square, circle;

        public IReadOnlyList<LobbyGate> Gates => gates;

        internal void Configure(Sprite[] newKeyPrompt, Transform newPlayer)
        {
            keyPrompt = newKeyPrompt ?? System.Array.Empty<Sprite>();
            player = newPlayer;
        }

        void Awake()
        {
            // Lo que deja una partida anterior no vale aquí.
            FloorGenerator.CurrentFloor = 0;
            Pits.Map = null;

            square = MakeSprite(false);
            circle = MakeSprite(true);
            Build();
            if (player != null)
                player.position = SpawnPoint;
        }

        void Start()
        {
            foreach (var gate in gates)
                gate.Apply();
        }

        void Build()
        {
            // Suelos: cada zona con su color; los pasillos, a medias entre la sopa y su rama.
            Floor("Center", Center, Soup, -100);
            Floor("West", WestRoom, Cambrian, -100);
            Floor("East", EastRoom, Carboniferous, -100);
            Floor("South", SouthRoom, Permian, -100);
            Floor("WestHall", WestHall, Color.Lerp(Soup, Cambrian, 0.5f), -100);
            Floor("EastHall", EastHall, Color.Lerp(Soup, Carboniferous, 0.5f), -100);
            Floor("SouthHall", SouthHall, Color.Lerp(Soup, Permian, 0.5f), -100);
            Floor("NorthHall", NorthHall, Color.Lerp(Soup, Future, 0.5f), -100);

            BuildWalls(new[] { Center, WestHall, WestRoom, EastHall, EastRoom, SouthHall, SouthRoom, NorthHall });

            // Sellos: en la boca de cada pasillo que da a la sala central.
            Gate(2, false, new RectInt(-30, -3, 2, 6), Cambrian, "Océano cámbrico");
            Gate(3, false, new RectInt(28, -3, 2, 6), Carboniferous, "Pantano carbonífero");
            Gate(4, false, new RectInt(-3, -18, 6, 2), Permian, "Desierto pérmico");
            Gate(5, true, new RectInt(-3, 16, 6, 2), Future, "???");

            BuildCenter();
            BuildBranches();
        }

        void BuildCenter()
        {
            // Charca de inicio.
            Shape("Pool", circle, PoolPoint, new Vector2(7f, 5f), new Color(0.2f, 0.62f, 0.55f), -95);
            Shape("PoolCore", circle, PoolPoint, new Vector2(4.5f, 3f), new Color(0.32f, 0.85f, 0.7f), -94);
            Station("PoolStation", PoolPoint, "Charca primordial", "Sumérgete para empezar la partida.", new Color(0.35f, 0.9f, 0.7f),
                _ => GameManager.Instance?.StartGame(), 3.2f, 2.8f);

            // Salida al menú inicial.
            Shape("Exit", square, ExitPoint, new Vector2(2.5f, 2f), new Color(0.03f, 0.05f, 0.05f), -95);
            Station("ExitStation", ExitPoint, "Salida", "Volver al menú inicial.", new Color(0.7f, 0.75f, 0.75f),
                _ => GameManager.Instance?.GoToMainMenu(), 1.8f, 1.6f);

            // Zona de prácticas (bloque E): solo el sitio reservado.
            var zone = PracticeZone;
            Shape("PracticeZone", square, zone.center, zone.size, new Color(0.22f, 0.4f, 0.32f), -98);
            var margulis = new Vector2(zone.xMin + 4f, zone.yMax - 3f);
            Shape("Margulis", circle, margulis, new Vector2(1.6f, 2f), new Color(0.9f, 0.55f, 0.75f), -90);
            Station("MargulisStation", margulis, "Lynn Margulis", "Te evolucionará a las Bocas que ya hayas usado. (Por implementar.)",
                new Color(0.9f, 0.55f, 0.75f), null, 2f, 1.6f);
            var target = new Vector2(zone.xMax - 6f, zone.center.y);
            Shape("Target", circle, target, new Vector2(3.5f, 3.5f), new Color(0.75f, 0.35f, 0.3f), -90);
            Shape("TargetCore", circle, target, new Vector2(1.4f, 1.4f), new Color(0.95f, 0.8f, 0.5f), -89);
            Station("TargetStation", target, "Diana", "Para probar el daño de cada Boca. (Por implementar.)", new Color(0.95f, 0.7f, 0.5f),
                null, 2.6f, 2f);
        }

        void BuildBranches()
        {
            var registry = WestRoom.center;
            Shape("LineageRegistry", square, registry, new Vector2(4f, 3f), new Color(0.4f, 0.7f, 0.95f), -90);
            Station("LineageStation", registry, "Registro de linajes", "Los linajes desbloqueados, por piso. (Por implementar.)",
                new Color(0.4f, 0.7f, 0.95f), null, 3f, 2f);

            var amber = EastRoom.center;
            Shape("Amber", circle, amber, new Vector2(3f, 4f), new Color(0.95f, 0.65f, 0.2f), -90);
            Station("AmberStation", amber, "Ámbar con ADN", "ADN conservado en ámbar. (Por implementar.)",
                new Color(0.95f, 0.65f, 0.2f), null, 3f, 2.4f);

            var fossils = new Vector2(SouthRoom.center.x, SouthRoom.yMin + 3f);
            Shape("FossilWall", square, fossils, new Vector2(12f, 3f), new Color(0.85f, 0.78f, 0.62f), -90);
            Station("FossilStation", fossils, "Pared de fósiles", "El bestiario. (Por implementar.)",
                new Color(0.85f, 0.78f, 0.62f), null, 4f, 2f);
        }

        // ---------- Piezas ----------

        void Floor(string name, RectInt rect, Color color, int order) =>
            Shape(name, square, rect.center, rect.size, color, order);

        SpriteRenderer Shape(string name, Sprite sprite, Vector2 position, Vector2 size, Color color, int order)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform, false);
            go.transform.position = position;
            go.transform.localScale = new Vector3(size.x, size.y, 1f);
            var renderer = go.AddComponent<SpriteRenderer>();
            renderer.sprite = sprite;
            renderer.color = color;
            renderer.sortingOrder = order;
            return renderer;
        }

        LobbyStation Station(string name, Vector2 position, string title, string details, Color color,
            System.Action<GameObject> action, float radius, float keyHeight)
        {
            var go = new GameObject(name);
            go.transform.SetParent(transform, false);
            go.transform.position = position;
            var station = go.AddComponent<LobbyStation>();
            station.Configure(title, details, color, action, keyPrompt, radius, keyHeight);
            return station;
        }

        void Gate(int floor, bool permanent, RectInt rect, Color color, string place)
        {
            var go = new GameObject($"Gate_Floor{floor}");
            go.transform.SetParent(transform, false);
            go.transform.position = rect.center;
            var seal = Shape("Seal", square, rect.center, rect.size, Color.Lerp(color, Color.black, 0.45f), -85);
            seal.transform.SetParent(go.transform, true);
            var blocker = go.AddComponent<BoxCollider2D>();
            blocker.size = rect.size;

            string details = permanent ? "Sellado. Más allá todavía no ha evolucionado nada." : $"Sellado. Se abrirá cuando llegues al piso {floor}.";
            var sign = Station("Sign", rect.center, place, details, Color.Lerp(color, Color.white, 0.35f), null, 2.5f, 1.5f);
            sign.transform.SetParent(go.transform, true);

            var gate = go.AddComponent<LobbyGate>();
            gate.Configure(floor, permanent, seal, blocker, sign);
            gates.Add(gate);
        }

        /// <summary>
        /// Muros: cada celda fuera del suelo que toca el suelo es muro. Se juntan en tiras horizontales, una caja por tira.
        /// </summary>
        void BuildWalls(RectInt[] floors)
        {
            var bounds = floors[0];
            foreach (var r in floors)
            {
                bounds.xMin = Mathf.Min(bounds.xMin, r.xMin);
                bounds.yMin = Mathf.Min(bounds.yMin, r.yMin);
                bounds.xMax = Mathf.Max(bounds.xMax, r.xMax);
                bounds.yMax = Mathf.Max(bounds.yMax, r.yMax);
            }

            bool IsFloor(int x, int y)
            {
                foreach (var r in floors)
                    if (r.Contains(new Vector2Int(x, y)))
                        return true;
                return false;
            }

            bool IsWall(int x, int y)
            {
                if (IsFloor(x, y))
                    return false;
                for (int dx = -1; dx <= 1; dx++)
                for (int dy = -1; dy <= 1; dy++)
                    if (IsFloor(x + dx, y + dy))
                        return true;
                return false;
            }

            var walls = new GameObject("Walls").transform;
            walls.SetParent(transform, false);
            for (int y = bounds.yMin - 1; y <= bounds.yMax; y++)
            {
                int x = bounds.xMin - 1;
                while (x <= bounds.xMax)
                {
                    if (!IsWall(x, y))
                    {
                        x++;
                        continue;
                    }
                    int start = x;
                    while (x <= bounds.xMax && IsWall(x, y))
                        x++;
                    var size = new Vector2(x - start, 1f);
                    var piece = Shape("Wall", square, new Vector2(start + size.x / 2f, y + 0.5f), size, SoupWall, -80);
                    piece.transform.SetParent(walls, true);
                    var box = piece.gameObject.AddComponent<BoxCollider2D>();
                    box.size = Vector2.one;
                }
            }
        }

        static Sprite MakeSprite(bool round)
        {
            const int size = 32;
            var texture = new Texture2D(size, size, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
            var pixels = new Color32[size * size];
            float r = size / 2f;
            for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
            {
                bool inside = !round || (new Vector2(x + 0.5f - r, y + 0.5f - r).sqrMagnitude <= r * r);
                pixels[y * size + x] = inside ? new Color32(255, 255, 255, 255) : new Color32(0, 0, 0, 0);
            }
            texture.SetPixels32(pixels);
            texture.Apply();
            return Sprite.Create(texture, new Rect(0, 0, size, size), new Vector2(0.5f, 0.5f), size);
        }
    }
}

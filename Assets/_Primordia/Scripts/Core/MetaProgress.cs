using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Primordia.Core
{
    /// <summary>
    /// Lo que se guarda entre partidas para el lobby: el piso más alto alcanzado, las Bocas usadas alguna vez, los linajes
    /// desbloqueados, el ADN (moneda futura, aún sin uso) y qué ramas del lobby ya hicieron su animación de apertura.
    /// Se guarda en PlayerPrefs, como el bestiario (<see cref="BestiaryProgress"/>).
    /// </summary>
    public static class MetaProgress
    {
        /// <summary>Piso en el que se desbloquea el bestiario (y la rama de los fósiles del lobby).</summary>
        public const int BestiaryFloor = 4;

        const string DefaultPrefix = "Primordia.Meta.";

        // Las pruebas lo cambian para no tocar el progreso real.
        internal static string Prefix = DefaultPrefix;

        static string FloorKey => Prefix + "HighestFloor";
        static string MouthsKey => Prefix + "Mouths";
        static string LineagesKey => Prefix + "Lineages";
        static string DnaKey => Prefix + "Dna";
        static string GateSeenKey(int floor) => Prefix + "GateSeen." + floor;

        /// <summary>Algo ha cambiado (piso, Bocas, linajes o ADN).</summary>
        public static event Action Changed;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            Changed = null;
            Prefix = DefaultPrefix;
        }

        // ---------- Pisos ----------

        /// <summary>El piso más alto al que se ha llegado alguna vez (0 si nunca se ha jugado).</summary>
        public static int HighestFloor => PlayerPrefs.GetInt(FloorKey, 0);

        public static bool IsFloorReached(int floor) => HighestFloor >= floor;

        public static bool BestiaryUnlocked => IsFloorReached(BestiaryFloor);

        /// <summary>Se ha llegado a ese piso: sube el máximo si hace falta.</summary>
        public static void ReachFloor(int floor)
        {
            if (floor <= HighestFloor)
                return;
            PlayerPrefs.SetInt(FloorKey, floor);
            Changed?.Invoke();
        }

        /// <summary>Para el menú de depuración: fija el máximo (también hacia abajo).</summary>
        internal static void SetHighestFloor(int floor)
        {
            if (floor <= 0)
                PlayerPrefs.DeleteKey(FloorKey);
            else
                PlayerPrefs.SetInt(FloorKey, floor);
            Changed?.Invoke();
        }

        // ---------- Ramas del lobby ----------

        /// <summary>True si la rama de ese piso ya hizo su animación de apertura.</summary>
        public static bool GateOpeningSeen(int floor) => PlayerPrefs.GetInt(GateSeenKey(floor), 0) == 1;

        public static void MarkGateOpeningSeen(int floor) => PlayerPrefs.SetInt(GateSeenKey(floor), 1);

        // ---------- Bocas y linajes ----------

        /// <summary>Identificadores (nombre del asset) de las Bocas usadas en alguna partida.</summary>
        public static IReadOnlyCollection<string> MouthsUsed => ReadSet(MouthsKey);

        public static bool IsMouthUsed(string id) => ReadSet(MouthsKey).Contains(Clean(id));

        public static void MarkMouthUsed(string id) => AddToSet(MouthsKey, id);

        /// <summary>Identificadores (nombre del asset) de los linajes completados alguna vez.</summary>
        public static IReadOnlyCollection<string> Lineages => ReadSet(LineagesKey);

        public static bool IsLineageUnlocked(string id) => ReadSet(LineagesKey).Contains(Clean(id));

        public static void UnlockLineage(string id) => AddToSet(LineagesKey, id);

        // ---------- ADN (moneda futura) ----------

        public static int Dna => PlayerPrefs.GetInt(DnaKey, 0);

        public static void AddDna(int amount)
        {
            if (amount == 0)
                return;
            PlayerPrefs.SetInt(DnaKey, Mathf.Max(0, Dna + amount));
            Changed?.Invoke();
        }

        // ---------- Guardar y borrar ----------

        public static void Save() => PlayerPrefs.Save();

        /// <summary>Borra todo el progreso del lobby (no el bestiario ni la configuración).</summary>
        public static void ResetAll()
        {
            PlayerPrefs.DeleteKey(FloorKey);
            PlayerPrefs.DeleteKey(MouthsKey);
            PlayerPrefs.DeleteKey(LineagesKey);
            PlayerPrefs.DeleteKey(DnaKey);
            for (int floor = 1; floor <= 6; floor++)
                PlayerPrefs.DeleteKey(GateSeenKey(floor));
            PlayerPrefs.Save();
            Changed?.Invoke();
        }

        static string Clean(string id) => string.IsNullOrEmpty(id) ? "" : id.Replace("(Clone)", "").Trim();

        static HashSet<string> ReadSet(string key)
        {
            var raw = PlayerPrefs.GetString(key, "");
            return new HashSet<string>(raw.Split(new[] { '|' }, StringSplitOptions.RemoveEmptyEntries));
        }

        static void AddToSet(string key, string id)
        {
            id = Clean(id);
            if (id.Length == 0)
                return;
            var set = ReadSet(key);
            if (!set.Add(id))
                return;
            PlayerPrefs.SetString(key, string.Join("|", set.OrderBy(s => s, StringComparer.Ordinal)));
            Changed?.Invoke();
        }
    }
}

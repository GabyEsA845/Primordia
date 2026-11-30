using Primordia.Core;
using Primordia.Mutations;
using Primordia.Rooms;
using UnityEngine;

namespace Primordia.UI
{
    /// <summary>
    /// Anota en <see cref="MetaProgress"/> los pisos alcanzados, las Bocas usadas y los linajes completados.
    /// Lo añade <see cref="GameUI"/>, como el <see cref="BestiaryTracker"/>: las escenas sin interfaz (pruebas) no escriben nada.
    /// </summary>
    public sealed class MetaProgressTracker : MonoBehaviour
    {
        GameManager manager;
        PlayerMutations mutations;
        PlayerLineage lineage;

        void OnEnable() => FloorGenerator.FloorChanged += OnFloorChanged;

        void Start()
        {
            manager = GameManager.Instance;
            if (manager != null)
                manager.StateChanged += OnStateChanged;

            mutations = FindAnyObjectByType<PlayerMutations>();
            if (mutations != null)
            {
                mutations.Changed += OnMutationChanged;
                OnMutationChanged(MutationSlot.Mouth, mutations.Get(MutationSlot.Mouth));
                lineage = mutations.GetComponent<PlayerLineage>();
            }
            if (lineage != null)
            {
                lineage.ActiveChanged += OnLineageChanged;
                OnLineageChanged(null, lineage.Active);
            }
        }

        void OnDisable()
        {
            FloorGenerator.FloorChanged -= OnFloorChanged;
            MetaProgress.Save();
        }

        void OnDestroy()
        {
            if (manager != null)
                manager.StateChanged -= OnStateChanged;
            if (mutations != null)
                mutations.Changed -= OnMutationChanged;
            if (lineage != null)
                lineage.ActiveChanged -= OnLineageChanged;
        }

        // Como el bestiario: se escribe a disco al pausar, elegir mutación, morir o ganar.
        void OnStateChanged(GameState previous, GameState current)
        {
            if (current is GameState.Paused or GameState.Defeat or GameState.Victory or GameState.MutationChoice)
                MetaProgress.Save();
        }

        static void OnFloorChanged(int floor)
        {
            MetaProgress.ReachFloor(floor);
            MetaProgress.Save();
        }

        static void OnMutationChanged(MutationSlot slot, MutationData mutation)
        {
            if (slot == MutationSlot.Mouth && mutation != null)
                MetaProgress.MarkMouthUsed(mutation.name);
        }

        static void OnLineageChanged(LineageData previous, LineageData current)
        {
            if (current != null)
                MetaProgress.UnlockLineage(current.name);
        }
    }
}

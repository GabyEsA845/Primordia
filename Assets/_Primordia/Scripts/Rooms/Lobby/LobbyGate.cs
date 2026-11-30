using System.Collections;
using Primordia.Audio;
using Primordia.Core;
using UnityEngine;

namespace Primordia.Rooms.Lobby
{
    /// <summary>
    /// Sello de la entrada a una rama del lobby. Cierra el paso hasta que el jugador llega a su piso; la primera vez que se
    /// entra al lobby tras desbloquearla, tiembla y se deshace (se recuerda en <see cref="MetaProgress"/>).
    /// Arte provisional: un rectángulo del color de la rama, más oscuro.
    /// </summary>
    public sealed class LobbyGate : MonoBehaviour
    {
        const float OpeningDelay = 0.8f;
        const float ShakeTime = 0.7f;
        const float DissolveTime = 0.6f;

        int floor;
        bool permanent;
        SpriteRenderer seal;
        Collider2D blocker;
        LobbyStation sign;

        public int Floor => floor;
        public bool IsOpen { get; private set; }
        public bool IsOpening { get; private set; }

        internal void Configure(int newFloor, bool isPermanent, SpriteRenderer newSeal, Collider2D newBlocker, LobbyStation newSign)
        {
            floor = newFloor;
            permanent = isPermanent;
            seal = newSeal;
            blocker = newBlocker;
            sign = newSign;
        }

        /// <summary>Abierta sin más, abierta con animación o cerrada, según el progreso.</summary>
        internal void Apply()
        {
            if (permanent || !MetaProgress.IsFloorReached(floor))
            {
                SetOpen(false);
                return;
            }
            if (MetaProgress.GateOpeningSeen(floor))
            {
                SetOpen(true);
                return;
            }

            SetOpen(false);
            MetaProgress.MarkGateOpeningSeen(floor);
            MetaProgress.Save();
            StartCoroutine(Open());
        }

        void SetOpen(bool open)
        {
            IsOpen = open;
            if (seal != null)
                seal.gameObject.SetActive(!open);
            if (blocker != null)
                blocker.enabled = !open;
            if (sign != null)
                sign.gameObject.SetActive(!open);
        }

        IEnumerator Open()
        {
            IsOpening = true;
            if (sign != null)
                sign.gameObject.SetActive(false);
            yield return new WaitForSeconds(OpeningDelay);

            var start = seal != null ? seal.transform.localPosition : Vector3.zero;
            for (float t = 0f; t < ShakeTime && seal != null; t += Time.deltaTime)
            {
                float strength = 0.12f * (t / ShakeTime);
                seal.transform.localPosition = start + (Vector3)(Random.insideUnitCircle * strength);
                yield return null;
            }
            Sfx.Play(Sounds.RoomExit);

            var scale = seal != null ? seal.transform.localScale : Vector3.one;
            var color = seal != null ? seal.color : Color.white;
            for (float t = 0f; t < DissolveTime && seal != null; t += Time.deltaTime)
            {
                float k = 1f - t / DissolveTime;
                seal.transform.localPosition = start;
                seal.transform.localScale = new Vector3(scale.x, scale.y * k, 1f);
                seal.color = new Color(color.r, color.g, color.b, color.a * k);
                yield return null;
            }

            if (seal != null)
            {
                seal.transform.localScale = scale;
                seal.color = color;
            }
            SetOpen(true);
            IsOpening = false;
        }
    }
}

using System;
using UnityEngine;

namespace Primordia.Rooms.Lobby
{
    /// <summary>
    /// Punto del lobby con el que se interactúa (charca, salida, marcadores de lo que vendrá): con el jugador cerca muestra su
    /// cartel y, si tiene acción, la tecla E encima.
    /// </summary>
    public sealed class LobbyStation : PromptInteractable
    {
        string title = "";
        string details = "";
        Color color = new(0.45f, 0.75f, 0.95f);
        Action<GameObject> action;

        protected override string TooltipTitle => title;
        protected override string TooltipDetails => details;
        protected override Color TooltipColor => color;

        /// <summary>Sin acción, solo enseña el cartel (y no la tecla).</summary>
        internal void Configure(string newTitle, string newDetails, Color newColor, Action<GameObject> newAction, Sprite[] keyFrames,
            float radius, float keyHeight)
        {
            title = newTitle;
            details = newDetails;
            color = newColor;
            action = newAction;
            SetRadius(radius);
            if (action != null)
                ConfigurePrompt(keyFrames, keyHeight);
        }

        internal void SetText(string newTitle, string newDetails)
        {
            title = newTitle;
            details = newDetails;
        }

        public override void Interact(GameObject player) => action?.Invoke(player);
    }
}

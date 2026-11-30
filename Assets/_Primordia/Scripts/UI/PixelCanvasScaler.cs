using UnityEngine;
using UnityEngine.UI;

namespace Primordia.UI
{
    /// <summary>
    /// Escala un lienzo diseñado a 480×270 para que esa caja se vea entera en cualquier relación de aspecto: usa la mayor
    /// escala entera que quepa y, si deja demasiado margen en los dos ejes (p. ej. 1366×768 → ×2), la fraccionaria.
    /// </summary>
    [DisallowMultipleComponent]
    [RequireComponent(typeof(CanvasScaler))]
    public sealed class PixelCanvasScaler : MonoBehaviour
    {
        const float BoxWidth = 480f, BoxHeight = 270f;
        // Parte de la pantalla que debe llenar la escala entera en al menos un eje.
        const float MinFill = 0.85f;

        CanvasScaler scaler;
        Canvas canvas;
        Vector2 appliedSize;

        /// <summary>Factor de escala para una pantalla de ese tamaño (nunca menor que 1).</summary>
        public static float ScaleFor(float width, float height)
        {
            float fit = Mathf.Min(width / BoxWidth, height / BoxHeight);
            float whole = Mathf.Floor(fit);
            if (whole < 1f)
                return 1f;
            float fill = Mathf.Max(BoxWidth * whole / width, BoxHeight * whole / height);
            return fill < MinFill ? fit : whole;
        }

        void OnEnable()
        {
            appliedSize = Vector2.zero;
            Apply();
        }

        void Update() => Apply();

        void Apply()
        {
            if (scaler == null)
            {
                scaler = GetComponent<CanvasScaler>();
                canvas = GetComponent<Canvas>();
            }
            Vector2 size = canvas != null ? canvas.renderingDisplaySize : new Vector2(Screen.width, Screen.height);
            if (size == appliedSize || size.x <= 0f || size.y <= 0f)
                return;
            appliedSize = size;
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ConstantPixelSize;
            scaler.scaleFactor = ScaleFor(size.x, size.y);
        }
    }
}

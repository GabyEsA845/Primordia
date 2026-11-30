using NUnit.Framework;
using Primordia.UI;

namespace Primordia.Tests
{
    public class PixelCanvasScalerTests
    {
        [TestCase(1920, 1080, 4f)]
        [TestCase(1366, 768, 768f / 270f)]
        [TestCase(1920, 1200, 4f)]
        [TestCase(1280, 800, 1280f / 480f)]
        [TestCase(1024, 768, 2f)]
        [TestCase(2560, 1080, 4f)]
        [TestCase(320, 200, 1f)]
        public void ScaleFor_FitsTheBox(int width, int height, float expected) =>
            Assert.AreEqual(expected, PixelCanvasScaler.ScaleFor(width, height), 0.001f);
    }
}

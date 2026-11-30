using System.Collections;
using System.Linq;
using NUnit.Framework;
using Primordia.Core;
using Primordia.Rooms.Lobby;
using UnityEngine;
using UnityEngine.TestTools;

namespace Primordia.Tests
{
    public class LobbyTests
    {
        GameObject lobby;

        [SetUp]
        public void SetUp()
        {
            MetaProgress.Prefix = "Primordia.Test.Meta.";
            MetaProgress.ResetAll();
        }

        [TearDown]
        public void TearDown()
        {
            if (lobby != null)
                Object.Destroy(lobby);
            MetaProgress.ResetAll();
            MetaProgress.Prefix = "Primordia.Meta.";
        }

        [Test]
        public void ReachFloor_OnlyRaisesTheHighest()
        {
            MetaProgress.ReachFloor(3);
            MetaProgress.ReachFloor(2);
            Assert.AreEqual(3, MetaProgress.HighestFloor);
            Assert.IsTrue(MetaProgress.IsFloorReached(2));
            Assert.IsFalse(MetaProgress.IsFloorReached(4));
            Assert.IsFalse(MetaProgress.BestiaryUnlocked);
            MetaProgress.ReachFloor(4);
            Assert.IsTrue(MetaProgress.BestiaryUnlocked);
        }

        [Test]
        public void Mouths_AreStoredOnceAndWithoutClone()
        {
            MetaProgress.MarkMouthUsed("Mouth_Spit(Clone)");
            MetaProgress.MarkMouthUsed("Mouth_Spit");
            MetaProgress.MarkMouthUsed("Mouth_Jet");
            Assert.AreEqual(2, MetaProgress.MouthsUsed.Count);
            Assert.IsTrue(MetaProgress.IsMouthUsed("Mouth_Spit"));
            Assert.IsFalse(MetaProgress.IsLineageUnlocked("Shark"));
            MetaProgress.UnlockLineage("Shark");
            Assert.IsTrue(MetaProgress.IsLineageUnlocked("Shark"));
        }

        [Test]
        public void ResetAll_ClearsEverything()
        {
            MetaProgress.ReachFloor(4);
            MetaProgress.MarkMouthUsed("Mouth_Spit");
            MetaProgress.AddDna(5);
            MetaProgress.MarkGateOpeningSeen(2);
            MetaProgress.ResetAll();
            Assert.AreEqual(0, MetaProgress.HighestFloor);
            Assert.AreEqual(0, MetaProgress.MouthsUsed.Count);
            Assert.AreEqual(0, MetaProgress.Dna);
            Assert.IsFalse(MetaProgress.GateOpeningSeen(2));
        }

        [UnityTest]
        public IEnumerator Gates_OpenWithTheFloorReached()
        {
            MetaProgress.ReachFloor(2);
            lobby = new GameObject("Lobby");
            var builder = lobby.AddComponent<LobbyBuilder>();
            yield return null;

            LobbyGate Gate(int floor) => builder.Gates.First(g => g.Floor == floor);
            Assert.IsTrue(Gate(2).IsOpening, "La rama del piso 2 se abre con animación la primera vez.");
            Assert.IsFalse(Gate(3).IsOpen);
            Assert.IsFalse(Gate(4).IsOpen);
            Assert.IsFalse(Gate(5).IsOpen);
            Assert.IsTrue(MetaProgress.GateOpeningSeen(2));

            yield return new WaitForSeconds(2.5f);
            Assert.IsTrue(Gate(2).IsOpen);
            Assert.IsFalse(Gate(2).IsOpening);
        }

        [UnityTest]
        public IEnumerator Gates_AlreadySeen_OpenAtOnce_AndTheNorthNeverOpens()
        {
            MetaProgress.ReachFloor(6);
            for (int floor = 2; floor <= 5; floor++)
                MetaProgress.MarkGateOpeningSeen(floor);
            lobby = new GameObject("Lobby");
            var builder = lobby.AddComponent<LobbyBuilder>();
            yield return null;

            foreach (var gate in builder.Gates)
                Assert.AreEqual(gate.Floor != 5, gate.IsOpen, $"Rama del piso {gate.Floor}");
        }
    }
}

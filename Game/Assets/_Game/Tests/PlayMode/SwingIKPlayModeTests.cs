using System.Collections;
using System.Collections.Generic;
using System.Text;
using Ascend.Core;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

namespace Ascend.Game.Tests
{
    /// <summary>
    /// The sword swings, measured as hand positions in the player's own space (x right, y up from the feet, z forward).
    /// The arcs themselves are checked as numbers, then a real four-hit string is played in the built field and the
    /// hand bones are read, so a swing that only exists on paper fails.
    /// </summary>
    public sealed class SwingIKPlayModeTests
    {
        string _saveFolder;

        [Test]
        public void Arcs_ForehandAndBackhandCrossTheBody_OverheadComesDownInFront()
        {
            Vector3 G(int swing, AttackPhase phase, float t) => SwingIK.Goal(swing, phase, t, out _, out _);
            Assert.Greater(G(0, AttackPhase.Active, 0f).x, 0.3f, "forehand starts on the sword side");
            Assert.Less(G(0, AttackPhase.Active, 1f).x, -0.3f, "and ends on the off side");
            Assert.Greater(G(0, AttackPhase.Active, 0.5f).z, 0.4f, "passing in front");
            Assert.Less(G(1, AttackPhase.Active, 0f).x, -0.3f, "backhand starts on the off side");
            Assert.Greater(G(1, AttackPhase.Active, 1f).x, 0.3f, "and ends on the sword side");
            Assert.Greater(G(2, AttackPhase.Startup, 1f).y, 1.8f, "overhead winds up above the head");
            Assert.Less(G(2, AttackPhase.Active, 1f).y, 1.3f, "and comes down");
            Assert.Greater(G(2, AttackPhase.Active, 1f).z, 0.4f, "in front");
            SwingIK.Goal(2, AttackPhase.Active, 0.5f, out float w, out float lw);
            Assert.AreEqual(1f, lw, 1e-4f, "two-handed: the off hand is on the grip");
            SwingIK.Goal(0, AttackPhase.Active, 0.5f, out w, out lw);
            Assert.AreEqual(0f, lw, 1e-4f, "one-handed slashes leave the off hand alone");
            SwingIK.Goal(0, AttackPhase.Idle, 0.5f, out w, out _);
            Assert.AreEqual(0f, w, 1e-4f, "no IK outside an attack");
        }

        [SetUp]
        public void SandboxTheSave()
        {
            _saveFolder = System.IO.Path.Combine(System.IO.Path.GetTempPath(), "ascend_qa_swing_" + System.Guid.NewGuid().ToString("N"));
            System.IO.Directory.CreateDirectory(_saveFolder);
            PlayerSave.Folder = _saveFolder;
        }

        [UnityTearDown]
        public IEnumerator UnloadTheField()
        {
            var empty = SceneManager.CreateScene("Empty_" + Time.frameCount);
            SceneManager.SetActiveScene(empty);
            var field = SceneManager.GetSceneByName("Ring0_Graybox");
            if (field.isLoaded) yield return SceneManager.UnloadSceneAsync(field);
            GameTime.Clear();
            AggroDirector.Reset();
            PlayerSave.Folder = null;
            try { System.IO.Directory.Delete(_saveFolder, true); } catch (System.Exception) { }
        }

        [UnityTest]
        public IEnumerator FourHitString_MovesTheHandsAlongEachSwing()
        {
            yield return SceneManager.LoadSceneAsync("Ring0_Graybox", LoadSceneMode.Single);
            for (int i = 0; i < 20; i++) yield return null;
            var combat = Object.FindFirstObjectByType<PlayerCombat>();
            Assert.IsNotNull(combat, "the player");
            var anim = combat.GetComponent<Animator>();
            if (anim == null || !anim.isHuman) Assert.Ignore("the Humanoid body is not in this build (no LFS art)");
            Assert.IsNotNull(combat.GetComponent<SwingIK>(), "SwingIK on the player");
            var bridge = combat.GetComponent<CombatAnimationBridge>();
            var root = combat.transform;
            Transform right = anim.GetBoneTransform(HumanBodyBones.RightHand), left = anim.GetBoneTransform(HumanBodyBones.LeftHand);
            Vector3 Local(Transform t) => root.InverseTransformPoint(t.position);

            // Per hit: the sword hand at the first and the last frame seen in Active, and the off hand at the last.
            var first = new Dictionary<int, Vector3>();
            var last = new Dictionary<int, Vector3>();
            var lastLeft = new Dictionary<int, Vector3>();
            // One press per hit, made while that hit is Active or recovering (the chain buffers one press), as a player would.
            int presses = 0, pressedDuring = -1;
            for (int frame = 0; frame < 900 && !(last.ContainsKey(3) && bridge.Phase != AttackPhase.Active); frame++)
            {
                var phase = bridge.Phase;
                if (presses == 0) { combat.Attack(); presses++; }
                else if (presses < 4 && (phase == AttackPhase.Active || phase == AttackPhase.Recovery) && bridge.HitIndex != pressedDuring)
                {
                    combat.Attack(); presses++; pressedDuring = bridge.HitIndex;
                }
                yield return null;
                if (bridge.Phase != AttackPhase.Active) continue;
                int hit = bridge.HitIndex;
                if (!first.ContainsKey(hit)) first[hit] = Local(right);
                last[hit] = Local(right);
                lastLeft[hit] = Local(left);
            }

            var log = new StringBuilder();
            foreach (var h in first.Keys) log.Append($"hit {h}: right {first[h]:F2} -> {last[h]:F2}, left at end {lastLeft[h]:F2}\n");
            Debug.Log("[swing-ik] " + log);
            for (int h = 0; h < 4; h++) Assert.IsTrue(first.ContainsKey(h), $"hit {h + 1} of the string was played\n" + log);

            Assert.Less(last[0].x - first[0].x, -0.3f, "forehand: the sword hand crosses toward the off side\n" + log);
            Assert.Greater(last[1].x - first[1].x, 0.3f, "backhand: and back to the sword side\n" + log);
            Assert.Greater(first[3].y - last[3].y, 0.4f, "overhead: the hands come down\n" + log);
            Assert.Greater(last[3].z, 0.25f, "in front of the body\n" + log);
            Assert.Less(Vector3.Distance(last[3], lastLeft[3]), 0.3f, "with the off hand on the grip\n" + log);
        }
    }
}

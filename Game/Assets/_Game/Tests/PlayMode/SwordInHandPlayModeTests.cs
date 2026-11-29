using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

namespace Ascend.Game.Tests
{
    /// <summary>The built field: the player holds the starter sword in the right hand, and it stays there while animating.</summary>
    public sealed class SwordInHandPlayModeTests
    {
        string _saveFolder;

        [SetUp]
        public void SandboxTheSave()
        {
            _saveFolder = System.IO.Path.Combine(System.IO.Path.GetTempPath(), "ascend_qa_sword_" + System.Guid.NewGuid().ToString("N"));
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
        public IEnumerator Player_HoldsTheSword_InTheRightHand_WhileAnimating()
        {
            yield return SceneManager.LoadSceneAsync("Ring0_Graybox", LoadSceneMode.Single);
            var player = Object.FindFirstObjectByType<PlayerCombat>();
            Assert.IsNotNull(player, "the player");
            var anim = player.GetComponent<Animator>();
            Assert.IsTrue(anim != null && anim.isHuman, "the Humanoid body (without it there is no hand to hold a sword)");
            var hand = anim.GetBoneTransform(HumanBodyBones.RightHand);
            Assert.IsNotNull(hand, "the right hand bone");

            Transform sword = null;
            foreach (var t in player.GetComponentsInChildren<Transform>(true)) if (t.name == "Sword_Starter") sword = t;
            Assert.IsNotNull(sword, "a sword on the player");
            Assert.IsTrue(sword.IsChildOf(hand), "the sword hangs from the right hand bone, so it follows every animation");
            Assert.IsTrue(sword.GetComponentInChildren<Renderer>().enabled, "the sword is drawn");

            for (int i = 0; i < 30; i++) yield return null;   // let the idle animation move the arm
            float grip = Vector3.Distance(sword.position, hand.position);
            Assert.Less(grip, 0.15f, "the grip stays in the palm: " + grip.ToString("F3") + " m from the wrist");
            float tip = Vector3.Distance(sword.TransformPoint(Vector3.up * 1.0f), hand.position);
            Assert.Greater(tip, 0.85f, "the blade points away from the hand, not back through it");
        }
    }
}

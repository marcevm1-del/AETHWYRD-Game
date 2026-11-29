using UnityEditor;
using UnityEngine;

namespace Ascend.EditorTools
{
    /// <summary>
    /// The Swordsman's starter sword (Tools/blender/build_weapon_sword.py) in the player's right hand. The sword's origin is
    /// the centre of its grip and its blade runs along its own +Y, with the flats facing +-Z and the edges along +-X.
    /// It is placed while the body still stands in its T-pose (arms out to the sides, palms down): grip in the palm, blade
    /// pointing ahead of the character, edges up and down. It is then parented to the hand bone, so every animation that
    /// moves the hand carries it. Skipped quietly when the body or the sword model is missing (a clone without Git LFS).
    /// </summary>
    public static partial class Ring0SceneBuilder
    {
        public const string SwordPath = "Assets/_Game/Art/Models/Weapons/sword_starter.fbx";
        public const string SwordName = "Sword_Starter";

        /// <summary>From the wrist (the hand bone's origin) to the middle of the palm, in T-pose: out along the arm, under the
        /// palm and a little forward, where the generated fingers are.</summary>
        static readonly Vector3 GripFromWrist = new Vector3(0.06f, -0.03f, 0.02f);

        static void AttachSword(GameObject player)
        {
            var hand = FindDeep(player.transform, "RightHand");
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(SwordPath);
            if (hand == null || model == null)
            {
                Debug.LogWarning("[sword] not attached: " + (hand == null ? "the body has no RightHand bone" : SwordPath + " is missing"));
                return;
            }
            var sword = (GameObject)PrefabUtility.InstantiatePrefab(model);
            sword.name = SwordName;
            var root = player.transform;
            sword.transform.position = hand.position + root.right * GripFromWrist.x + root.up * GripFromWrist.y + root.forward * GripFromWrist.z;
            // Local +Y (blade) ahead of the character, local +X (edges) up: LookRotation(local +Z, local +Y).
            sword.transform.rotation = Quaternion.LookRotation(root.right, root.forward);
            sword.transform.SetParent(hand, true);
            foreach (var r in sword.GetComponentsInChildren<Renderer>())
            {
                var mats = r.sharedMaterials;
                for (int i = 0; i < mats.Length; i++) mats[i] = ToonMaterial(mats[i], true);
                r.sharedMaterials = mats;
            }
        }

        static Transform FindDeep(Transform t, string name)
        {
            if (t.name == name) return t;
            foreach (Transform c in t)
            {
                var hit = FindDeep(c, name);
                if (hit != null) return hit;
            }
            return null;
        }
    }
}

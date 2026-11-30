using Ascend.Core;
using UnityEngine;

namespace Ascend.Game
{
    /// <summary>
    /// Steers the hands through each sword swing with Humanoid hand IK, on top of the stand-in muscle poses (which give
    /// the torso its wind and lean). Joint angles alone cannot carry the sword arm across the body, so the hand is put
    /// on an arc instead: 0 forehand (sword side behind, across the front to the off side), 1 backhand (back the other
    /// way), 2 two-handed overhead (high behind the head, down in front, off hand on the grip).
    ///
    /// Timing is read from <see cref="CombatAnimationBridge"/> (phase and progress), never written: Startup eases the
    /// hand to the wind-up point, Active runs the arc, Recovery eases IK out. Needs "IK Pass" on the Combat layer
    /// (layer 1); acts only in that layer's callback. Points are in the player's own space: x right, y up from the
    /// feet, z forward. No Animator, no humanoid avatar or no bridge: does nothing.
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class SwingIK : MonoBehaviour
    {
        const int CombatLayer = 1;

        /// <summary>Where the off hand holds the grip, from the sword hand, in the overhead swing (player space).</summary>
        static readonly Vector3 OffHandFromSwordHand = new Vector3(-0.09f, -0.07f, -0.02f);

        Animator _animator;
        CombatAnimationBridge _bridge;
        PlayerAnimationDriver _driver;

        /// <summary>Last right-hand goal in player space and its weight (read by tests).</summary>
        public Vector3 RightGoal { get; private set; }
        public float RightWeight { get; private set; }
        public float LeftWeight { get; private set; }

        void Awake()
        {
            _animator = GetComponent<Animator>();
            _bridge = GetComponent<CombatAnimationBridge>();
            _driver = GetComponent<PlayerAnimationDriver>();
        }

        /// <summary>
        /// The hand goals for a swing at a moment: <paramref name="phase"/> and <paramref name="t"/> (0..1 through it).
        /// Returns the right hand's point, the IK weight, and the off hand's weight (0 except in the overhead).
        /// </summary>
        public static Vector3 Goal(int swing, AttackPhase phase, float t, out float weight, out float leftWeight)
        {
            t = Mathf.Clamp01(t);
            float s = t * t * (3f - 2f * t);
            leftWeight = 0f;
            switch (phase)
            {
                case AttackPhase.Startup: weight = s; break;
                case AttackPhase.Active: weight = 1f; break;
                case AttackPhase.Recovery: weight = 1f - s; break;
                default: weight = 0f; return Vector3.zero;
            }
            float k = phase == AttackPhase.Startup ? 0f : phase == AttackPhase.Active ? s : 1f;
            if (swing == 2)
            {
                // A vertical arc around the sword shoulder: from above and a little behind the head, over, and down in front.
                var c = new Vector3(0.12f, 1.38f, 0.05f);
                float a = Mathf.Lerp(-25f, 115f, k) * Mathf.Deg2Rad;   // 0 = straight up, 90 = straight ahead
                leftWeight = weight;
                return c + new Vector3(0f, Mathf.Cos(a), Mathf.Sin(a)) * 0.62f;
            }
            // A level arc around the chest: angle 0 is straight ahead, positive toward the sword side.
            var chest = new Vector3(0.05f, 0f, 0.05f);
            float from = swing == 0 ? 100f : -65f, to = swing == 0 ? -65f : 100f;
            float yFrom = swing == 0 ? 1.5f : 1.2f, yTo = swing == 0 ? 1.15f : 1.42f;
            float ang = Mathf.Lerp(from, to, k) * Mathf.Deg2Rad;
            return chest + new Vector3(Mathf.Sin(ang) * 0.6f, Mathf.Lerp(yFrom, yTo, k), Mathf.Cos(ang) * 0.6f);
        }

        void OnAnimatorIK(int layerIndex)
        {
            if (layerIndex != CombatLayer || _animator == null || !_animator.isHuman || _bridge == null) return;
            float layer = _driver != null ? _driver.CombatLayerWeight : 1f;
            var goal = Goal(PlayerAnimationDriver.SwingFor(_bridge.HitIndex), _bridge.Phase, _bridge.PhaseNormalizedTime, out float w, out float lw);
            RightGoal = goal;
            RightWeight = w * layer;
            LeftWeight = lw * layer;
            var world = transform.TransformPoint(goal);
            _animator.SetIKPosition(AvatarIKGoal.RightHand, world);
            _animator.SetIKPositionWeight(AvatarIKGoal.RightHand, RightWeight);
            _animator.SetIKPosition(AvatarIKGoal.LeftHand, transform.TransformPoint(goal + OffHandFromSwordHand));
            _animator.SetIKPositionWeight(AvatarIKGoal.LeftHand, LeftWeight);
        }
    }
}

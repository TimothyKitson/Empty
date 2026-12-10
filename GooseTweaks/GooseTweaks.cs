using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using GooseShared;
using SamEngine;

namespace GooseTweaks
{
    public class ModEntryPoint : IMod
    {
        [DllImport("user32.dll")]
        private static extern short GetAsyncKeyState(int vKey);

        private const int VK_T = 0x54;

        private const float GrabCooldownSeconds = 3f;
        private const float MaxGrabHoldSeconds = 30f;

        private static readonly string[] BlockedMatches = new string[]
        {
            "collect", "meme", "notepad", "donate"
        };

        private readonly List<int> blockedIndices = new List<int>();
        private int followIndex = -1;
        private int attackIndex = -1;
        private string attackTaskID = null;
        private bool resolved;

        private static bool followMode;
        private static bool prevT;

        private static GooseEntity grabber;
        private static float cooldownUntil;
        private static float grabStartTime;

        void IMod.Init()
        {
            InjectionPoints.PreTickEvent += PreTick;
            InjectionPoints.PostTickEvent += PostTick;
        }

        private void Resolve()
        {
            if (resolved) return;
            resolved = true;

            followIndex = API.TaskDatabase.getTaskIndexByID(FollowOwnerTask.ID);

            string[] ids = API.TaskDatabase.getAllLoadedTaskIDs();
            if (ids == null) return;

            int bestScore = 0;
            for (int i = 0; i < ids.Length; i++)
            {
                string id = ids[i];
                if (id == null || id == FollowOwnerTask.ID) continue;
                string lower = id.ToLowerInvariant();

                bool blocked = false;
                for (int j = 0; j < BlockedMatches.Length; j++)
                {
                    if (lower.Contains(BlockedMatches[j])) { blocked = true; break; }
                }
                if (blocked)
                {
                    int bidx = API.TaskDatabase.getTaskIndexByID(id);
                    if (bidx >= 0 && !blockedIndices.Contains(bidx))
                        blockedIndices.Add(bidx);
                    continue;
                }

                int score = ScoreAttack(lower);
                if (score > bestScore)
                {
                    bestScore = score;
                    attackTaskID = id;
                }
            }

            if (attackTaskID != null)
                attackIndex = API.TaskDatabase.getTaskIndexByID(attackTaskID);
        }

        private static int ScoreAttack(string lower)
        {
            if (lower.Contains("wander") || lower.Contains("roam") || lower.Contains("follow"))
                return 0;
            if (lower.Contains("nab")) return 5;
            if (lower.Contains("attack")) return 4;
            if (lower.Contains("grab")) return 4;
            if (lower.Contains("succ")) return 3;
            if (lower.Contains("seek") && lower.Contains("mouse")) return 3;
            if (lower.Contains("mouse")) return 1;
            return 0;
        }

        private bool IsBlocked(int task)
        {
            for (int i = 0; i < blockedIndices.Count; i++)
                if (blockedIndices[i] == task) return true;
            return false;
        }

        public void PreTick(GooseEntity g)
        {
            Resolve();

            bool t = (GetAsyncKeyState(VK_T) & 0x8000) != 0;
            if (t && !prevT)
            {
                followMode = !followMode;
                grabber = null;
                cooldownUntil = 0f;
            }
            prevT = t;

            if (!followMode)
            {
                if ((followIndex >= 0 && g.currentTask == followIndex) || IsBlocked(g.currentTask))
                    API.Goose.setTaskRoaming(g);
                return;
            }

            // Follow + grab mode is on.
            if (grabber == g)
            {
                bool done = attackIndex < 0
                    || g.currentTask != attackIndex
                    || (Time.time - grabStartTime) > MaxGrabHoldSeconds;

                if (!done) return;

                if ((Time.time - grabStartTime) > MaxGrabHoldSeconds)
                    API.Goose.setTaskRoaming(g);

                grabber = null;
                cooldownUntil = Time.time + GrabCooldownSeconds;
            }

            bool canGrab = grabber == null && attackIndex >= 0 && Time.time >= cooldownUntil;
            if (canGrab)
            {
                grabber = g;
                grabStartTime = Time.time;
                API.Goose.setCurrentTaskByID(g, attackTaskID, false);
                return;
            }

            if (followIndex >= 0 && g.currentTask != followIndex)
                API.Goose.setCurrentTaskByID(g, FollowOwnerTask.ID, false);
        }

        public void PostTick(GooseEntity g)
        {
            if (followMode) return;
            if (IsBlocked(g.currentTask))
                API.Goose.setTaskRoaming(g);
        }
    }
}

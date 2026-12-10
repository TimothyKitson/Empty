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

        private static readonly string[] BlockedMatches = new string[]
        {
            "collect", "meme", "notepad", "donate"
        };

        private readonly List<int> blockedIndices = new List<int>();
        private int followIndex = -1;
        private bool resolved;

        private static bool followMode;
        private static bool prevT;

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

            for (int i = 0; i < ids.Length; i++)
            {
                string id = ids[i];
                if (id == null || id == FollowOwnerTask.ID) continue;

                string lower = id.ToLowerInvariant();
                bool match = false;
                for (int j = 0; j < BlockedMatches.Length; j++)
                {
                    if (lower.Contains(BlockedMatches[j])) { match = true; break; }
                }
                if (!match) continue;

                int idx = API.TaskDatabase.getTaskIndexByID(id);
                if (idx >= 0 && !blockedIndices.Contains(idx))
                    blockedIndices.Add(idx);
            }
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
            if (t && !prevT) followMode = !followMode;
            prevT = t;

            if (followMode)
            {
                if (followIndex >= 0 && g.currentTask != followIndex)
                    API.Goose.setCurrentTaskByID(g, FollowOwnerTask.ID, false);
                return;
            }

            if (followIndex >= 0 && g.currentTask == followIndex)
            {
                API.Goose.setTaskRoaming(g);
                return;
            }

            if (IsBlocked(g.currentTask))
                API.Goose.setTaskRoaming(g);
        }

        public void PostTick(GooseEntity g)
        {
            if (followMode) return;
            if (IsBlocked(g.currentTask))
                API.Goose.setTaskRoaming(g);
        }
    }
}

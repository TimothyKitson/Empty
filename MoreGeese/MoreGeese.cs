using System;
using System.Collections.Generic;
using System.Drawing;
using System.Runtime.InteropServices;
using GooseShared;
using SamEngine;

namespace MoreGeese
{
    public class ModEntryPoint : IMod
    {
        [DllImport("user32.dll")]
        private static extern short GetAsyncKeyState(int vKey);

        private const int VK_MENU = 0x12;
        private const int VK_UP = 0x26;
        private const int VK_DOWN = 0x28;

        private const int MaxTotalGeese = 10000;

        private static readonly List<GooseEntity> extraGeese = new List<GooseEntity>();
        private static readonly Random rng = new Random();

        private GooseEntity mainGoose;
        private bool ticking;
        private bool rendering;
        private bool prevAdd;
        private bool prevRemove;

        void IMod.Init()
        {
            InjectionPoints.PostTickEvent += PostTick;
            InjectionPoints.PostRenderEvent += PostRender;
        }

        public void PostTick(GooseEntity g)
        {
            if (ticking) return;
            if (mainGoose == null) mainGoose = g;
            if (g != mainGoose) return;

            HandleInput();

            ticking = true;
            for (int i = 0; i < extraGeese.Count; i++)
            {
                GooseEntity e = extraGeese[i];
                InjectionPoints.RaisePreTick(e);
                e.tick(e);
                e.updateRig(e.rig, e.position, e.direction);
                InjectionPoints.RaisePostTick(e);
            }
            ticking = false;
        }

        public void PostRender(GooseEntity g, Graphics gfx)
        {
            if (rendering) return;
            if (mainGoose == null || g != mainGoose) return;

            rendering = true;
            for (int i = 0; i < extraGeese.Count; i++)
            {
                GooseEntity e = extraGeese[i];
                InjectionPoints.RaisePreRender(e, gfx);
                e.render(e, gfx);
                InjectionPoints.RaisePostRender(e, gfx);
            }
            rendering = false;
        }

        private void HandleInput()
        {
            bool alt = (GetAsyncKeyState(VK_MENU) & 0x8000) != 0;
            bool add = alt && (GetAsyncKeyState(VK_UP) & 0x8000) != 0;
            bool remove = alt && (GetAsyncKeyState(VK_DOWN) & 0x8000) != 0;

            if (add && !prevAdd) AddGoose();
            if (remove && !prevRemove) RemoveGoose();

            prevAdd = add;
            prevRemove = remove;
        }

        private void AddGoose()
        {
            if (1 + extraGeese.Count >= MaxTotalGeese) return;

            GooseEntity g = new GooseEntity(mainGoose.tick, mainGoose.updateRig, mainGoose.render);
            g.renderData = mainGoose.renderData;
            g.parameters = mainGoose.parameters;
            g.rig = new Rig();
            g.rig.feets = new ProceduralFeets();

            float ox = (float)(rng.NextDouble() * 120 - 60);
            float oy = (float)(rng.NextDouble() * 120 - 60);
            g.position = new Vector2(mainGoose.position.x + ox, mainGoose.position.y + oy);
            g.targetPos = g.position;
            g.direction = (float)(rng.NextDouble() * 360);

            API.Goose.setTaskRoaming(g);
            extraGeese.Add(g);
            API.Goose.playHonckSound();
        }

        private void RemoveGoose()
        {
            if (extraGeese.Count <= 0) return;
            extraGeese.RemoveAt(extraGeese.Count - 1);
        }
    }
}

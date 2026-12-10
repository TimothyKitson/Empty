using System.Drawing;
using GooseShared;
using SamEngine;

namespace RedMain
{
    public class ModEntryPoint : IMod
    {
        private GooseEntity mainGoose;
        private GooseRenderData originalData;
        private GooseRenderData redData;

        void IMod.Init()
        {
            InjectionPoints.PreRenderEvent += PreRender;
            InjectionPoints.PostRenderEvent += PostRender;
            InjectionPoints.PreTickEvent += PreTick;
        }

        public void PreTick(GooseEntity g)
        {
            if (mainGoose == null) mainGoose = g;
        }

        private void BuildRedData()
        {
            if (redData != null) return;
            if (mainGoose == null || mainGoose.renderData == null) return;

            originalData = mainGoose.renderData;

            redData = new GooseRenderData();
            redData.DrawingPen = originalData.DrawingPen;
            redData.shadowBitmap = originalData.shadowBitmap;
            redData.shadowBrush = originalData.shadowBrush;
            redData.shadowPen = originalData.shadowPen;
            redData.brushGooseOrange = originalData.brushGooseOrange;
            redData.brushGooseOutline = originalData.brushGooseOutline;
            redData.brushGooseWhite = new SolidBrush(Color.Red);
        }

        public void PreRender(GooseEntity g, Graphics gfx)
        {
            if (g != mainGoose) return;
            BuildRedData();
            if (redData != null) g.renderData = redData;
        }

        public void PostRender(GooseEntity g, Graphics gfx)
        {
            if (g != mainGoose) return;
            if (originalData != null) g.renderData = originalData;
        }
    }
}

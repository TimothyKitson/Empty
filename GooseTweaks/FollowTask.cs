using GooseShared;
using SamEngine;

namespace GooseTweaks
{
    class FollowOwnerTask : GooseTaskInfo
    {
        public const string ID = "GooseTweaks_FollowOwner";

        public FollowOwnerTask()
        {
            canBePickedRandomly = false;
            shortName = "Follow owner";
            description = "The goose follows the mouse cursor until told otherwise.";
            taskID = ID;
        }

        public class FollowData : GooseTaskData { }

        public override GooseTaskData GetNewTaskData(GooseEntity goose)
        {
            return new FollowData();
        }

        public override void RunTask(GooseEntity goose)
        {
            API.Goose.setSpeed(goose, GooseEntity.SpeedTiers.Run);
            goose.currentAcceleration = 2300;
            goose.targetPos = new Vector2(Input.mouseX, Input.mouseY);
        }
    }
}

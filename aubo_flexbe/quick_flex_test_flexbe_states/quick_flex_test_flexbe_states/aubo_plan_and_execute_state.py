#!/usr/bin/env python3

# Copyright 2026 Capable Humanitarian Robotics and Intelligent Systems Lab (CHRISLab),
# Christopher Newport University
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""FlexBE MoveIt 2 state for AUBO robot with automatic joint naming based on prefix."""

from action_msgs.msg import GoalStatus

from flexbe_core import EventState, Logger
from flexbe_core.proxy import ProxyActionClient

from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, JointConstraint, MoveItErrorCodes

from rclpy.duration import Duration


class AuboJointMoveState(EventState):
    """
    Send a joint configuration to the MoveGroup action server for an AUBO robot.

    All inputs are provided as parameters (no input keys required).

    The state automatically constructs:
        - move_group:  <prefix>_manipulator_iS7
        - joint_names: [<prefix>_shoulder_joint, <prefix>_upperArm_joint,
                        <prefix>_foreArm_joint, <prefix>_wrist1_joint,
                        <prefix>_wrist2_joint, <prefix>_wrist3_joint]
        - action_topic: /<prefix>/<action_topic_base>

    -- prefix                 string   Robot prefix (e.g., "r1", "r2").
    -- joint_values           float[]  List of 6 joint target values (radians).
    -- planner_id             string   (Optional) Planner ID; if empty, default planner used.
    -- action_topic_base      string   Base name for the action topic (default: "move_action").
    -- verbose                bool     Log feedback from the action server (default: False).
    -- joint_tolerance        float    Tolerance for each joint goal (default: 0.0 → use SRDF limits).
    -- constraint_weight      float    Weight for joint constraints (default: 1.0).
    -- allowed_planning_time  float    Allowed planning time in seconds (default: 5.0).
    -- timeout                float    Time to wait for action server response (default: 10.0).

    <= param_error         Invalid parameters (missing prefix, joint_values, or length mismatch).
    <= planning_failed     MoveIt failed to find a plan.
    <= failed              General failure (action aborted, cancelled, etc.).
    <= unavailable         Action server not available.
    <= timeout             Action server did not respond in time.
    <= done                Successfully planned and executed the trajectory.
    """

    def __init__(
        self,
        prefix,
        joint_values,
        planner_id="",
        action_topic_base="move_action",
        verbose=False,
        joint_tolerance=0.0,
        constraint_weight=1.0,
        allowed_planning_time=5.0,
        timeout=10.0,
    ):
        """
        Initialize the state.

        Args:
            prefix (str): Robot prefix (e.g., "r1", "r2").
            joint_values (list[float]): List of 6 joint target values in radians.
            planner_id (str, optional): Planner ID. Defaults to "" (use default).
            action_topic_base (str, optional): Base action topic name. Defaults to "move_action".
            verbose (bool, optional): Enable verbose logging. Defaults to False.
            joint_tolerance (float, optional): Joint tolerance. Defaults to 0.0.
            constraint_weight (float, optional): Constraint weight. Defaults to 1.0.
            allowed_planning_time (float, optional): Planning time limit. Defaults to 5.0.
            timeout (float, optional): Timeout for action server. Defaults to 10.0.
        """
        super().__init__(
            outcomes=["param_error", "planning_failed", "done", "failed", "unavailable", "timeout"],
            input_keys=[],   # Нет входных ключей
            output_keys=[],  # <-- УДАЛЕНЫ ВСЕ ВЫХОДНЫЕ КЛЮЧИ
        )

        # Store parameters
        self._prefix = prefix
        self._joint_values = list(joint_values)
        self._planner_id = planner_id
        self._action_topic_base = action_topic_base
        self._verbose = verbose
        self._joint_tolerance = joint_tolerance
        self._constraint_weight = constraint_weight
        self._allowed_planning_time = allowed_planning_time
        self._timeout = Duration(seconds=timeout)
        self._timeout_sec = timeout

        # Internal variables
        self._client = None
        self._action_topic = None
        self._move_group = None
        self._joint_names = None
        self._start_time = None
        self._return = None
        self._error_msg = None

        ProxyActionClient.initialize(AuboJointMoveState._node)

        if len(self._joint_values) != 6:
            raise ValueError(f"joint_values must have exactly 6 elements, got {len(self._joint_values)}")

    def on_start(self):
        """Handle behavior start."""
        pass

    def on_stop(self):
        """Handle behavior stop."""
        self._cancel_active_goal()

    def on_pause(self):
        """Handle behavior pause."""
        self._cancel_active_goal()

    def on_resume(self, userdata):
        """Handle behavior resume."""
        self.on_enter(userdata)

    def _cancel_active_goal(self):
        """Cancel any active goal if client exists."""
        if self._client and self._action_topic:
            try:
                if not self._client.has_result(self._action_topic):
                    self._client.cancel(self._action_topic)
                    Logger.loginfo(f"Cancelled active goal on {self._action_topic}")
            except Exception as e:
                Logger.logwarn(f"Failed to cancel goal: {str(e)}")

    def execute(self, userdata):
        """Execute the state."""
        if self._return is not None:
            return self._return

        if self._verbose and self._action_topic and self._client:
            if self._client.has_feedback(self._action_topic):
                feedback = self._client.get_feedback(self._action_topic)
                Logger.loginfo(f"MoveGroup feedback: {feedback.state}")

        if self._client and self._action_topic:
            if self._client.has_result(self._action_topic):
                result = self._client.get_result(self._action_topic)
                if result.error_code.val == MoveItErrorCodes.SUCCESS:
                    self._return = "done"
                    Logger.loginfo(f"MoveGroup success on {self._action_topic}")
                elif result.error_code.val == MoveItErrorCodes.PLANNING_FAILED:
                    self._return = "planning_failed"
                    Logger.logwarn(f"MoveGroup planning failed on {self._action_topic} (error {result.error_code.val})")
                else:
                    self._return = "failed"
                    Logger.logerr(f"MoveGroup failed with error {result.error_code.val} on {self._action_topic}")
            elif self._client.get_state(self._action_topic) == GoalStatus.STATUS_ABORTED:
                self._return = "failed"
                Logger.logerr(f"MoveGroup request aborted on {self._action_topic}")
            elif self._client.get_state(self._action_topic) == GoalStatus.STATUS_CANCELED:
                self._return = "failed"
                Logger.logerr(f"MoveGroup request canceled on {self._action_topic}")
            elif self._start_time and self._node.get_clock().now() - self._start_time > self._timeout:
                self._return = "timeout"
                Logger.logerr(f"MoveGroup timeout on {self._action_topic}")

        return self._return

    def on_enter(self, userdata):
        """Handle state entry: build goal and send it."""
        self._return = None
        self._error_msg = None

        # Build move_group and joint_names from prefix
        self._move_group = f"{self._prefix}_manipulator_iS7"
        self._joint_names = [
            f"{self._prefix}_shoulder_joint",
            f"{self._prefix}_upperArm_joint",
            f"{self._prefix}_foreArm_joint",
            f"{self._prefix}_wrist1_joint",
            f"{self._prefix}_wrist2_joint",
            f"{self._prefix}_wrist3_joint",
        ]

        # Build action topic
        self._action_topic = f"/{self._prefix}/{self._action_topic_base}"

        # Create client with correct topic and action type
        self._client = ProxyActionClient({self._action_topic: MoveGroup}, wait_duration=0.0)

        # Construct MoveGroup goal
        try:
            goal = MoveGroup.Goal()
            goal.request.start_state.is_diff = True
            goal.request.group_name = self._move_group
            goal.planning_options.plan_only = False
            goal.request.allowed_planning_time = self._allowed_planning_time
            goal.planning_options.planning_scene_diff.robot_state.is_diff = True

            constraints = Constraints()
            for i in range(len(self._joint_names)):
                constraints.joint_constraints.append(
                    JointConstraint(
                        joint_name=self._joint_names[i],
                        position=self._joint_values[i],
                        tolerance_above=self._joint_tolerance,
                        tolerance_below=self._joint_tolerance,
                        weight=self._constraint_weight,
                    )
                )
            goal.request.goal_constraints.append(constraints)
            goal.request.planner_id = self._planner_id
        except Exception as e:
            Logger.logerr(f"{self._name}: Failed to build action goal: {str(e)}")
            self._return = "param_error"
            return

        self._start_time = self._node.get_clock().now()

        # Check action server availability
        if not self._client.is_available(self._action_topic):
            Logger.logerr(f"{self._name}: Action server '{self._action_topic}' unavailable.")
            self._return = "unavailable"
            return

        # Send goal
        try:
            self._client.send_goal(self._action_topic, goal, wait_duration=self._timeout_sec)
            if self._verbose:
                Logger.loginfo(f"Sent MoveGroup goal to {self._action_topic} for group {self._move_group}")
        except Exception as e:
            Logger.logerr(f"{self._name}: Failed to send goal: {str(e)}")
            self._return = "failed"

    def on_exit(self, userdata):
        """Cancel any active goal on exit."""
        self._cancel_active_goal()
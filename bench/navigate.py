"""Send actual Nav2 action goals, measure motion from Gazebo ground-truth odometry."""

import itertools
import json
import math
import sys
import time
from pathlib import Path

import rclpy
from geometry_msgs.msg import PoseStamped, TransformStamped
from lifecycle_msgs.srv import ChangeState
from nav2_msgs.action import ComputePathToPose, FollowPath
from nav_msgs.msg import OccupancyGrid, Odometry
from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from tf2_ros import TransformBroadcaster

GOALS = {"run": (3.0, 0.0), "north": (3.0, 0.75), "south": (3.0, -0.75)}
BLOCK = (1.2, 1.8, -0.5, 0.5)


def clearance(x, y):
    l, r, b, t = BLOCK
    return math.hypot(max(l - x, 0, x - r), max(b - y, 0, y - t)) - 0.34


class Trial(Node):
    def __init__(self):
        super().__init__("local_nav_test")
        self.route = []
        self.tf = TransformBroadcaster(self)
        self.create_subscription(Odometry, "/odom", self.odom, 50)
        self.map_pub = self.create_publisher(
            OccupancyGrid,
            "/map",
            QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL),
        )
        self.planner = ActionClient(self, ComputePathToPose, "compute_path_to_pose")
        self.controller = ActionClient(self, FollowPath, "follow_path")

    def odom(self, msg):
        p = msg.pose.pose
        t = TransformStamped()
        t.header = msg.header
        t.child_frame_id = "base_link"
        t.transform.translation.x = p.position.x
        t.transform.translation.y = p.position.y
        t.transform.rotation = p.orientation
        self.tf.sendTransform(t)
        self.route.append(
            (
                msg.header.stamp.sec + 1e-9 * msg.header.stamp.nanosec,
                p.position.x,
                p.position.y,
            )
        )

    def wait(self, condition, limit=15):
        stop = time.monotonic() + limit
        while not condition():
            if time.monotonic() > stop:
                raise TimeoutError("Timed out near " + str(self.route[-1:]))
            rclpy.spin_once(self, timeout_sec=0.05)

    def complete(self, future, limit=15):
        self.wait(future.done, limit)
        return future.result()

    def change(self, name, transition):
        client = self.create_client(ChangeState, "/" + name + "/change_state")
        self.wait(client.service_is_ready)
        req = ChangeState.Request()
        req.transition.id = transition
        if not self.complete(client.call_async(req)).success:
            raise RuntimeError((name, transition))
        print(name, transition, flush=True)

    def send_map(self):
        m = OccupancyGrid()
        m.header.frame_id = "odom"
        m.header.stamp = self.get_clock().now().to_msg()
        m.info.resolution = 0.05
        m.info.width = 120
        m.info.height = 100
        m.info.origin.orientation.w = 1.0
        m.info.origin.position.x = -1.5
        m.info.origin.position.y = -2.5
        m.data = [
            100 if 54 <= i < 66 and 40 <= j < 60 else 0
            for j in range(100)
            for i in range(120)
        ]
        self.map_pub.publish(m)

    def action(self, client, goal, limit=15):
        self.wait(client.server_is_ready)
        handle = self.complete(client.send_goal_async(goal))
        if not handle.accepted:
            raise RuntimeError("Nav2 rejected the goal")
        reply = self.complete(handle.get_result_async(), limit)
        if reply.status != 4:
            raise RuntimeError((reply.status, reply.result.error_code, self.route[-1]))
        return reply.result

    def run(self, scenario):
        destination = GOALS[scenario]
        self.wait(lambda: len(self.route) > 10)
        self.send_map()
        for server in ["planner_server", "controller_server"]:
            for state in [1, 3]:
                self.change(server, state)
        start = self.route[-1][0]
        self.wait(lambda: self.route[-1][0] > start + 1.2)
        goal = ComputePathToPose.Goal()
        goal.planner_id = "GridBased"
        goal.goal = PoseStamped()
        goal.goal.header.frame_id = "odom"
        goal.goal.pose.position.x, goal.goal.pose.position.y = destination
        goal.goal.pose.orientation.w = 1.0
        plan = self.action(self.planner, goal).path
        points = [(p.pose.position.x, p.pose.position.y) for p in plan.poses]
        margin = min((clearance(*p) for p in points), default=0.0)
        print("NavFn path", len(points), margin, flush=True)
        if len(points) < 3 or margin <= 0:
            raise RuntimeError("Plan does not clear the obstacle")
        follow = FollowPath.Goal()
        follow.controller_id = "FollowPath"
        follow.goal_checker_id = "goal"
        follow.path = plan
        n = len(self.route) - 1
        self.action(self.controller, follow, 65)
        end = self.route[-1][0]
        self.wait(lambda: self.route[-1][0] > end + 0.65)
        samples = self.route[n:]
        path = [(x, y) for t, x, y in samples]

        def length(pts):
            return sum(math.dist(a, b) for a, b in itertools.pairwise(pts))

        report = {
            "goal": destination,
            "block": BLOCK,
            "plan": points,
            "actual": path,
            "times": [t - samples[0][0] for t, _, _ in samples],
            "duration": samples[-1][0] - samples[0][0],
            "samples": len(path),
            "goal_error": math.dist(path[-1], destination),
            "clearance": min(clearance(*p) for p in path),
            "planned_length": length(points),
            "actual_length": length(path),
        }
        print(
            {k: v for k, v in report.items() if k not in ("plan", "actual", "times")},
            flush=True,
        )
        if not (report["goal_error"] < 0.15 and report["clearance"] > 0):
            raise RuntimeError("Insufficient clearance or missed final position")
        out = Path(__file__).with_name("gazebo_" + scenario + ".json")
        out.write_text(json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    rclpy.init(args=["--ros-args", "-p", "use_sim_time:=true"])
    trial = Trial()
    try:
        trial.run(sys.argv[1])
    finally:
        trial.destroy_node()
        rclpy.shutdown()

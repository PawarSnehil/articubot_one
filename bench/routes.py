"""Plot the measured Gazebo tracks in metres. No ROS installation needed."""

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def panel(key, title, x, color):
    run = json.loads((HERE / f"gazebo_{key}.json").read_text())
    points = run["actual"]
    assert len(points) == run["samples"] == len(run["times"])
    error = math.dist(points[-1][:2], run["goal"])
    assert abs(error - run["goal_error"]) < 1e-5 and error < 0.15
    assert run["clearance"] > 0

    def path(coords):
        return " ".join(f"{40 + a[0] * 78:.1f},{200 - a[1] * 78:.1f}" for a in coords)

    block = run["block"]
    assert block == [1.2, 1.8, -0.5, 0.5]
    return f"""<g transform="translate({x},0)">
    <text x="23" y="38" font-size="20" font-weight="bold">{title}</text>
    <rect x="19" y="58" width="277" height="284" rx="6" fill="url(#grid)"/>
    <rect x="133.6" y="161" width="46.8" height="78" rx="2" fill="#aab9b6"/>
    <polyline points="{path(run["plan"])}" stroke="#758881" stroke-width="5" stroke-dasharray="5 5" fill="none"/>
    <polyline points="{path(points)}" stroke="{color}" stroke-width="2.8" fill="none"/>
    <circle cx="40" cy="200" r="5" fill="{color}"/>
    <circle cx="274" cy="{200 - run["goal"][1] * 78}" r="6" fill="none" stroke="{color}" stroke-width="2"/>
    <text x="23" y="374">{run["actual_length"]:.2f} m travelled</text>
    <text x="23" y="400" fill="{color}" font-weight="bold">{100 * error:.1f} cm from goal</text></g>"""


def main():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 430" font-family="Arial,sans-serif" font-size="17" fill="#193536">
    <defs><pattern id="grid" width="39" height="39" patternUnits="userSpaceOnUse"><path d="M39 0H0V39" fill="none" stroke="#cfdbd4"/></pattern></defs>
    <rect width="960" height="430" fill="#f4f6f0"/>"""
    svg += panel("run", "Centre", 4, "#06685c")
    svg += panel("north", "North", 322, "#3654a0")
    svg += panel("south", "South", 640, "#a6491f")
    (HERE / "routes.svg").write_text(svg + "</svg>\n", encoding="utf8")


if __name__ == "__main__":
    main()

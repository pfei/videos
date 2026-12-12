from __future__ import annotations

import numpy as np
from manimlib import (
    BLUE_D,
    DOWN,
    GREEN_A,
    GREEN_C,
    GREEN_D,
    GREY_B,
    LEFT,
    ORANGE,
    RIGHT,
    UP,
    WHITE,
    YELLOW,
    Circle,
    DashedVMobject,
    FadeIn,
    FadeOut,
    Indicate,
    Line,
    Polygon,
    Scene,
    ShowCreation,
    Tex,
    Text,
    Transform,
    VGroup,
    Write,
)
from numpy.typing import NDArray

type Vec3 = NDArray[np.float64]
type Edge = tuple[str, str]
type DistanceMap = dict[str, int]


class CenterVsMedianDemo(Scene):
    def construct(self) -> None:
        title = Text("Graph Theory: Center vs. Median", font_size=40).to_edge(
            UP, buff=0.4
        )
        subtitle = Text(
            "Why minimizing the worst-case distance "
            "differs from minimizing total distance",
            font_size=22,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.15)
        self.play(Write(title), FadeIn(subtitle, shift=UP * 0.2))
        self.wait(0.5)

        coords: dict[str, Vec3] = {
            "A": np.array([-3.2, 1.3, 0.0], dtype=np.float64),
            "B": np.array([-4.7, -0.2, 0.0], dtype=np.float64),
            "C": np.array([-3.2, -1.7, 0.0], dtype=np.float64),
            "D": np.array([-1.7, -0.2, 0.0], dtype=np.float64),
            "E": np.array([0.8, -0.2, 0.0], dtype=np.float64),
            "F": np.array([3.3, -0.2, 0.0], dtype=np.float64),
        }

        edges_list: list[Edge] = [
            ("A", "B"),
            ("A", "C"),
            ("A", "D"),
            ("B", "C"),
            ("B", "D"),
            ("C", "D"),
            ("D", "E"),
            ("E", "F"),
        ]

        edges = VGroup(
            *(
                Line(coords[u], coords[v], stroke_width=3, color=GREY_B)
                for u, v in edges_list
            )
        )

        nodes: dict[str, Circle] = {}
        nodes_group = VGroup()
        for name, pos in coords.items():
            circle = Circle(
                radius=0.36,
                fill_color=BLUE_D,
                fill_opacity=1.0,
                stroke_color=WHITE,
                stroke_width=2.5,
            ).move_to(pos)
            label = Text(name, font_size=26, color=WHITE).move_to(pos)
            nodes[name] = circle
            nodes_group.add(VGroup(circle, label))

        self.play(ShowCreation(edges), run_time=1.2)
        self.play(FadeIn(nodes_group, scale=0.8), run_time=0.8)
        self.wait(0.5)

        dist_d: DistanceMap = {"A": 1, "B": 1, "C": 1, "D": 0, "E": 1, "F": 2}
        dist_e: DistanceMap = {"A": 2, "B": 2, "C": 2, "D": 1, "E": 0, "F": 1}

        def create_dist_badges(dist_dict: DistanceMap, color: str) -> VGroup:
            badges = VGroup()
            for name, dist in dist_dict.items():
                offset: Vec3 = (
                    DOWN * 0.62 if name in {"C", "D", "E", "F"} else UP * 0.62
                )
                if name == "B":
                    offset = LEFT * 0.68
                badge = Tex(f"d={dist}", font_size=24, color=color).move_to(
                    coords[name] + offset
                )
                badges.add(badge)
            return badges

        step_text = Text(
            "Step 1: Distances from node D", font_size=26, color=GREEN_C
        ).to_edge(DOWN, buff=1.1)
        badges_d = create_dist_badges(dist_d, GREEN_C)
        stats_d = Tex(
            r"\text{Node D:} \quad \text{Eccentricity (max)} = 2 \quad | \quad \text{Total Sum} = 1+1+1+0+1+2 = 6",
            font_size=28,
            color=GREEN_C,
        ).to_edge(DOWN, buff=0.45)

        self.play(
            nodes["D"].animate.set_fill(GREEN_D),
            Write(step_text),
            FadeIn(badges_d),
        )
        self.play(Write(stats_d))
        self.wait(1.5)

        step_text_e = Text(
            "Step 2: Distances from node E", font_size=26, color=ORANGE
        ).to_edge(DOWN, buff=1.1)
        badges_e = create_dist_badges(dist_e, ORANGE)
        stats_e = Tex(
            r"\text{Node E:} \quad \text{Eccentricity (max)} = 2 \quad | \quad \text{Total Sum} = 2+2+2+1+0+1 = 8",
            font_size=28,
            color=ORANGE,
        ).to_edge(DOWN, buff=0.45)

        self.play(
            FadeOut(badges_d),
            Transform(step_text, step_text_e),
            Transform(stats_d, stats_e),
            nodes["E"].animate.set_fill(ORANGE),
        )
        self.play(FadeIn(badges_e))
        self.wait(1.5)

        clique_box = DashedVMobject(
            Polygon(
                coords["A"] + UP * 0.55,
                coords["D"] + RIGHT * 0.55,
                coords["C"] + DOWN * 0.55,
                coords["B"] + LEFT * 0.55,
                color=YELLOW,
            ),
            num_dashes=32,
        )
        clique_note = (
            Text(
                "Dense cluster {A, B, C}: distance 1 from D, but distance 2 from E",
                font_size=22,
                color=YELLOW,
            )
            .next_to(clique_box, UP, buff=0.15)
            .shift(RIGHT * 0.8)
        )

        self.play(ShowCreation(clique_box), FadeIn(clique_note))
        self.wait(1.5)

        self.play(FadeOut(badges_e), FadeOut(step_text), FadeOut(stats_d))
        verdict = (
            VGroup(
                Text(
                    "Centers (min max-distance = 2):  D and E",
                    font_size=26,
                    color=WHITE,
                ),
                Text(
                    "Unique Median (min sum = 6):      D only",
                    font_size=26,
                    color=GREEN_C,
                ),
            )
            .arrange(DOWN, aligned_edge=LEFT, buff=0.18)
            .to_edge(DOWN, buff=0.4)
        )

        self.play(
            Write(verdict),
            Indicate(nodes["D"], color=GREEN_A, scale_factor=1.2),
            Indicate(nodes["E"], color=ORANGE, scale_factor=1.15),
        )
        self.wait(3)

# Run from videos/:
# 1. French:
# DEMO_LANG=fr uv run manimgl _2026/graph_theory/demo_center_median.py \
#    CenterVsMedianDemo
# 2. Default (=en):
# uv run manimgl _2026/graph_theory/demo_center_median.py CenterVsMedianDemo
# 3. English:
# DEMO_LANG=en uv run manimgl _2026/graph_theory/demo_center_median.py \
#    CenterVsMedianDemo
#
# Interactive IPython session after construct():
# DEMO_EMBED=1 DEMO_LANG=en uv run manimgl _2026/graph_theory/demo_center_median.py \
#    CenterVsMedianDemo
#
# Write video file:
# DEMO_LANG=en uv run manimgl _2026/graph_theory/demo_center_median.py \
#     CenterVsMedianDemo -w

from __future__ import annotations

import os
from typing import Literal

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

# WAIT_SHORT = 0.5
# WAIT_LONG = 1.5

WAIT_SHORT = 3
WAIT_LONG = 5

type Vec3 = NDArray[np.float64]
type Edge = tuple[str, str]
type DistanceMap = dict[str, int]
type Lang = Literal["en", "fr"]

COORDS: dict[str, Vec3] = {
    "A": np.array([-3.2, 1.3, 0.0], dtype=np.float64),
    "B": np.array([-4.7, -0.2, 0.0], dtype=np.float64),
    "C": np.array([-3.2, -1.7, 0.0], dtype=np.float64),
    "D": np.array([-1.7, -0.2, 0.0], dtype=np.float64),
    "E": np.array([0.8, -0.2, 0.0], dtype=np.float64),
    "F": np.array([3.3, -0.2, 0.0], dtype=np.float64),
}

EDGES: list[Edge] = [
    ("A", "B"),
    ("A", "C"),
    ("A", "D"),
    ("B", "C"),
    ("B", "D"),
    ("C", "D"),
    ("D", "E"),
    ("E", "F"),
]

DISTANCES: dict[str, DistanceMap] = {
    "D": {"A": 1, "B": 1, "C": 1, "D": 0, "E": 1, "F": 2},
    "E": {"A": 2, "B": 2, "C": 2, "D": 1, "E": 0, "F": 1},
}

TRANSLATIONS: dict[Lang, dict[str, str]] = {
    "en": {
        "title": "Graph Theory: Center vs. Median",
        "subtitle": (
            "Why minimizing the worst-case distance "
            "differs from minimizing total distance"
        ),
        "step_d": "Step 1: Distances from node D",
        "stats_d": (
            r"\text{Node D:} \quad \text{Eccentricity (max)} = 2 "
            r"\quad | \quad \text{Total Sum} = 1+1+1+0+1+2 = 6"
        ),
        "step_e": "Step 2: Distances from node E",
        "stats_e": (
            r"\text{Node E:} \quad \text{Eccentricity (max)} = 2 "
            r"\quad | \quad \text{Total Sum} = 2+2+2+1+0+1 = 8"
        ),
        "clique_note": (
            "Dense cluster {A, B, C}: distance 1 from D, but distance 2 from E"
        ),
        "centers": "Centers (min max-distance = 2):  D and E",
        "median": "Unique Median (min sum = 6):      D only",
    },
    "fr": {
        "title": "Théorie des graphes : centre vs médiane",
        "subtitle": (
            "Pourquoi minimiser la distance maximale "
            "diffère de minimiser la distance totale"
        ),
        "step_d": "Étape 1 : distances depuis le sommet D",
        "stats_d": (
            r"\text{Sommet D :} \quad \text{Excentricité (max)} = 2 "
            r"\quad | \quad \text{Somme totale} = 1+1+1+0+1+2 = 6"
        ),
        "step_e": "Étape 2 : distances depuis le sommet E",
        "stats_e": (
            r"\text{Sommet E :} \quad \text{Excentricité (max)} = 2 "
            r"\quad | \quad \text{Somme totale} = 2+2+2+1+0+1 = 8"
        ),
        "clique_note": (
            "Cluster dense {A, B, C} : distance 1 de D, mais distance 2 de E"
        ),
        "centers": "Centres (distance max min = 2) :  D et E",
        "median": "Médiane unique (somme min = 6) :  D uniquement",
    },
}


def get_lang() -> Lang:
    value = os.environ.get("DEMO_LANG", "en").strip().lower()
    return "fr" if value == "fr" else "en"


def build_graph() -> tuple[VGroup, dict[str, Circle], VGroup]:
    edges = VGroup(
        *(Line(COORDS[u], COORDS[v], stroke_width=3, color=GREY_B) for u, v in EDGES)
    )

    nodes: dict[str, Circle] = {}
    nodes_group = VGroup()
    for name, pos in COORDS.items():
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

    return edges, nodes, nodes_group


def build_distance_badges(dist_dict: DistanceMap, color: str) -> VGroup:
    badges = VGroup()
    for name, dist in dist_dict.items():
        offset: Vec3 = DOWN * 0.62 if name in {"C", "D", "E", "F"} else UP * 0.62
        if name == "B":
            offset = LEFT * 0.68
        badge = Tex(f"d={dist}", font_size=24, color=color).move_to(
            COORDS[name] + offset
        )
        badges.add(badge)
    return badges


class CenterVsMedianDemo(Scene):
    def construct(self) -> None:
        t = TRANSLATIONS[get_lang()]

        self._intro(t)
        self.wait(WAIT_SHORT)
        edges, nodes, nodes_group = build_graph()
        self._reveal_graph(edges, nodes_group)
        self.wait(WAIT_SHORT)
        badges_e, step_text, stats_d = self._show_distances(t, nodes)
        self._highlight_cluster(t)
        self._show_verdict(t, nodes, badges_e, step_text, stats_d)
        self.wait(WAIT_LONG * 2)
        if os.environ.get("DEMO_EMBED", "0") == "1":
            self.embed()

    def _intro(self, t: dict[str, str]) -> None:
        title = Text(t["title"], font_size=40).to_edge(UP, buff=0.4)
        subtitle = Text(
            t["subtitle"],
            font_size=22,
            color=GREY_B,
        ).next_to(title, DOWN, buff=0.15)
        self.play(Write(title), FadeIn(subtitle, shift=UP * 0.2))

    def _reveal_graph(self, edges: VGroup, nodes_group: VGroup) -> None:
        self.play(ShowCreation(edges), run_time=3)
        self.play(FadeIn(nodes_group, scale=0.8), run_time=3)

    def _show_distances(
        self,
        t: dict[str, str],
        nodes: dict[str, Circle],
    ) -> tuple[VGroup, Text, Tex]:
        step_text = Text(t["step_d"], font_size=26, color=GREEN_C).to_edge(
            DOWN, buff=1.1
        )
        badges_d = build_distance_badges(DISTANCES["D"], GREEN_C)
        stats_d = Tex(
            t["stats_d"],
            font_size=28,
            color=GREEN_C,
        ).to_edge(DOWN, buff=0.45)

        self.play(
            nodes["D"].animate.set_fill(GREEN_D),
            Write(step_text),
            FadeIn(badges_d),
        )
        self.play(Write(stats_d))
        self.wait(WAIT_LONG)

        step_text_e = Text(t["step_e"], font_size=26, color=ORANGE).to_edge(
            DOWN, buff=1.1
        )
        badges_e = build_distance_badges(DISTANCES["E"], ORANGE)
        stats_e = Tex(
            t["stats_e"],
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
        self.wait(WAIT_LONG)

        return badges_e, step_text, stats_d

    def _highlight_cluster(self, t: dict[str, str]) -> None:
        clique_box = DashedVMobject(
            Polygon(
                COORDS["A"] + UP * 0.55,
                COORDS["D"] + RIGHT * 0.55,
                COORDS["C"] + DOWN * 0.55,
                COORDS["B"] + LEFT * 0.55,
                color=YELLOW,
            ),
            num_dashes=32,
        )
        clique_note = (
            Text(
                t["clique_note"],
                font_size=22,
                color=YELLOW,
            )
            .next_to(clique_box, UP, buff=0.15)
            .shift(RIGHT * 0.8)
        )

        self.play(ShowCreation(clique_box), FadeIn(clique_note))
        self.wait(WAIT_LONG)

    def _show_verdict(
        self,
        t: dict[str, str],
        nodes: dict[str, Circle],
        badges_e: VGroup,
        step_text: Text,
        stats_d: Tex,
    ) -> None:
        self.play(FadeOut(badges_e), FadeOut(step_text), FadeOut(stats_d))
        verdict = (
            VGroup(
                Text(t["centers"], font_size=26, color=WHITE),
                Text(t["median"], font_size=26, color=GREEN_C),
            )
            .arrange(DOWN, aligned_edge=LEFT, buff=0.18)
            .to_edge(DOWN, buff=0.4)
        )

        self.play(
            Write(verdict),
            Indicate(nodes["D"], color=GREEN_A, scale_factor=1.2),
            Indicate(nodes["E"], color=ORANGE, scale_factor=1.15),
        )

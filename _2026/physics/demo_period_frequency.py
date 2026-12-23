# Run from videos/:
# DEMO_LANG=fr uv run manimgl _2026/physics/demo_period_frequency.py

from __future__ import annotations

import os
from typing import Literal

import numpy as np
from manimlib import (
    BLUE_C,
    DOWN,
    GREEN_C,
    GREY_B,
    LEFT,
    ORANGE,
    RIGHT,
    UP,
    WHITE,
    YELLOW,
    Axes,
    Circle,
    DashedLine,
    FadeIn,
    FadeOut,
    Line,
    Scene,
    ShowCreation,
    Tex,
    Text,
    UpdateFromAlphaFunc,
    VGroup,
    Write,
)

WAIT_SHORT = 1.5
WAIT_LONG = 3.0

type Lang = Literal["en", "fr"]

HEART_BPM = 120
HEART_FREQ_HZ = HEART_BPM / 60.0  # 2.0 Hz
HEART_PERIOD_S = 1.0 / HEART_FREQ_HZ  # 0.5 s

TRANSLATIONS: dict[Lang, dict[str, str]] = {
    "en": {
        "title": "Period vs. Frequency",
        "subtitle": "Two inverse readings of the same 1-second ruler",
        "def_t": "T (s): duration of one complete cycle",
        "def_f": "f (Hz): number of cycles in 1 second",
        "intuition_f": "How many chunks of length T fit in 1 s?",
        "intuition_t": "Split 1 s into f equal parts",
        "heart_header": "Example: athlete heart at 120 bpm",
        "heart_f": "f = 120 / 60 = 2 Hz",
        "heart_t": "T = 1 / 2 = 0.5 s",
        "ruler_label": "1 s",
        "cycle_label": "T = 0.5 s",
    },
    "fr": {
        "title": "Période et fréquence",
        "subtitle": "Deux lectures inverses sur la même règle d'une seconde",
        "def_t": "T (s) : durée d'un seul motif complet",
        "def_f": "f (Hz) : nombre de motifs en 1 seconde",
        "intuition_f": "Combien de durées T rentrent dans 1 s ?",
        "intuition_t": "Découper 1 s en f parts égales",
        "heart_header": "Exemple : cœur à 120 battements/min",
        "heart_f": "f = 120 / 60 = 2 Hz",
        "heart_t": "T = 1 / 2 = 0,5 s",
        "ruler_label": "1 s",
        "cycle_label": "T = 0,5 s",
    },
}


def get_lang() -> Lang:
    value = os.environ.get("DEMO_LANG", "en").strip().lower()
    return "fr" if value == "fr" else "en"


def pulse(t: float) -> float:
    phase = (t % HEART_PERIOD_S) / HEART_PERIOD_S
    return float(
        np.exp(-((phase - 0.35) ** 2) / 0.015)
        - 0.25 * np.exp(-((phase - 0.7) ** 2) / 0.01)
    )


class PeriodFrequencyDemo(Scene):
    def construct(self) -> None:
        t = TRANSLATIONS[get_lang()]

        header = self._intro(t)
        self.wait(WAIT_SHORT)

        formulas = self._show_formulas(t)
        self.wait(WAIT_SHORT)

        self.play(FadeOut(header), formulas.animate.scale(0.8).to_edge(UP, buff=0.35))
        ruler_group = self._show_one_second_intuition(t, formulas)
        self.wait(WAIT_LONG)

        self._show_heart_example(t, VGroup(formulas, ruler_group))
        self.wait(WAIT_LONG)
        self.embed()

    def _intro(self, t: dict[str, str]) -> VGroup:
        title = Text(t["title"], font_size=40).to_edge(UP, buff=0.45)
        subtitle = Text(t["subtitle"], font_size=22, color=GREY_B).next_to(
            title, DOWN, buff=0.18
        )
        group = VGroup(title, subtitle)
        self.play(Write(title), FadeIn(subtitle, shift=UP * 0.2))
        return group

    def _show_formulas(self, t: dict[str, str]) -> VGroup:
        defs = (
            VGroup(
                Text(t["def_t"], font_size=24, color=BLUE_C),
                Text(t["def_f"], font_size=24, color=GREEN_C),
            )
            .arrange(DOWN, aligned_edge=LEFT, buff=0.16)
            .shift(UP * 0.9)
        )
        eqs = Tex(
            r"f = \frac{1}{T} \qquad T = \frac{1}{f}",
            font_size=36,
            color=YELLOW,
        ).next_to(defs, DOWN, buff=0.4)

        self.play(FadeIn(defs, shift=UP * 0.2))
        self.play(Write(eqs))
        return VGroup(defs, eqs)

    def _show_one_second_intuition(self, t: dict[str, str], formulas: VGroup) -> VGroup:
        ruler_len = 6.0
        y_ruler = 0.2
        start = LEFT * (ruler_len / 2.0) + UP * y_ruler
        end = RIGHT * (ruler_len / 2.0) + UP * y_ruler
        mid = UP * y_ruler

        ruler = Line(start, end, color=WHITE, stroke_width=4)
        left_tick = Line(mid + DOWN * 0.22, mid + UP * 0.22, color=WHITE)
        right_tick = Line(mid + DOWN * 0.22, mid + UP * 0.22, color=WHITE)
        mid_tick = DashedLine(mid + DOWN * 0.35, mid + UP * 0.35, color=GREY_B)
        ruler_tag = Text(t["ruler_label"], font_size=24, color=YELLOW).next_to(
            ruler, UP, buff=0.15
        )

        half = ruler_len / 2.0
        seg1 = Line(
            start + RIGHT * 0.08,
            start + RIGHT * (half - 0.08),
            color=BLUE_C,
            stroke_width=8,
        )
        seg2 = Line(
            mid + RIGHT * 0.08,
            end - RIGHT * 0.08,
            color=GREEN_C,
            stroke_width=8,
        )

        note_f = Text(t["intuition_f"], font_size=24, color=GREEN_C).next_to(
            ruler, DOWN, buff=0.55
        )
        note_t = Text(t["intuition_t"], font_size=24, color=BLUE_C).next_to(
            note_f, DOWN, buff=0.2
        )

        group = VGroup(
            ruler,
            left_tick,
            right_tick,
            mid_tick,
            ruler_tag,
            seg1,
            seg2,
            note_f,
            note_t,
        )
        self.play(
            ShowCreation(ruler),
            FadeIn(left_tick),
            FadeIn(right_tick),
            Write(ruler_tag),
        )
        self.play(ShowCreation(mid_tick), ShowCreation(seg1), ShowCreation(seg2))
        self.play(Write(note_f), Write(note_t))
        return group

    def _show_heart_example(self, t: dict[str, str], previous: VGroup) -> None:
        self.play(FadeOut(previous))

        header = Text(t["heart_header"], font_size=28, color=YELLOW).to_edge(
            UP, buff=0.45
        )

        axes = Axes(
            x_range=(0.0, 2.0, 0.5),
            y_range=(-1.2, 1.4, 1.0),
            axis_config={"include_tip": False},
        )
        axes.set_width(7.8)
        axes.set_height(2.6)
        axes.shift(DOWN * 0.15)

        pts = [axes.c2p(x, pulse(x)) for x in np.linspace(0.0, 2.0, 400)]
        curve = VGroup(
            *(
                Line(pts[i], pts[i + 1], color=ORANGE, stroke_width=3.5)
                for i in range(len(pts) - 1)
            )
        )

        marker = Circle(
            radius=0.11, color=YELLOW, fill_color=ORANGE, fill_opacity=1.0
        ).move_to(axes.c2p(0.0, pulse(0.0)))

        p0 = axes.c2p(0.0, 1.25)
        p1 = axes.c2p(HEART_PERIOD_S, 1.25)
        t_bar = Line(p0, p1, color=BLUE_C, stroke_width=5)
        t_label = Text(t["cycle_label"], font_size=22, color=BLUE_C).next_to(
            t_bar, UP, buff=0.1
        )

        calc_f = Text(t["heart_f"], font_size=26, color=GREEN_C).to_edge(
            DOWN, buff=0.55
        )
        calc_t = Text(t["heart_t"], font_size=26, color=BLUE_C).next_to(
            calc_f, RIGHT, buff=0.9
        )

        self.play(Write(header), ShowCreation(axes), ShowCreation(curve))
        self.play(ShowCreation(t_bar), Write(t_label), FadeIn(marker))
        self.play(Write(calc_f), Write(calc_t))

        def move_marker(mob: Circle, alpha: float) -> None:
            t_val = alpha * 2.0
            mob.move_to(axes.c2p(t_val, pulse(t_val)))

        self.play(UpdateFromAlphaFunc(marker, move_marker), run_time=4.0)

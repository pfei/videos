# Run from videos/:
# DEMO_LANG=fr uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo
# DEMO_LANG=en uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo
# uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo
#   ("en" by default, if no env variable)
#
# Interactive IPython session after construct():
# DEMO_EMBED=1 DEMO_LANG=en uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo
#
# Write video file:
# DEMO_LANG=en uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo -w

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

WAIT_SHORT = 3
WAIT_LONG = 5


type Lang = Literal["en", "fr"]
TRANSLATIONS: dict[Lang, dict[str, str]] = {
    "en": {
        "title": "Period vs. Frequency",
        "subtitle": "How T and f partition the same second",
        "def_t": "T (s): duration of one complete cycle",
        "def_f": "f (Hz): number of cycles in 1 second",
        "ruler_start": "0 s",
        "ruler_end": "1 s",
        "mode_f_header": "From f to T: with f = 4 Hz, divide 1 s into 4 equal parts",
        "mode_f_sub": "Each part has length T = 1 s / 4 = 0.25 s",
        "mode_t_header": "From T to f: count how many chunks of T fit in 1 s",
        "mode_t_sub": "f = 1 s / T  (example shown with f = 4 Hz, T = 0.25 s)",
        "mode_t_calc": "f = 1 / 0.25 = 1 / (1/4) = 4 Hz",
        "part_label": "T = 0.25 s",
        "heart_header": "Example: athlete heart at 120 bpm",
        "axis_x": "t (s)",
        "axis_y_full": "Signal (arbitrary unit)",
        "axis_y": "Signal (a.u.)",
        "heart_f": "f = 120 / 60 = 2 Hz",
        "heart_t": "T = 1 / 2 = 0.5 s",
        "cycle_label": "T = 0.5 s",
        "breath_header": "Example (T > 1 s): calm breathing at 12 breaths/min",
        "breath_t": "T = 60 / 12 = 5 s",
        "breath_f": "f = 1 / 5 = 0.2 Hz",
        "breath_axis_x": "t (s)",
        "breath_axis_y": "Lung volume (a.u.)",
        "breath_cycle_label": "T = 5 s",
    },
    "fr": {
        "title": "Période et fréquence",
        "subtitle": "Comment T et f découpent la même seconde",
        "def_t": "T (s) : durée d'un seul motif complet",
        "def_f": "f (Hz) : nombre de motifs en 1 seconde",
        "ruler_start": "0 s",
        "ruler_end": "1 s",
        "mode_f_header": "De f vers T : pour f = 4 Hz, diviser 1 s en 4 parts égales",
        "mode_f_sub": "Chaque part vaut T = 1 s / 4 = 0,25 s",
        "mode_t_header": "De T vers f : compter combien de durées T tiennent dans 1 s",
        "mode_t_sub": "f = 1 s / T  (exemple illustré avec f = 4 Hz, T = 0,25 s)",
        "mode_t_calc": "f = 1 / 0,25 = 1 / (1/4) = 4 Hz",
        "part_label": "T = 0,25 s",
        "heart_header": "Exemple : cœur à 120 battements/min",
        "axis_x": "t (s)",
        "axis_y_full": "Signal (unité arbitraire)",
        "axis_y": "Signal (u.a.)",
        "heart_f": "f = 120 / 60 = 2 Hz",
        "heart_t": "T = 1 / 2 = 0,5 s",
        "cycle_label": "T = 0,5 s",
        "breath_header": "Exemple (T > 1 s) : respiration calme à 12 cycles/min",
        "breath_t": "T = 60 / 12 = 5 s",
        "breath_f": "f = 1 / 5 = 0,2 Hz",
        "breath_axis_x": "t (s)",
        "breath_axis_y": "Volume pulmonaire (u.a.)",
        "breath_cycle_label": "T = 5 s",
    },
}


def get_lang() -> Lang:
    value = os.environ.get("DEMO_LANG", "en").strip().lower()
    return "fr" if value == "fr" else "en"


def _cycle_fraction(t: float, period_s: float) -> float:
    """Position inside the current cycle, from 0 (start) to 1 (end)."""
    return float((t % period_s) / period_s)


HEART_BPM = 120
HEART_FREQ_HZ = HEART_BPM / 60.0  # 2.0 Hz
HEART_PERIOD_S = 1.0 / HEART_FREQ_HZ  # 0.5 s


def pulse(t: float) -> float:
    # u = 0.35 -> 35% through the beat (peak); u = 0.7 -> 70% (dip).
    # In physics, wave phase is usually phi(t) = 2*pi*t/T + phi_0 (in rad).
    u = _cycle_fraction(t, HEART_PERIOD_S)
    return float(
        np.exp(-((u - 0.35) ** 2) / 0.015) - 0.25 * np.exp(-((u - 0.7) ** 2) / 0.01)
    )


BREATH_CPM = 12
BREATH_FREQ_HZ = BREATH_CPM / 60.0  # 0.2 Hz
BREATH_PERIOD_S = 1.0 / BREATH_FREQ_HZ  # 5.0 s


def breath_volume(t: float) -> float:
    # 2*pi*u sweeps one full turn per cycle; for cosine, this matches
    # cos(2*pi*t/T) with no visible jump on the curve.
    u = _cycle_fraction(t, BREATH_PERIOD_S)
    return float(0.5 - 0.5 * np.cos(2.0 * np.pi * u))


class PeriodFrequencyDemo(Scene):
    def construct(self) -> None:
        t = TRANSLATIONS[get_lang()]

        header = self._intro(t)
        self.wait(WAIT_SHORT)

        formulas = self._show_formulas(t)
        self.wait(WAIT_SHORT)

        self.play(FadeOut(header), formulas.animate.scale(0.75).to_edge(UP, buff=0.3))
        ruler_group = self._show_one_second_intuition(t)
        self.wait(WAIT_LONG)

        heart_group = self._show_heart_example(t, VGroup(formulas, ruler_group))
        self.wait(WAIT_LONG)

        breath_group = self._show_breathing_example(t, heart_group)
        self.wait(WAIT_LONG)

        self.play(FadeOut(breath_group))

        if os.environ.get("DEMO_EMBED", "0") == "1":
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

    def _show_one_second_intuition(self, t: dict[str, str]) -> VGroup:
        n_parts = 4
        ruler_len = 6.8
        y_ruler = 0.25
        start = LEFT * (ruler_len / 2.0) + UP * y_ruler
        end = RIGHT * (ruler_len / 2.0) + UP * y_ruler

        ruler = Line(start, end, color=WHITE, stroke_width=4)
        left_tick = Line(start + DOWN * 0.24, start + UP * 0.24, color=WHITE)
        right_tick = Line(end + DOWN * 0.24, end + UP * 0.24, color=WHITE)
        start_tag = Text(t["ruler_start"], font_size=22, color=GREY_B).next_to(
            left_tick, DOWN, buff=0.14
        )
        end_tag = Text(t["ruler_end"], font_size=22, color=YELLOW).next_to(
            right_tick, DOWN, buff=0.14
        )

        base_ruler = VGroup(ruler, left_tick, right_tick, start_tag, end_tag)
        self.play(
            ShowCreation(ruler),
            FadeIn(left_tick),
            FadeIn(right_tick),
            Write(start_tag),
            Write(end_tag),
        )

        # --- Reading 1: 1 s / f -> T (green) ---
        header_f = Text(t["mode_f_header"], font_size=25, color=GREEN_C).next_to(
            ruler, UP, buff=0.65
        )
        sub_f = Text(t["mode_f_sub"], font_size=21, color=GREY_B).next_to(
            ruler, DOWN, buff=0.72
        )

        step = ruler_len / n_parts
        dividers_f = VGroup(
            *(
                DashedLine(
                    start + RIGHT * (i * step) + DOWN * 0.35,
                    start + RIGHT * (i * step) + UP * 0.35,
                    color=GREEN_C,
                )
                for i in range(1, n_parts)
            )
        )
        parts_f = VGroup(
            *(
                Line(
                    start + RIGHT * (i * step + 0.08),
                    start + RIGHT * ((i + 1) * step - 0.08),
                    color=GREEN_C,
                    stroke_width=8,
                )
                for i in range(n_parts)
            )
        )
        first_t_tag = Text(t["part_label"], font_size=22, color=GREEN_C).next_to(
            parts_f[0], UP, buff=0.12
        )

        self.play(Write(header_f), FadeIn(sub_f, shift=UP * 0.15))
        self.play(*(ShowCreation(d) for d in dividers_f), lag_ratio=0.25)
        self.play(
            *(ShowCreation(p) for p in parts_f), Write(first_t_tag), lag_ratio=0.2
        )
        self.wait(WAIT_SHORT)

        # --- Animated transition to Reading 2: how many T in 1 s -> f (blue) ---
        header_t = Text(t["mode_t_header"], font_size=25, color=BLUE_C).move_to(
            header_f
        )
        sub_t = Text(t["mode_t_sub"], font_size=21, color=GREY_B).move_to(sub_f)

        chunks_t = VGroup(
            *(
                Line(
                    start + RIGHT * (i * step + 0.08),
                    start + RIGHT * ((i + 1) * step - 0.08),
                    color=BLUE_C,
                    stroke_width=8,
                )
                for i in range(n_parts)
            )
        )
        counters = VGroup(
            *(
                Text(f"{i + 1}", font_size=22, color=BLUE_C).next_to(
                    chunks_t[i], UP, buff=0.12
                )
                for i in range(n_parts)
            )
        )

        self.play(
            FadeOut(header_f),
            FadeOut(sub_f),
            FadeOut(dividers_f),
            FadeOut(parts_f),
            FadeOut(first_t_tag),
            FadeIn(header_t),
            FadeIn(sub_t),
        )
        for i in range(n_parts):
            self.play(ShowCreation(chunks_t[i]), Write(counters[i]), run_time=0.45)

        first_chunk_highlight = Line(
            start + RIGHT * 0.08,
            start + RIGHT * (step - 0.08),
            color=YELLOW,
            stroke_width=11,
        )
        calc_t = Text(t["mode_t_calc"], font_size=24, color=YELLOW).next_to(
            sub_t, DOWN, buff=0.22
        )
        self.play(ShowCreation(first_chunk_highlight), Write(calc_t), run_time=0.8)

        return VGroup(
            base_ruler,
            header_t,
            sub_t,
            chunks_t,
            counters,
            first_chunk_highlight,
            calc_t,
        )

    def _show_heart_example(self, t: dict[str, str], previous: VGroup) -> VGroup:
        self.play(FadeOut(previous))

        header = Text(t["heart_header"], font_size=32, color=YELLOW).to_edge(
            UP, buff=0.32
        )

        axes = Axes(
            x_range=(0.0, 2.0, 0.5),
            y_range=(-1.2, 1.45, 1.0),
            axis_config={"include_tip": False},
        )
        axes.set_width(12.0)
        axes.set_height(4.7)
        axes.shift(DOWN * 0.1)

        x_label = Text(t["axis_x"], font_size=22, color=GREY_B).next_to(
            axes.x_axis, RIGHT + DOWN * 0.25, buff=0.15
        )

        y_label = Text(t["axis_y_full"], font_size=22, color=GREY_B).next_to(
            axes.y_axis, UP, buff=0.14
        )

        y_label_short = (
            Text(t["axis_y"], font_size=22, color=GREY_B)
            .move_to(y_label)
            .align_to(y_label, LEFT)
        )

        pts = [axes.c2p(x, pulse(x)) for x in np.linspace(0.0, 2.0, 400)]
        curve = VGroup(
            *(
                Line(pts[i], pts[i + 1], color=ORANGE, stroke_width=4.5)
                for i in range(len(pts) - 1)
            )
        )

        marker = Circle(
            radius=0.15, color=YELLOW, fill_color=ORANGE, fill_opacity=1.0
        ).move_to(axes.c2p(0.0, pulse(0.0)))

        p0 = axes.c2p(0.0, 1.32)
        p1 = axes.c2p(HEART_PERIOD_S, 1.32)
        t_bar = Line(p0, p1, color=BLUE_C, stroke_width=6)
        t_label = Text(t["cycle_label"], font_size=24, color=BLUE_C).next_to(
            t_bar, UP, buff=0.12
        )

        calc_f = Text(t["heart_f"], font_size=30, color=GREEN_C).to_edge(
            DOWN, buff=0.35
        )
        calc_t = Text(t["heart_t"], font_size=30, color=BLUE_C).next_to(
            calc_f, RIGHT, buff=1.2
        )

        self.play(
            Write(header),
            ShowCreation(axes),
            FadeIn(x_label),
            FadeIn(y_label),
            ShowCreation(curve),
        )
        self.wait(0.5)
        self.play(
            FadeOut(y_label, shift=UP * 0.1), FadeIn(y_label_short, shift=UP * 0.1)
        )
        self.play(ShowCreation(t_bar), Write(t_label), FadeIn(marker))
        self.play(Write(calc_f), Write(calc_t))

        def move_marker(mob: Circle, alpha: float) -> None:
            t_val = alpha * 2.0
            mob.move_to(axes.c2p(t_val, pulse(t_val)))

        self.play(UpdateFromAlphaFunc(marker, move_marker), run_time=4.0)
        return VGroup(
            header,
            axes,
            x_label,
            y_label_short,
            curve,
            marker,
            t_bar,
            t_label,
            calc_f,
            calc_t,
        )

    def _show_breathing_example(self, t: dict[str, str], previous: VGroup) -> VGroup:
        self.play(FadeOut(previous))

        header = Text(t["breath_header"], font_size=26, color=YELLOW).to_edge(
            UP, buff=0.35
        )

        axes = Axes(
            x_range=(0.0, 10.0, 2.0),
            y_range=(0.0, 1.35, 0.5),
            axis_config={"include_tip": False},
        )
        axes.set_width(10.2)
        axes.set_height(3.5)
        axes.shift(DOWN * 0.15)

        x_label = Text(t["breath_axis_x"], font_size=20, color=GREY_B).next_to(
            axes.x_axis, RIGHT + DOWN * 0.2, buff=0.12
        )
        y_label = Text(t["breath_axis_y"], font_size=20, color=GREY_B).next_to(
            axes.y_axis, UP, buff=0.12
        )

        pts = [axes.c2p(x, breath_volume(x)) for x in np.linspace(0.0, 10.0, 400)]
        curve = VGroup(
            *(
                Line(pts[i], pts[i + 1], color=GREEN_C, stroke_width=4.0)
                for i in range(len(pts) - 1)
            )
        )

        marker = Circle(
            radius=0.13, color=YELLOW, fill_color=GREEN_C, fill_opacity=1.0
        ).move_to(axes.c2p(0.0, breath_volume(0.0)))

        p0 = axes.c2p(0.0, 1.18)
        p1 = axes.c2p(BREATH_PERIOD_S, 1.18)
        t_bar = Line(p0, p1, color=BLUE_C, stroke_width=5)
        t_label = Text(t["breath_cycle_label"], font_size=22, color=BLUE_C).next_to(
            t_bar, UP, buff=0.1
        )

        calc_row = (
            VGroup(
                Text(t["breath_t"], font_size=26, color=BLUE_C),
                Text(t["breath_f"], font_size=26, color=GREEN_C),
            )
            .arrange(RIGHT, buff=1.1)
            .to_edge(DOWN, buff=0.38)
        )
        calc_t, calc_f = calc_row[0], calc_row[1]

        self.play(
            Write(header),
            ShowCreation(axes),
            FadeIn(x_label),
            FadeIn(y_label),
            ShowCreation(curve),
        )
        self.play(ShowCreation(t_bar), Write(t_label), FadeIn(marker))
        self.play(Write(calc_t))
        self.wait(0.8)
        self.play(Write(calc_f))

        def move_marker(mob: Circle, alpha: float) -> None:
            t_val = alpha * 10.0
            mob.move_to(axes.c2p(t_val, breath_volume(t_val)))

        self.play(UpdateFromAlphaFunc(marker, move_marker), run_time=10.0)
        return VGroup(
            header,
            axes,
            x_label,
            y_label,
            curve,
            marker,
            t_bar,
            t_label,
            calc_t,
            calc_f,
        )

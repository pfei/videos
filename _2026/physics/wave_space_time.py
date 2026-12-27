# Run from videos/:
# DEMO_LANG=fr uv run manimgl _2026/physics/wave_space_time.py WaveSpaceTimeDemo
# DEMO_LANG=en uv run manimgl _2026/physics/wave_space_time.py WaveSpaceTimeDemo
# uv run manimgl _2026/physics/wave_space_time.py WaveSpaceTimeDemo
#   ("en" by default, if no env variable)
#
# Standalone part renders:
# DEMO_LANG=fr uv run manimgl _2026/physics/wave_space_time.py \
#   WaveSpaceTimePart1Spatial -w
# DEMO_LANG=fr uv run manimgl _2026/physics/wave_space_time.py \
#   WaveSpaceTimePart2Temporal -w
# DEMO_LANG=fr uv run manimgl _2026/physics/wave_space_time.py \
#   WaveSpaceTimePart3Speed -w
#
# Interactive IPython session after construct():
# DEMO_EMBED=1 DEMO_LANG=en uv run manimgl _2026/physics/wave_space_time.py \
#    WaveSpaceTimeDemo
#
# Write video file:
# DEMO_LANG=en uv run manimgl _2026/physics/wave_space_time.py \
#   WaveSpaceTimeDemo -w

from __future__ import annotations

import os
from typing import Literal

import numpy as np
from manimlib import (
    BLUE_C,
    DOWN,
    LEFT,
    ORANGE,
    RED_C,
    RIGHT,
    TEAL_C,
    UP,
    WHITE,
    YELLOW,
    Axes,
    Brace,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    Line,
    Scene,
    ShowCreation,
    Tex,
    Text,
    UpdateFromAlphaFunc,
    ValueTracker,
    VGroup,
    VMobject,
    Write,
    always_redraw,
)

WAIT_SHORT = 2
WAIT_LONG = 4

AMPLITUDE_CM = 4.0
AMPLITUDE_VISUAL = 0.8
WAVELENGTH_M = 2.0
PERIOD_S = 0.5
FREQUENCY_HZ = 1.0 / PERIOD_S  # 2.0 Hz
SPEED_MS = WAVELENGTH_M / PERIOD_S  # 4.0 m/s
# BUOY_X_M = 0.0
BUOY_X_M = 2.0


type Lang = Literal["en", "fr"]
TRANSLATIONS: dict[Lang, dict[str, str]] = {
    "en": {
        "title": "Traveling Waves: Space vs. Time",
        "subtitle": "Two complementary cuts of the same wave, linked by speed",
        "spatial_title": r"\text{Spatial profile } y(x)\ (\text{fixed } t)",
        "temporal_title": "Temporal profile y(t) — fixed x (buoy)",
        "speed_title": "Wave speed bridges space and time",
        "axis_x": "x (m)",
        "axis_t": "t (s)",
        "axis_y": "y (cm)",
        "lambda_label": r"\lambda = 2.0\text{ m}",
        "period_label": r"T = 0.5\text{ s}",
        "amplitude_note": "A = 4 cm (amplitude, same in both views)",
        "speed_formula": (
            r"v = \frac{\lambda}{T} = \lambda f = "
            r"\frac{2.0}{0.5} = 4.0\text{ m/s}"
        ),
        "snapshot_prefix": "fixed t, shot",
        "decimal_sep": ".",
        "film_note": "A film: y(x, t), space and time together",
    },
    "fr": {
        "title": "Ondes progressives : espace et temps",
        "subtitle": (
            "Deux coupes complémentaires d'une même onde, reliées par la "
            "vitesse de propagation (célérité)"
        ),
        "spatial_title": r"\text{Profil spatial } y(x)\ (t\ \text{fixé})",
        "temporal_title": "Profil temporel y(t) — x fixé (bouchon)",
        "speed_title": (
            "La vitesse de propagation (célérité) comme pont entre espace et temps"
        ),
        "axis_x": "x (m)",
        "axis_t": "t (s)",
        "axis_y": "y (cm)",
        "lambda_label": r"\lambda = 2{,}0\text{ m}",
        "period_label": r"T = 0{,}5\text{ s}",
        "amplitude_note": ("A = 4 cm (amplitude, identique dans les deux coupes)"),
        "speed_formula": (
            r"v = \frac{\lambda}{T} = \lambda f = "
            r"\frac{2{,}0}{0{,}5} = 4{,}0\text{ m/s}"
        ),
        "snapshot_prefix": "t fixé, photo",
        "decimal_sep": ",",
        "film_note": "Un film : y(x, t), l'espace et le temps à la fois",
    },
}


def get_lang() -> Lang:
    value = os.environ.get("DEMO_LANG", "en").strip().lower()
    return "fr" if value == "fr" else "en"


def wave_elongation(x: float, t: float) -> float:
    phase = 2.0 * np.pi * (x / WAVELENGTH_M - t / PERIOD_S)
    return float(AMPLITUDE_VISUAL * np.cos(phase))


class _BaseWaveScene(Scene):
    def _finish_or_embed(self) -> None:
        if os.environ.get("DEMO_EMBED", "0") == "1":
            self.embed()

    def _build_spatial_settled(
        self,
        t: dict[str, str],
        time_tracker: ValueTracker,
    ) -> tuple[VGroup, Axes, VMobject]:
        axes_x = Axes(
            x_range=[-4.0, 4.0, 1.0],
            y_range=[-1.5, 1.5, 1.0],
            width=10.5,
            height=3.2,
        ).shift(UP * 1.1)

        label_x = Text(t["axis_x"], font_size=22).next_to(axes_x.x_axis, RIGHT)
        label_y = Text(t["axis_y"], font_size=22).next_to(axes_x.y_axis, UP, buff=0.15)
        title_x = Tex(t["spatial_title"]).scale(0.65).next_to(label_y, UP, buff=0.25)

        prefix = t["snapshot_prefix"]
        sep = t["decimal_sep"]
        fractions = ["0", "T/4", "T/2", "3T/4", "T"]
        colors = [BLUE_C, TEAL_C, YELLOW, ORANGE, RED_C]

        last_idx = len(fractions) - 1
        t_last = last_idx * 0.25 * PERIOD_S
        label_last = (
            f"{prefix} {last_idx + 1}: "
            f"t = {f'{t_last:.3f}'.replace('.', sep)} s "
            f"({fractions[last_idx]})"
        )
        col_last = colors[last_idx]

        current_curve = axes_x.get_graph(
            lambda x, tf=t_last: wave_elongation(x, tf),
            color=col_last,
        )
        current_caption = Text(label_last, font_size=34, color=col_last).next_to(
            axes_x, DOWN, buff=0.55
        )

        p1 = axes_x.c2p(0.0, AMPLITUDE_VISUAL)
        p2 = axes_x.c2p(WAVELENGTH_M, AMPLITUDE_VISUAL)
        brace_lambda = Brace(Line(p1, p2), UP, buff=0.08, color=YELLOW)
        label_lambda = (
            Tex(t["lambda_label"], color=YELLOW)
            .scale(0.75)
            .next_to(brace_lambda, UP, buff=0.05)
        )

        time_tracker.set_value(PERIOD_S)
        group = VGroup(
            axes_x,
            title_x,
            label_x,
            label_y,
            current_curve,
            current_caption,
            brace_lambda,
            label_lambda,
        )
        return group, axes_x, current_curve

    def _build_temporal_settled(
        self,
        t: dict[str, str],
        time_tracker: ValueTracker,
        spatial_group: VGroup,
        axes_x: Axes,
        wave_x: VMobject,
    ) -> tuple[VGroup, VMobject]:
        axes_t = Axes(
            x_range=[0.0, 2.0, 0.5],
            y_range=[-1.5, 1.5, 1.0],
            width=10.5,
            height=2.6,
        ).shift(DOWN * 2.1)

        title_t = Text(t["temporal_title"], font_size=24).next_to(axes_t, UP, buff=0.1)
        label_t = Text(t["axis_t"], font_size=20).next_to(axes_t.x_axis, RIGHT)

        buoy = always_redraw(
            lambda: Dot(
                axes_x.c2p(
                    BUOY_X_M,
                    wave_elongation(BUOY_X_M, time_tracker.get_value()),
                ),
                color=RED_C,
                radius=0.11,
            )
        )

        trace_points: list[np.ndarray] = []
        trace_curve = VMobject(color=RED_C)
        n_samples = 120
        for i in range(n_samples + 1):
            t_cur = (i / n_samples) * 1.5
            y_cur = wave_elongation(BUOY_X_M, t_cur)
            pt = axes_t.c2p(t_cur, y_cur)
            if not trace_points or np.linalg.norm(pt - trace_points[-1]) > 0.02:
                trace_points.append(pt)
        if len(trace_points) >= 2:
            trace_curve.set_points_as_corners(trace_points)

        brace_and_label = VGroup(spatial_group[-2], spatial_group[-1])
        spatial_group.remove(brace_and_label)
        spatial_rest = VGroup(
            axes_x,
            spatial_group[1],
            spatial_group[2],
            spatial_group[3],
            wave_x,
        )
        spatial_rest.scale(0.75).shift(UP * 1.15 + LEFT * 0.4)

        brace_period = Brace(
            Line(
                axes_t.c2p(0.0, AMPLITUDE_VISUAL),
                axes_t.c2p(PERIOD_S, AMPLITUDE_VISUAL),
            ),
            UP,
            buff=0.06,
            color=ORANGE,
        )
        label_period = (
            Tex(t["period_label"], color=ORANGE)
            .scale(0.7)
            .next_to(brace_period, UP, buff=0.04)
        )

        time_tracker.set_value(1.5)
        temporal_group = VGroup(
            axes_t,
            title_t,
            label_t,
            buoy,
            trace_curve,
            brace_period,
            label_period,
        )
        return temporal_group, trace_curve

    def _intro(self, t: dict[str, str]) -> VGroup:
        title = Text(t["title"], font_size=40).to_edge(UP, buff=0.6)
        subtitle = Text(t["subtitle"], font_size=26, color=ORANGE).next_to(
            title, DOWN, buff=0.35
        )
        amp_note = Text(t["amplitude_note"], font_size=24).next_to(
            subtitle, DOWN, buff=0.45
        )
        group = VGroup(title, subtitle, amp_note)
        self.play(Write(title), FadeIn(subtitle, shift=UP * 0.2))
        self.play(FadeIn(amp_note))
        return group

    def _show_spatial_profile(
        self,
        t: dict[str, str],
        time_tracker: ValueTracker,
    ) -> tuple[VGroup, Axes, VMobject]:
        axes_x = Axes(
            x_range=[-4.0, 4.0, 1.0],
            y_range=[-1.5, 1.5, 1.0],
            width=10.5,
            height=3.2,
        ).shift(UP * 1.1)

        label_x = Text(t["axis_x"], font_size=22).next_to(axes_x.x_axis, RIGHT)
        label_y = Text(t["axis_y"], font_size=22).next_to(axes_x.y_axis, UP, buff=0.15)
        title_x = Tex(t["spatial_title"]).scale(0.65).next_to(label_y, UP, buff=0.25)

        prefix = t["snapshot_prefix"]
        sep = t["decimal_sep"]
        fractions = ["0", "T/4", "T/2", "3T/4", "T"]
        colors = [BLUE_C, TEAL_C, YELLOW, ORANGE, RED_C]

        snapshots = [
            (
                t_s := idx * 0.25 * PERIOD_S,
                f"{prefix} {idx + 1}: t = {f'{t_s:.3f}'.replace('.', sep)} s ({frac})",
                col,
            )
            for idx, (frac, col) in enumerate(zip(fractions, colors))
        ]

        t0, label0, col0 = snapshots[0]
        current_curve = axes_x.get_graph(
            lambda x, tf=t0: wave_elongation(x, tf),
            color=col0,
        )
        current_caption = Text(label0, font_size=34, color=col0).next_to(
            axes_x, DOWN, buff=0.55
        )

        p1 = axes_x.c2p(0.0, AMPLITUDE_VISUAL)
        p2 = axes_x.c2p(WAVELENGTH_M, AMPLITUDE_VISUAL)
        brace_lambda = Brace(Line(p1, p2), UP, buff=0.08, color=YELLOW)
        label_lambda = (
            Tex(t["lambda_label"], color=YELLOW)
            .scale(0.75)
            .next_to(brace_lambda, UP, buff=0.05)
        )

        self.play(
            ShowCreation(axes_x),
            FadeIn(title_x),
            Write(label_x),
            Write(label_y),
        )
        self.play(FadeIn(current_curve), FadeIn(current_caption))
        self.play(GrowFromCenter(brace_lambda), Write(label_lambda))
        self.wait(WAIT_SHORT + 1.5)

        for t_fixed, label_txt, col in snapshots[1:]:
            next_curve = axes_x.get_graph(
                lambda x, tf=t_fixed: wave_elongation(x, tf),
                color=col,
            )
            next_caption = Text(label_txt, font_size=34, color=col).next_to(
                axes_x, DOWN, buff=0.55
            )
            self.play(
                FadeOut(current_curve),
                FadeOut(current_caption),
                FadeIn(next_curve),
                FadeIn(next_caption),
                run_time=0.45,
            )
            current_curve = next_curve
            current_caption = next_caption
            self.wait(WAIT_SHORT + 1.5)

        time_tracker.set_value(PERIOD_S)
        group = VGroup(
            axes_x,
            title_x,
            label_x,
            label_y,
            current_curve,
            current_caption,
            brace_lambda,
            label_lambda,
        )
        return group, axes_x, current_curve

    def _show_temporal_profile(
        self,
        t: dict[str, str],
        time_tracker: ValueTracker,
        spatial_group: VGroup,
        axes_x: Axes,
        wave_x: VMobject,
    ) -> tuple[VGroup, VMobject]:
        axes_t = Axes(
            x_range=[0.0, 2.0, 0.5],
            y_range=[-1.5, 1.5, 1.0],
            width=10.5,
            height=2.6,
        ).shift(DOWN * 2.1)

        title_t = Text(t["temporal_title"], font_size=24).next_to(axes_t, UP, buff=0.1)
        label_t = Text(t["axis_t"], font_size=20).next_to(axes_t.x_axis, RIGHT)

        buoy = always_redraw(
            lambda: Dot(
                axes_x.c2p(
                    BUOY_X_M,
                    wave_elongation(BUOY_X_M, time_tracker.get_value()),
                ),
                color=RED_C,
                radius=0.11,
            )
        )

        trace_points: list[np.ndarray] = []
        trace_curve = VMobject(color=RED_C)

        def _append_sample(t_cur: float) -> None:
            y_cur = wave_elongation(BUOY_X_M, t_cur)
            pt = axes_t.c2p(t_cur, y_cur)
            if not trace_points or np.linalg.norm(pt - trace_points[-1]) > 0.02:
                trace_points.append(pt)
            if len(trace_points) >= 2:
                trace_curve.set_points_as_corners(trace_points)

        brace_and_label = VGroup(spatial_group[-2], spatial_group[-1])
        spatial_rest = VGroup(
            axes_x,
            spatial_group[1],
            spatial_group[2],
            spatial_group[3],
            wave_x,
        )

        self.play(
            FadeOut(brace_and_label),
            spatial_rest.animate.scale(0.75).shift(UP * 1.15 + LEFT * 0.4),
            ShowCreation(axes_t),
            Write(title_t),
            Write(label_t),
            FadeIn(buoy),
        )

        time_tracker.set_value(0.0)
        trace_points.clear()
        self.add(trace_curve)

        def _on_alpha(mob: VMobject, alpha: float) -> None:
            t_cur = alpha * 1.5
            time_tracker.set_value(t_cur)
            _append_sample(t_cur)

        self.play(
            UpdateFromAlphaFunc(trace_curve, _on_alpha),
            run_time=4.5,
            rate_func=lambda s: s,
        )

        brace_period = Brace(
            Line(
                axes_t.c2p(0.0, AMPLITUDE_VISUAL),
                axes_t.c2p(PERIOD_S, AMPLITUDE_VISUAL),
            ),
            UP,
            buff=0.06,
            color=ORANGE,
        )
        label_period = (
            Tex(t["period_label"], color=ORANGE)
            .scale(0.7)
            .next_to(brace_period, UP, buff=0.04)
        )
        self.play(GrowFromCenter(brace_period), Write(label_period))

        temporal_group = VGroup(
            axes_t,
            title_t,
            label_t,
            buoy,
            trace_curve,
            brace_period,
            label_period,
        )
        return temporal_group, trace_curve

    def _show_speed_bridge(
        self,
        t: dict[str, str],
        time_tracker: ValueTracker,
    ) -> VGroup:
        time_tracker.set_value(0.0)
        sep = t["decimal_sep"]

        title_v = Text(t["speed_title"], font_size=26).to_edge(UP, buff=0.3)
        film_note = Text(t["film_note"], font_size=24, color=ORANGE).next_to(
            title_v, DOWN, buff=0.2
        )
        axes_v = Axes(
            x_range=[-4.0, 4.0, 1.0],
            y_range=[-1.5, 1.5, 1.0],
            width=10.5,
            height=3.2,
        ).shift(UP * 0.65)
        label_x = Text(t["axis_x"], font_size=22).next_to(axes_v.x_axis, RIGHT)
        label_y = (
            Text(t["axis_y"], font_size=22).next_to(axes_v.y_axis, LEFT).shift(UP * 1.3)
        )

        wave_v = always_redraw(
            lambda: axes_v.get_graph(
                lambda x: wave_elongation(x, time_tracker.get_value()),
                color=TEAL_C,
            )
        )
        buoy_line = DashedLine(
            axes_v.c2p(BUOY_X_M, -1.3),
            axes_v.c2p(BUOY_X_M, 1.3),
            stroke_width=2,
        )
        buoy = always_redraw(
            lambda: Dot(
                axes_v.c2p(
                    BUOY_X_M, wave_elongation(BUOY_X_M, time_tracker.get_value())
                ),
                fill_color=RED_C,
                radius=0.11,
            )
        )
        crest = always_redraw(
            lambda: Dot(
                axes_v.c2p(SPEED_MS * time_tracker.get_value(), AMPLITUDE_VISUAL),
                fill_color=YELLOW,
                radius=0.08,
            )
        )
        # trait qui grandit derrière la crête
        path = always_redraw(
            lambda: Line(
                axes_v.c2p(0.0, AMPLITUDE_VISUAL),
                axes_v.c2p(
                    max(SPEED_MS * time_tracker.get_value(), 0.001), AMPLITUDE_VISUAL
                ),
                color=YELLOW,
                stroke_width=6,
            )
        )
        chrono = always_redraw(
            lambda: Text(
                f"t = {time_tracker.get_value():.3f} s".replace(".", sep),
                font_size=30,
                color=ORANGE,
            ).next_to(axes_v, DOWN, buff=0.2)
        )

        self.play(ShowCreation(axes_v), Write(title_v), Write(label_x), Write(label_y))
        self.play(FadeIn(film_note), FadeIn(wave_v), FadeIn(buoy_line))
        self.add(path, buoy, crest, chrono)
        self.wait(WAIT_SHORT)
        self.play(
            time_tracker.animate.set_value(PERIOD_S),
            run_time=4.0,
            rate_func=lambda s: s,
        )
        for mob in (wave_v, buoy, crest, path, chrono):
            mob.clear_updaters()
        self.wait(WAIT_SHORT)

        # la distance parcourue : lambda
        brace = Brace(path, UP, buff=0.12, color=YELLOW)
        label_lambda = (
            Tex(t["lambda_label"], color=YELLOW)
            .scale(0.75)
            .next_to(brace, UP, buff=0.05)
        )
        self.play(GrowFromCenter(brace), Write(label_lambda))
        self.wait(WAIT_SHORT)

        # la durée : T
        period = Tex(t["period_label"], color=ORANGE).next_to(axes_v, DOWN, buff=0.2)
        self.play(FadeOut(chrono), FadeIn(period))
        self.wait(WAIT_SHORT)

        # le calcul
        formula = Tex(t["speed_formula"]).scale(0.95).to_edge(DOWN, buff=0.65)
        self.play(Write(formula))

        return VGroup(
            title_v,
            film_note,
            axes_v,
            label_x,
            label_y,
            wave_v,
            buoy_line,
            buoy,
            crest,
            path,
            brace,
            label_lambda,
            period,
            formula,
        )


class WaveSpaceTimePart1Spatial(_BaseWaveScene):
    def construct(self) -> None:
        t = TRANSLATIONS[get_lang()]
        time_tracker = ValueTracker(0.0)

        self._show_spatial_profile(t, time_tracker)
        self.wait(WAIT_SHORT)
        self._finish_or_embed()


class WaveSpaceTimePart2Temporal(_BaseWaveScene):
    def construct(self) -> None:
        t = TRANSLATIONS[get_lang()]
        time_tracker = ValueTracker(0.0)

        spatial_group, axes_x, wave_x = self._build_spatial_settled(t, time_tracker)
        self.add(spatial_group)

        # self.wait(2 * WAIT_LONG)

        spatial_group.remove(wave_x)
        self.remove(wave_x)

        caption = spatial_group[4]
        spatial_group.remove(caption)
        self.play(FadeOut(caption))

        moving_wave_x = always_redraw(
            lambda: axes_x.get_graph(
                lambda x: wave_elongation(x, time_tracker.get_value()),
                color=RED_C,
            )
        )

        buoy_line = always_redraw(
            lambda: DashedLine(
                axes_x.c2p(BUOY_X_M, -1.3),
                axes_x.c2p(BUOY_X_M, 1.3),
                color=WHITE,
                stroke_width=2,
            )
        )
        self.add(buoy_line)

        self.add(moving_wave_x)

        self._show_temporal_profile(
            t, time_tracker, spatial_group, axes_x, moving_wave_x
        )
        self.wait(WAIT_LONG)
        self._finish_or_embed()


class WaveSpaceTimePart3Speed(_BaseWaveScene):
    def construct(self) -> None:
        t = TRANSLATIONS[get_lang()]
        time_tracker = ValueTracker(0.0)

        self._show_speed_bridge(t, time_tracker)
        self.wait(WAIT_LONG)
        self._finish_or_embed()


class WaveSpaceTimeDemo(_BaseWaveScene):
    def construct(self) -> None:
        t = TRANSLATIONS[get_lang()]
        time_tracker = ValueTracker(0.0)

        # Introduction
        header = self._intro(t)
        self.wait(2 * WAIT_LONG)
        self.play(FadeOut(header))

        # Partie 1 : y(x), des photos à t fixé
        spatial_group, axes_x, wave_x = self._show_spatial_profile(t, time_tracker)
        self.wait(2 * WAIT_LONG)

        # Transition : la photo devient une onde qui avance
        spatial_group.remove(wave_x)
        self.remove(wave_x)

        caption = spatial_group[4]
        spatial_group.remove(caption)
        self.play(FadeOut(caption))

        moving_wave_x = always_redraw(
            lambda: axes_x.get_graph(
                lambda x: wave_elongation(x, time_tracker.get_value()),
                color=RED_C,
            )
        )
        buoy_line = always_redraw(
            lambda: DashedLine(
                axes_x.c2p(BUOY_X_M, -1.3),
                axes_x.c2p(BUOY_X_M, 1.3),
                color=WHITE,
                stroke_width=2,
            )
        )
        self.add(buoy_line, moving_wave_x)

        # Partie 2 : y(t) à x fixé
        temporal_group, _ = self._show_temporal_profile(
            t, time_tracker, spatial_group, axes_x, moving_wave_x
        )
        self.wait(WAIT_LONG)

        # Effacement des deux graphes
        spatial_rest = VGroup(*spatial_group[:4], moving_wave_x, buoy_line)
        spatial_rest.clear_updaters()
        temporal_group.clear_updaters()
        self.play(FadeOut(spatial_rest), FadeOut(temporal_group))

        # Partie 3 : la célérité
        speed_group = self._show_speed_bridge(t, time_tracker)
        self.wait(WAIT_LONG)
        self.play(FadeOut(speed_group))
        self._finish_or_embed()

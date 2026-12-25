🌐 **English** | [Français](README.fr.md)

# ManimGL Animations

Source code for mathematical and computer science animations built with [ManimGL](https://github.com/3b1b/manim).

## Setup

The full setup and workflow (tmux-oriented on Debian) are documented in my [blog post](https://pfei.net/blog/manimgl-workflow-debian).

Scenes guard `self.embed()` behind `DEMO_EMBED=1` so default runs and video exports do not block in IPython:

```bash
# Default run (EN, no IPython shell):
uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo

# French:
DEMO_LANG=fr uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo

# Interactive IPython session after construct():
DEMO_EMBED=1 DEMO_LANG=en uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo

# Write video file:
DEMO_LANG=en uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo -w
```

## Structure

Animations are organized chronologically by year (`_2026/`, etc.), following the structure of [3b1b/videos](https://github.com/3b1b/videos).

## Animations

| Topic                          | Script                                                                                 |
| :----------------------------- | :------------------------------------------------------------------------------------- |
| Graph Theory — Center & Median | [`_2026/graph_theory/demo_center_median.py`](_2026/graph_theory/demo_center_median.py) |
| Physics — Period & Frequency   | [`_2026/physics/demo_period_frequency.py`](_2026/physics/demo_period_frequency.py)     |

______________________________________________________________________

Copyright © 2026 Pierre Feilles

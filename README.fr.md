🌐 [English](README.md) | **Français**

# Animations ManimGL

Code source d'animations mathématiques et informatiques réalisées avec [ManimGL](https://github.com/3b1b/manim).

## Installation

L'installation complète et le workflow (orientés tmux sur Debian) sont détaillés dans mon [billet de blog](https://pfei.net/blog/manimgl-workflow-debian).

Les scènes protègent `self.embed()` derrière `DEMO_EMBED=1` afin que les exécutions par défaut et les exports vidéo ne bloquent pas dans IPython :

```bash
# Exécution par défaut (EN, sans shell IPython) :
uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo

# Français :
DEMO_LANG=fr uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo

# Session IPython interactive après construct() :
DEMO_EMBED=1 DEMO_LANG=en uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo

# Export vidéo :
DEMO_LANG=en uv run manimgl _2026/physics/demo_period_frequency.py PeriodFrequencyDemo -w
```

## Structure

Les animations sont organisées par année (`_2026/`, etc.), sur le modèle du dépôt [3b1b/videos](https://github.com/3b1b/videos).

## Animations

| Sujet                                   | Script                                                                                 |
| :-------------------------------------- | :------------------------------------------------------------------------------------- |
| Théorie des graphes — Centre et médiane | [`_2026/graph_theory/demo_center_median.py`](_2026/graph_theory/demo_center_median.py) |
| Physique — Période et fréquence         | [`_2026/physics/demo_period_frequency.py`](_2026/physics/demo_period_frequency.py)     |

______________________________________________________________________

Copyright © 2026 Pierre Feilles

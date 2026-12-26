# Wild Fern Studio

**English** | [Русский](README.ru.md)

A landing page for a fictional garden design studio in Lviv. Visitors see three terraces in all four seasons, watch a floor plan turn into a garden and ask about their own plot.

**[Open the site](https://daniilmedvin.github.io/wild-fern-studio/)**

![First screen: a terrace by a house in autumn](docs/images/hero.webp)

- Three terraces: a yard by a house, a city roof and a small hotel courtyard. Each one is shown from the side and from above.
- The season slider blends spring, summer, autumn and winter while the camera stays still. Petals, leaves and snow fall over the picture.
- Every season says what is in bloom and what care the garden needs.
- A black-and-white floor plan with labels turns into the finished patio as you scroll.
- The form remembers the terrace and the season you were looking at.

| Hotel courtyard | From sketch to garden |
|---|---|
| ![The hotel courtyard with the season slider](docs/images/terrace.webp) | ![A floor plan turning into a photo-like picture of the patio](docs/images/sketch.webp) |

<img src="docs/images/mobile.webp" alt="First screen on a phone" width="260">

The gardens are Blender frames, not photos: `tools/home.py`, `tools/roof.py`, `tools/court.py` and `tools/patio.py` build and render them. The patio and its sketch share one file with measurements, `tools/patio_layout.py`, so the lines match the picture. Some plants, textures and skies come from [Poly Haven](https://polyhaven.com) (CC0); `tools/fetch.py` downloads them.

This is a demo: the studio, the projects and the terms are made up, and the form sends nothing. The site is in Russian.

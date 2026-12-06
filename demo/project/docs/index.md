---
template: sbel-project.html
title: "Demo Project: Fast Granular Column Collapse"
authors:
  - name: Ada Example
    url: https://sbel.wisc.edu/
    affiliation: 1
  - name: Sam Placeholder
    affiliation: [1, 2]
affiliations:
  - Simulation Based Engineering Lab, University of Wisconsin–Madison
  - Department of Fictional Studies, Example University
venue: Demo Conference 2026
links:
  - name: Docs
    url: https://uwsbel.github.io/sbel-docs-theme/
    icon: material/book-open-variant
  - name: Code
    url: https://github.com/uwsbel/sbel-docs-theme
    icon: fontawesome/brands/github
teaser:
  image: figures/teaser.svg
  caption: A granular column collapses under gravity and spreads into a pile. Tracer grains are shown in red.
abstract: >
  This page is a fictional paper that shows the SBEL academic project page. Its header, teaser, abstract and BibTeX come from the front matter, and every level two heading in the body starts a new band. Math such as $E = \tfrac{1}{2} m v^2$ works in the abstract and the body when the plugin's math option is on.
bibtex: |
  @inproceedings{example2026demo,
    author    = {Example, Ada and Placeholder, Sam},
    title     = {Demo Project: Fast Granular Column Collapse},
    booktitle = {Demo Conference},
    year      = {2026}
  }
---

## Method

Each grain follows Newton's second law with a contact force from its neighbors,

$$
m_i \ddot{\mathbf{x}}_i = m_i \mathbf{g} + \sum_{j} \mathbf{f}_{ij}, \qquad \mathbf{f}_{ij} = k\,\delta_{ij}\,\mathbf{n}_{ij} - c\,\dot{\delta}_{ij}\,\mathbf{n}_{ij},
$$

where $\delta_{ij}$ is the overlap between grains $i$ and $j$ and $\mathbf{n}_{ij}$ is the contact normal.

## Results

<div class="sbel-project__row" markdown>

<figure markdown>
![Kinetic energy over time](figures/energy.svg)
<figcaption>Kinetic energy decays as the pile comes to rest.</figcaption>
</figure>

<figure markdown>
![Runout distance over time](figures/runout.svg)
<figcaption>The runout distance levels off after the collapse.</figcaption>
</figure>

</div>

## Code

```
pip install demo-project
```

```python
from demo_project import collapse

pile = collapse(grains=10_000, height=0.5)  # meters
```

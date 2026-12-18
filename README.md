# sbel-docs-theme

<p>
  <img alt="Demo home page in the light scheme" src="demo/screenshots/home-light.png" width="49%">
  <img alt="Demo home page in the dark scheme" src="demo/screenshots/home-dark.png" width="49%">
</p>

[Simulation Based Engineering Lab](https://sbel.wisc.edu/) branding for [MkDocs Material](https://squidfunk.github.io/mkdocs-material/). It adds the SBEL logo, favicons, a footer lab credit and links to the lab's other projects on top of a minimal Material look.

## Use it

```
mkdocs-sbel @ git+https://github.com/uwsbel/sbel-docs-theme@v0.3.0
```

```yaml
theme:
  name: material
plugins:
  - search
  - sbel
```

The plugin sets IBM Plex fonts, the lab's light and dark palettes with a toggle, and a core set of Material features from [theme.yml](src/mkdocs_sbel/theme.yml). A site that sets its own `font`, `palette` or `features` under `theme` keeps them. See [demo/mkdocs.yml](demo/mkdocs.yml) for a full config. Project `extra_css` and `custom_dir` partials override the theme.

## Options

| Option | Default | Meaning |
| --- | --- | --- |
| `base` | `true` | Load the minimal Material restyle under the brand layer |
| `more` | `true` | List the other lab projects in the footer |
| `social` | `true` | Add the lab social links |
| `math` | `false` | Render `$...$` and `$$...$$` with KaTeX |
| `files` | `{}` | Copy files or folders into the site, as `destination: source` |

Lab details and projects live in [sbel.yml](src/mkdocs_sbel/sbel.yml), and a site can override any of them under `extra.sbel`. A site leaves itself out of the project list when its `repo_url` or `site_url` matches.

## Project pages

<p>
  <img alt="Demo project page in the light scheme" src="demo/screenshots/project-light.png" width="49%">
  <img alt="Demo project page in the dark scheme" src="demo/screenshots/project-dark.png" width="49%">
</p>

For a one-page paper site, set the template in the front matter. Each `##` section becomes a band, and the sidebars and tabs are hidden.

```yaml
---
template: sbel-project.html
title: A Paper Title
authors:
  - name: First Author
    url: https://example.com
    affiliation: 1
  - name: Second Author
    affiliation: [1, 2]
affiliations:
  - Simulation Based Engineering Lab, University of Wisconsin–Madison
  - Another Department
venue: Conference 2026
links:
  - name: Paper
    url: paper.pdf
    icon: material/file-document
teaser:
  image: figures/teaser.png
  caption: What the teaser shows.
abstract: >
  The abstract, with Markdown and $math$.
bibtex: |
  @article{author2026title, ...}
---
```

Wrap figures in `<div class="sbel-project__row" markdown>` to place them side by side. See [demo/project/](demo/project/), live at [uwsbel.github.io/sbel-docs-theme/project](https://uwsbel.github.io/sbel-docs-theme/project/).

## Development

```
pip install -e .
mkdocs serve -f demo/mkdocs.yml
mkdocs serve -f demo/project/mkdocs.yml
```

The [demo](https://uwsbel.github.io/sbel-docs-theme/) covers every component. Retake the screenshots in [demo/screenshots/](demo/screenshots/) at 1280×1080 and 2x after visual changes. [scripts/sbel_logo.py](scripts/sbel_logo.py) rebuilds the logo assets and needs Inkscape and ImageMagick.

```
python scripts/sbel_logo.py src/mkdocs_sbel/templates/assets/sbel
mv src/mkdocs_sbel/templates/assets/sbel/sbel-logo.html src/mkdocs_sbel/templates/partials/
```

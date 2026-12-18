from __future__ import annotations

import copy
import html
import re
from pathlib import Path

import markdown
import yaml
from mkdocs.config import config_options as c
from mkdocs.config.base import Config
from mkdocs.exceptions import PluginError
from mkdocs.plugins import BasePlugin
from mkdocs.structure.files import File

PACKAGE = Path(__file__).parent
TEMPLATES = PACKAGE / "templates"
DATA = PACKAGE / "sbel.yml"
THEME_DEFAULTS = PACKAGE / "theme.yml"
MATERIAL_FONT = {"text": "Roboto", "code": "Roboto Mono"}
MATERIAL_FAVICON = "assets/images/favicon.png"
FAVICON = "assets/sbel/favicon-32.png"
BASE_STYLE = "assets/sbel/base.css"
BRAND_STYLE = "assets/sbel/sbel.css"
PROJECT_STYLE = "assets/sbel/project.css"
PROJECT_TEMPLATE = "sbel-project.html"
MATH_SCRIPT = "assets/sbel/katex.js"
KATEX = "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11"
SECTION = re.compile(r"(?=<h2[\s>])")


def normalize(url: str | None) -> str:
    if not url:
        return ""
    url = url.strip().lower().rstrip("/")
    for prefix in ("https://", "http://"):
        if url.startswith(prefix):
            url = url[len(prefix):]
    return url.removesuffix(".git")


def merge(base: dict, override: dict | None) -> dict:
    result = copy.deepcopy(base)
    for key, value in (override or {}).items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def load(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def fill_theme(theme) -> None:
    defaults = load(THEME_DEFAULTS)
    if theme.get("font") == MATERIAL_FONT:
        theme["font"] = defaults["font"]
    if not theme.get("palette"):
        theme["palette"] = defaults["palette"]
    if not theme.get("features"):
        theme["features"] = defaults["features"]


def is_project(page) -> bool:
    return page.meta.get("template") == PROJECT_TEMPLATE


def references(author: dict) -> list:
    refs = author.get("affiliation")
    if refs is None:
        return []
    return refs if isinstance(refs, list) else [refs]


def check_project(meta: dict, source: str) -> None:
    def fail(message: str):
        raise PluginError(f"Project page {source}: {message}")

    if not meta.get("title"):
        fail("set a title")
    affiliations = meta.get("affiliations") or []
    if not isinstance(affiliations, list):
        fail("affiliations must be a list")
    for author in meta.get("authors") or []:
        if not isinstance(author, dict) or not author.get("name"):
            fail("each author needs a name")
        for ref in references(author):
            if not isinstance(ref, int) or not 1 <= ref <= len(affiliations):
                fail(f"author {author['name']} refers to affiliation {ref}, and there are {len(affiliations)}")
    for link in meta.get("links") or []:
        if not isinstance(link, dict) or not link.get("name") or not link.get("url"):
            fail("each link needs a name and a url")
    teaser = meta.get("teaser")
    if teaser is not None and not (isinstance(teaser, dict) and teaser.get("image")):
        fail("the teaser needs an image")


def band(content: str) -> str:
    return f'<section class="sbel-project__band"><div class="sbel-project__column md-typeset">{content}</div></section>'


class SbelConfig(Config):
    base = c.Type(bool, default=True)
    more = c.Type(bool, default=True)
    social = c.Type(bool, default=True)
    math = c.Type(bool, default=False)
    files = c.DictOfItems(c.Type(str), default={})


class SbelPlugin(BasePlugin[SbelConfig]):
    def on_config(self, config):
        theme = config.theme
        if theme.name != "material":
            raise PluginError("The sbel plugin needs theme.name set to material")

        position = 1 if getattr(theme, "_custom_dir", None) else 0
        theme.dirs.insert(position, str(TEMPLATES))

        fill_theme(theme)

        if theme["favicon"] == MATERIAL_FAVICON:
            theme["favicon"] = FAVICON

        styles = [BASE_STYLE, BRAND_STYLE] if self.config.base else [BRAND_STYLE]
        styles.append(PROJECT_STYLE)
        config.extra_css[:0] = [s for s in styles if s not in config.extra_css]

        if self.config.math:
            if "pymdownx.arithmatex" not in config.markdown_extensions:
                config.markdown_extensions.append("pymdownx.arithmatex")
            config.mdx_configs.setdefault("pymdownx.arithmatex", {})["generic"] = True
            if f"{KATEX}/katex.min.css" not in config.extra_css:
                config.extra_css.append(f"{KATEX}/katex.min.css")
            scripts = [str(s) for s in config.extra_javascript]
            for script in (MATH_SCRIPT, f"{KATEX}/katex.min.js", f"{KATEX}/contrib/auto-render.min.js"):
                if script not in scripts:
                    config.extra_javascript.append(script)

        lab = merge(load(DATA), config.extra.get("sbel"))
        own = {normalize(config.repo_url), normalize(config.site_url)} - {""}
        projects = lab.get("projects") or []
        if self.config.more:
            lab["projects"] = [
                p for p in projects
                if not own & {normalize(p.get("url")), normalize(p.get("repo")), normalize(p.get("docs"))}
            ]
        else:
            lab["projects"] = []

        social = list(config.extra.get("social") or [])
        if self.config.social:
            links = {normalize(s.get("link")) for s in social}
            social += [s for s in lab.get("social") or [] if normalize(s.get("link")) not in links]

        config.extra["sbel"] = lab
        config.extra["social"] = social
        return config

    def on_files(self, files, config):
        root = Path(config.config_file_path).parent
        for dest, source in self.config.files.items():
            dest = dest.strip("/")
            path = (root / source).resolve()
            if path.is_dir():
                for f in sorted(p for p in path.rglob("*") if p.is_file()):
                    files.append(File.generated(config, f"{dest}/{f.relative_to(path).as_posix()}", abs_src_path=str(f)))
            elif path.is_file():
                files.append(File.generated(config, dest, abs_src_path=str(path)))
            else:
                raise PluginError(f"The sbel files option lists {source}, which does not exist")
        return files

    def on_page_markdown(self, markdown_text, page, config, files):
        if is_project(page):
            check_project(page.meta, page.file.src_uri)
        return markdown_text

    def on_page_content(self, content, page, config, files):
        if not is_project(page):
            return content
        bands = []
        abstract = page.meta.get("abstract")
        if abstract:
            md = markdown.Markdown(extensions=config.markdown_extensions, extension_configs=config.mdx_configs)
            bands.append(band(f'<h2 id="abstract">Abstract</h2><div class="sbel-project__abstract">{md.convert(abstract)}</div>'))
        bands += [band(part) for part in SECTION.split(content) if part.strip()]
        bibtex = page.meta.get("bibtex")
        if bibtex:
            bands.append(band(f'<h2 id="bibtex">BibTeX</h2><pre><code class="language-bibtex">{html.escape(bibtex.strip())}</code></pre>'))
        return "".join(bands)

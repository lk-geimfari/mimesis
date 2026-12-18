"""Sphinx configuration for Mimesis."""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mimesis

project = "Mimesis"
author = "Isaak Uchakaev (Likid Geimfari)"
copyright = f"2017-Present, {author} & contributors"
release = mimesis.__version__
version = ".".join(release.split(".")[:2])
master_doc = "index"
language = "en"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosectionlabel",
    "sphinx.ext.doctest",
    "sphinx.ext.duration",
    "sphinx.ext.intersphinx",
    "sphinx.ext.todo",
    "sphinx.ext.viewcode",
    "sphinx_copybutton",
    "sphinx_autodoc_typehints",
]

intersphinx_mapping = {"python": ("https://docs.python.org/3", None)}
# The seed sentinel is private. Python 3.14+ indexes typing.Union as a class.
nitpick_ignore = [("py:class", "mimesis.types._MissingSeed"), ("py:data", "typing.Union")]
# Only explicit doctests have stable output. Most provider examples are random.
doctest_test_doctest_blocks = ""
copybutton_prompt_text = r">>> |\.\.\. |\(env\) ➜ |\$ "
copybutton_prompt_is_regexp = True

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store", "images", "thaumoctopus_mimicus.jpg"]
pygments_style = "friendly"
pygments_dark_style = "github-dark"

html_theme = "furo"
html_title = project
html_baseurl = os.environ.get("READTHEDOCS_CANONICAL_URL", "https://mimesis.name/master/")
html_context = {"preview_url": html_baseurl.rstrip("/") + "/_static/preview.png"}
html_logo = "_static/logo.webp"
html_favicon = "_static/favicon.png"
html_static_path = ["_static"]
html_css_files = ["css/custom.css"]
html_copy_source = False
html_show_sourcelink = False
html_show_sphinx = False

html_theme_options = {
    "navigation_with_keys": True,
    "top_of_page_button": "edit",
    "source_repository": "https://github.com/lk-geimfari/mimesis/",
    "source_branch": "master",
    "source_directory": "docs/",
    "light_css_variables": {
        "font-stack": '"Source Sans 3", "Segoe UI", system-ui, sans-serif',
        "font-stack--monospace": '"Fira Code", ui-monospace, monospace',
        "font-size--normal": "16.5px",
        "font-size--small": "14.5px",
        # Accent from octopus logo (~#b45a1e)
        "color-brand-primary": "#b45a1e",
        "color-brand-content": "#c2410c",
        "color-link": "#c2410c",
        "color-link--hover": "#9a3412",
        "color-link--visited": "#c2410c",
        "color-link--visited--hover": "#9a3412",
        "color-link-underline": "#ea580c",
        "color-link-underline--hover": "#c2410c",
        "color-link-underline--visited": "#ea580c",
        "color-link-underline--visited--hover": "#c2410c",
        "color-api-name": "#b45a1e",
        "color-api-pre-name": "#9a3412",
        "color-highlight-on-target": "#ffedd5",
        "color-admonition-title--note": "#c2410c",
        "color-admonition-title-background--note": "#fff7ed",
        "color-code-background": "#fafaf9",
        "color-code-foreground": "#1c1917",
        "color-sidebar-background": "#fafaf9",
        "color-sidebar-item-background--hover": "#fff7ed",
        "color-foreground-primary": "#1c1917",
        "color-foreground-secondary": "#44403c",
        "color-background-primary": "#ffffff",
        "color-background-secondary": "#fafaf9",
        "color-background-hover": "#f5f5f4",
    },
    "dark_css_variables": {
        "font-stack": '"Source Sans 3", "Segoe UI", system-ui, sans-serif',
        "font-stack--monospace": '"Fira Code", ui-monospace, monospace',
        "color-brand-primary": "#f97316",
        "color-brand-content": "#fb923c",
        "color-link": "#fb923c",
        "color-link--hover": "#fdba74",
        "color-link--visited": "#fb923c",
        "color-link--visited--hover": "#fdba74",
        "color-link-underline": "#f97316",
        "color-link-underline--hover": "#fb923c",
        "color-link-underline--visited": "#f97316",
        "color-link-underline--visited--hover": "#fb923c",
        "color-api-name": "#fb923c",
        "color-api-pre-name": "#fdba74",
        "color-highlight-on-target": "#7c2d12",
        "color-admonition-title--note": "#fb923c",
        "color-admonition-title-background--note": "#431407",
        "color-code-background": "#1c1917",
        "color-code-foreground": "#e7e5e4",
        "color-sidebar-background": "#0c0a09",
        "color-sidebar-item-background--hover": "#431407",
        "color-foreground-primary": "#e7e5e4",
        "color-foreground-secondary": "#a8a29e",
        "color-background-primary": "#0c0a09",
        "color-background-secondary": "#1c1917",
        "color-background-hover": "#292524",
        "color-background-border": "#292524",
    },
    "footer_icons": [
        {
            "name": "GitHub",
            "url": "https://github.com/lk-geimfari/mimesis",
            "html": """
                <svg stroke="currentColor" fill="currentColor" stroke-width="0" viewBox="0 0 16 16">
                    <path fill-rule="evenodd" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0 0 16 8c0-4.42-3.58-8-8-8z"></path>
                </svg>
            """,
            "class": "",
        },
        {
            "name": "PyPI",
            "url": "https://pypi.org/project/mimesis/",
            "html": """
                <svg stroke="currentColor" fill="currentColor" stroke-width="0" viewBox="0 0 16 16">
                    <path d="M8 0a8 8 0 1 0 0 16A8 8 0 0 0 8 0ZM5.5 4.5h5a.5.5 0 0 1 0 1h-5a.5.5 0 0 1 0-1Zm0 3h5a.5.5 0 0 1 0 1h-5a.5.5 0 0 1 0-1Zm0 3h3a.5.5 0 0 1 0 1h-3a.5.5 0 0 1 0-1Z"/>
                </svg>
            """,
            "class": "",
        },
    ],
}

html_sidebars = {
    "**": [
        "sidebar/scroll-start.html",
        "sidebars/brand.html",
        "sidebar/search.html",
        "sidebar/navigation.html",
        "sidebars/useful_links.html",
        "sidebar/ethical-ads.html",
        "sidebar/scroll-end.html",
    ]
}

htmlhelp_basename = "Mimesisdoc"

latex_documents = [
    (master_doc, "Mimesis.tex", "Mimesis Documentation", "Isaak Uchakaev", "manual"),
]
man_pages = [(master_doc, "mimesis", "Mimesis Documentation", [author], 1)]
texinfo_documents = [
    (
        master_doc,
        "Mimesis",
        "Mimesis Documentation",
        author,
        "Mimesis",
        "Mimesis is a robust fake data generator.",
        "Miscellaneous",
    ),
]

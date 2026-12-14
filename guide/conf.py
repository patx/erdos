"""Build the versioned ErdOS 2 manual independently of the desktop image."""
project = "ErdOS 2 User Guide"
author = "ErdOS contributors"
version = release = "2"
language = "en"
extensions = ["sphinx_immaterial"]
html_theme = "sphinx_immaterial"
html_title = project
html_baseurl = "https://erd.sh/guide/2/"
html_logo = html_favicon = "../docs/assets/favicon.png"
templates_path = ["_templates"]
html_static_path = ["_static"]
html_css_files = ["guide.css"]
html_show_sourcelink = False
html_copy_source = False
html_use_index = False
html_theme_options = {
    "font": False,
    "features": ["navigation.sections", "navigation.top", "toc.follow", "search.highlight"],
    "palette": [
        {"scheme": "default", "primary": "black", "accent": "blue",
         "toggle": {"icon": "material/weather-night", "name": "Use dark mode"}},
        {"scheme": "slate", "primary": "black", "accent": "light blue",
         "toggle": {"icon": "material/weather-sunny", "name": "Use light mode"}},
    ],
}

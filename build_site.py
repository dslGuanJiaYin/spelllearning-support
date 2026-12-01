"""把九种语言的 JSON 文案与共用资源构建成 GitHub Pages 可直接托管的静态站。"""

import argparse
import json
import os
from html import escape
from pathlib import Path
from shutil import copytree

ROOT = Path(__file__).resolve().parent
LOCALES = ("zh-Hans", "en", "ja", "fr", "es", "pt", "ar", "ko", "ru")
DEFAULT = "en"
OPERATOR = "黄朱华"
EMAIL = "zmuyi2026@163.com"
POLICY_DATE = "2026-12-01"
HOST_POLICY = "https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement"
DOCUMENTS = {
    "privacy": ("device", "email", "choices", "children", "website", "contact"),
    "support": ("contact", "offline", "sound", "progress"),
}


def load_locales():
    """读取全部语言，验证章节完整且顺序一致。不完整时在写入发布目录前报错。"""
    locales = {}
    for locale in LOCALES:
        data = json.loads((ROOT / "locales" / f"{locale}.json").read_text(encoding="utf-8"))
        for name, expected_ids in DOCUMENTS.items():
            sections = data[name]["sections"]
            if tuple(section["id"] for section in sections) != expected_ids:
                raise ValueError(f"{locale}/{name}: 章节缺失或顺序有误")
            for section in sections:
                if not section["title"] or not section["paragraphs"] or not all(section["paragraphs"]):
                    raise ValueError(f"{locale}/{name}/{section['id']}: 章节为空")
        locales[locale] = data
    return locales


def relative_link(source, target):
    """从当前页面目录链接到站内目标。目录始终带斜杠，兼容 GitHub Pages 的仓库子路径。"""
    link = os.path.relpath(target, start=source)
    return f"{link}/" if not Path(target).suffix else link


def render_sections(name, content):
    """将本地化正文转义后渲染为语义化章节，只替换邮箱占位符和托管方隐私声明链接。"""
    email = f'<a class="email" href="mailto:{EMAIL}" dir="ltr">{EMAIL}</a>'
    sections = []
    for section in content["sections"]:
        paragraphs = [
            f'<p>{escape(paragraph).replace("{{email}}", email)}</p>'
            for paragraph in section["paragraphs"]
        ]
        if name == "privacy" and section["id"] == "website":
            paragraphs.append(f'<p><a href="{HOST_POLICY}">{escape(content["hostPolicy"])}</a></p>')
        sections.append(
            f'<section id="{section["id"]}"><h2>{escape(section["title"])}</h2>'
            + "".join(paragraphs)
            + "</section>"
        )
    return "\n      ".join(sections)


def render_page(locale, name, folder, locales, automatic=False):
    """输出单页 HTML。默认入口启用浏览器语言匹配，固定语言页面供直接访问和上架填写。"""
    data = locales[locale]
    nav = data["nav"]
    content = data[name]
    app = escape(data["app"])
    title = escape(nav[name])
    lead = escape(content["lead"])
    direction = "rtl" if locale == "ar" else "ltr"
    home = relative_link(folder, f"{locale}/support/")
    css = relative_link(folder, "assets/site.css")
    icon = relative_link(folder, "assets/app-icon.png")
    script = ""
    if automatic:
        script = f'<script defer src="{relative_link(folder, "assets/locale.js")}"></script>'

    # 顶部切换文档时保留当前语言。默认入口中的语言链接也供自动匹配使用。
    nav_links = []
    for page in DOCUMENTS:
        href = relative_link(folder, f"{locale}/{page}/")
        current = ' aria-current="page"' if page == name else ""
        nav_links.append(f'<li><a href="{href}"{current}>{escape(nav[page])}</a></li>')

    language_links = []
    alternates = []
    for language, translation in locales.items():
        href = relative_link(folder, f"{language}/{name}/")
        label = escape(translation["language"])
        language_direction = "rtl" if language == "ar" else "ltr"
        current = ' aria-current="page"' if language == locale else ""
        redirect = f' data-redirect-locale="{language}"' if automatic else ""
        language_links.append(
            f'<li><a href="{href}" lang="{language}" hreflang="{language}" '
            f'dir="{language_direction}"{current}{redirect}>{label}</a></li>'
        )
        alternates.append(f'<link rel="alternate" hreflang="{language}" href="{href}">')
    alternates.append(
        f'<link rel="alternate" hreflang="x-default" href="{relative_link(folder, name + "/")}">'
    )

    if name == "privacy":
        action = f'<p>{escape(content["updated"])} <time datetime="{POLICY_DATE}">{escape(content["date"])}</time></p>'
    else:
        action = f'<div class="actions"><a class="button" href="mailto:{EMAIL}">{escape(content["emailAction"])}</a></div>'

    return f"""<!doctype html>
<!-- 由 build_site.py 从九种语言资源生成。请在 locales 目录修改正文。 -->
<html lang="{locale}" dir="{direction}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{lead}">
  <title>{title} · {app}</title>
  <link rel="stylesheet" href="{css}">
  <link rel="icon" href="{icon}" type="image/png">
  {" ".join(alternates)}
  {script}
</head>
<body>
  <a class="skip-link" href="#main">{escape(nav["skip"])}</a>
  <header class="site-header">
    <div class="shell header-inner">
      <a class="brand" href="{home}"><img src="{icon}" width="40" height="40" alt=""><span>{app}</span></a>
      <nav class="site-nav"><ul>{"".join(nav_links)}</ul></nav>
    </div>
  </header>
  <main class="shell page-main" id="main" tabindex="-1">
    <header class="page-heading">
      <h1>{title}</h1>
      <p class="lead">{lead}</p>
      {action}
    </header>
    <article class="document">
      {render_sections(name, content)}
    </article>
  </main>
  <footer class="site-footer">
    <div class="shell footer-inner">
      <nav class="language-nav" aria-label="{escape(nav["languages"])}">
        <p class="language-label">{escape(nav["languages"])}</p>
        <ul>{"".join(language_links)}</ul>
      </nav>
      <p>{escape(nav["operator"])} <bdi lang="zh-Hans">{OPERATOR}</bdi></p>
    </div>
  </footer>
</body>
</html>
"""


def build(output):
    """生成 18 个固定语言页、两个默认入口和站点首页，复制本地资源并禁用 Jekyll 处理。"""
    locales = load_locales()
    output.mkdir(parents=True, exist_ok=True)
    copytree(ROOT / "public" / "assets", output / "assets", dirs_exist_ok=True)
    (output / ".nojekyll").touch()

    pages = [(locale, name, f"{locale}/{name}", False) for locale in LOCALES for name in DOCUMENTS]
    pages.extend((DEFAULT, name, name, True) for name in DOCUMENTS)
    pages.append((DEFAULT, "support", ".", True))
    for locale, name, folder, automatic in pages:
        page = output / folder
        page.mkdir(parents=True, exist_ok=True)
        (page / "index.html").write_text(render_page(locale, name, folder, locales, automatic), encoding="utf-8")
    print(f"已生成 {len(pages)} 个页面至 {output}")


def main():
    """接受可选的输出路径。默认写入本地预览目录，也可指定 Pages 的 docs 发布目录。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    build(parser.parse_args().output.resolve())


if __name__ == "__main__":
    main()

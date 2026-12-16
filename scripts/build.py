#!/usr/bin/env python3
"""Build a dependency-free academic site from content.json."""
import argparse
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


def esc(value):
    return html.escape(str(value), quote=True)


def authors(value):
    return esc(value).replace('B. Fan', '<strong>B. Fan</strong>')


def build(output):
    data = json.loads((ROOT / 'content.json').read_text())
    # Fail before deployment on missing downloads or unsafe profile URLs.
    for profile in data['profiles']:
        if urlparse(profile['url']).scheme != 'https':
            raise ValueError('Profile links must use HTTPS')
    cv = data.get('cv')
    if cv and (not cv['path'].startswith('assets/') or '..' in Path(cv['path']).parts
               or not (ROOT / cv['path']).is_file()):
        raise ValueError('CV must point to an existing file in assets/')
    base = data['site_url'].rstrip('/')
    if urlparse(base).scheme != 'https':
        raise ValueError('site_url must be an HTTPS URL')
    publications = sorted(data['publications'], key=lambda p: p['year'], reverse=True)
    pub_html = []
    for pub in publications:
        if not re.match(r'^10\.\d{4,9}/\S+$', pub['doi']):
            raise ValueError(f'Invalid DOI: {pub["doi"]}')
        url = 'https://doi.org/' + pub['doi']
        pub_html.append(f'''<li class="publication">
          <span class="pub-year">{esc(pub['year'])}</span><div>
          <a class="pub-title" href="{esc(url)}">{esc(pub['title'])}</a>
          <p class="authors">{authors(pub['authors'])}</p>
          <p class="journal">{esc(pub['journal'])}<a href="{esc(url)}" aria-label="DOI for {esc(pub['title'])}">DOI ↗</a></p>
          </div></li>''')
    profiles = ''.join(
        f'<li><a href="{esc(p["url"])}">{esc(p["label"])}<span aria-hidden="true">↗</span></a></li>'
        for p in data['profiles']
    )
    paragraphs = ''.join(f'<p>{esc(p)}</p>' for p in data['about'])
    research = ''.join(f'''<article class="research-item"><span class="research-number" aria-hidden="true">{esc(r['number'])}</span>
      <div><h3>{esc(r['title'])}</h3><p>{esc(r['text'])}</p><p class="tags">{esc(r['tag'])}</p></div></article>'''
      for r in data['research'])
    manuscripts = ''.join(f'''<article class="manuscript"><h3>{esc(m['title'])}</h3>
      <p class="authors">{authors(m['authors'])}</p><span class="status">{esc(m['status'])}</span></article>'''
      for m in data['manuscripts'])
    manuscripts_block = f'<div class="manuscripts"><h3 class="subheading">Manuscripts</h3>{manuscripts}</div>' if manuscripts else ''
    cv_link = (f'<a class="button" href="{esc(cv["path"])}">Curriculum vitae <span aria-hidden="true">↗</span></a>'
               if cv else '')
    cv_nav = f'<a href="{esc(cv["path"])}">CV ↗</a>' if cv else ''
    portrait = data.get('portrait')
    if portrait:
        path = Path(portrait['path'])
        if not portrait['path'].startswith('assets/') or '..' in path.parts or not (ROOT / path).is_file():
            raise ValueError('Portrait must point to an existing file in assets/')
        hero_visual = f'<div class="hero-portrait"><img src="{esc(portrait["path"])}" alt="{esc(portrait["alt"])}" width="{int(portrait.get("width",1440))}" height="{int(portrait.get("height",1080))}" fetchpriority="high"></div>'
    else:
        hero_visual = '<div class="hero-art" aria-hidden="true"><img class="planet-art" src="assets/worlds.svg" alt="" width="320" height="320"><p class="art-caption">Atmospheres · Circulation · Climate</p></div>'
    scholar = next(p['url'] for p in data['profiles'] if p['label'] == 'Google Scholar')
    schema = {
        '@context': 'https://schema.org', '@type': 'Person', 'name': data['name'],
        'url': base + '/', 'jobTitle': data['role'], 'email': data['email'],
        'affiliation': {'@type': 'CollegeOrUniversity', 'name': data['institution']},
        'sameAs': [p['url'] for p in data['profiles']],
    }
    schema_text = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
    document = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(data['name'])} | Planetary Climate Scientist at Yale</title>
  <meta name="google-site-verification" content="iU6C_OAwi--djawG5KPpHCjmtPrvNBG5Keah-M8BIZ0">
  <meta name="description" content="{esc(data['intro'])} {esc(data['role'])}, {esc(data['institution'])}.">
  <meta name="theme-color" content="#215d55">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(data['name'])} | Planetary Climate Scientist at Yale">
  <meta property="og:description" content="{esc(data['intro'])}">
  <meta property="og:url" content="{esc(base)}/">
  <link rel="canonical" href="{esc(base)}/">
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="assets/styles.css">
  <script type="application/ld+json">{schema_text}</script>
</head>
<body id="top">
<a class="skip-link" href="#main">Skip to content</a>
<header class="topbar"><div class="wrap">
  <a class="wordmark" href="#top">{esc(data['name'])}<span aria-hidden="true">.</span></a>
  <nav aria-label="Main navigation"><a href="#about">About</a><a href="#research">Research</a><a href="#publications">Publications</a><a href="mailto:{esc(data['email'])}">Contact</a>{cv_nav}</nav>
</div></header>
<main id="main" class="wrap">
  <section class="hero" aria-labelledby="name">
    <div><p class="eyebrow">Planetary climate &amp; atmospheric dynamics</p>
      <h1 id="name">{esc(data['name'])}</h1>
      <p class="role">{esc(data['role'])}</p>
      <p class="affiliation">{esc(data['department'])}<br>{esc(data['institution'])}</p>
      <p class="hero-intro">{esc(data['intro'])}</p>
      <div class="hero-links">{cv_link}<a class="button secondary" href="mailto:{esc(data['email'])}">{esc(data['email'])} <span aria-hidden="true">↗</span></a></div>
    </div>
    {hero_visual}
  </section>
  <div class="body-layout">
    <aside class="sidebar" aria-label="Academic profiles"><div class="sidebar-inner">
      <p class="side-label">Find me online</p><ul class="profile-links">{profiles}</ul>
    </div></aside>
    <div class="main-content">
      <section id="about" class="section" aria-labelledby="about-title"><p class="eyebrow">About</p><h2 id="about-title" class="lead">{esc(data['headline'])}</h2><div class="prose">{paragraphs}</div></section>
      <section id="research" class="section" aria-labelledby="research-title"><div class="section-head"><h2 id="research-title">Research</h2></div>{research}</section>
      <section id="publications" class="section" aria-labelledby="publications-title">
        <div class="section-head"><h2 id="publications-title">Publications</h2><a href="{esc(scholar)}">Google Scholar ↗</a></div>
        {manuscripts_block}<h3 class="subheading">Journal articles</h3><ol class="publication-list">{''.join(pub_html)}</ol>
      </section>
    </div>
  </div>
  <footer class="footer"><span>© {esc(data['updated'].split()[-1])} {esc(data['name'])}</span><span>Last updated {esc(data['updated'])}</span><a href="#top">Back to top ↑</a></footer>
</main>
</body>
</html>
'''
    output.mkdir(parents=True, exist_ok=True)
    if output != ROOT:
        shutil.copytree(ROOT / 'assets', output / 'assets', dirs_exist_ok=True)
    (output / 'index.html').write_text(document)
    (output / '.nojekyll').write_text('')
    (output / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n')
    (output / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{esc(base)}/</loc></url></urlset>\n')
    print(f'Built {output / "index.html"}: {len(publications)} articles, {len(data["manuscripts"])} manuscripts.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT)
    args = parser.parse_args()
    build(args.output.resolve())

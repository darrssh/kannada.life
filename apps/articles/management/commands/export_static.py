"""Export the public site to static HTML for GitHub Pages hosting.

Backend (Django: Studio, subscriptions API, analytics, AI) still runs on the
device/server. The static frontend calls it only for subscribe
(PUBLIC_BACKEND_URL/api/subscribe/) — everything else is pre-rendered HTML.

Usage:  python manage.py export_static [--out static_site]
Then commit static_site/ and deploy via the GitHub Pages workflow.
"""
import json
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.test import Client

from apps.articles.models import ArticleTranslation, Category, Status, UpdatePost

SUBSCRIBE_JS = """
<script>
document.querySelectorAll('form[data-cl-subscribe]').forEach(function(form){
  form.addEventListener('submit', function(e){
    e.preventDefault();
    var data = {};
    form.querySelectorAll('input[name]').forEach(function(i){ data[i.name] = i.value; });
    fetch(form.dataset.clSubscribe, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(data)})
      .then(function(r){ return r.json(); })
      .then(function(){ form.insertAdjacentHTML('afterend','<p><strong>Done! Please check your email and confirm.</strong></p>'); form.reset(); })
      .catch(function(){ form.insertAdjacentHTML('afterend','<p>Could not subscribe right now. Please try again later.</p>'); });
  });
});
</script>
</body>"""

SEARCH_PAGE = """<!DOCTYPE html><html lang="__LANG__"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Search — kannada.life</title><meta name="robots" content="noindex,follow">
<link rel="stylesheet" href="/static/css/site.css"></head><body>
<header class="topbar"><div class="wrap"><a class="logo" href="/__LANG__/">kannada<span>.life</span></a><nav class="nav"><a href="/__LANG__/schemes/">Schemes</a><a href="/__LANG__/jobs/">Jobs</a><a href="/__LANG__/news/">News</a><a href="/__LANG__/help/">Help</a><span class="langs"><a href="/kn/search/">ಕನ್ನಡ</a><a href="/en/search/">English</a><a href="/hi/search/">हिन्दी</a></span></nav></div></header>
<main class="wrap" style="padding-top:28px;max-width:820px">
<form id="f" style="display:flex;gap:8px;margin-bottom:22px">
<input type="search" name="q" id="q" placeholder="Search…" style="flex:1;padding:13px 15px;border:2px solid #14202b;border-radius:12px">
<button class="btn orange" type="submit">Search</button></form>
<div id="results" class="grid"></div><p id="none" style="color:var(--muted)"></p></main>
<footer><div class="wrap"><small>kannada.life — independent information website. Not affiliated with the government. Always confirm on the official portal.</small></div></footer>
<script>
var LANG="__LANG__";
var SYN={gruha:'ಗೃಹಲಕ್ಷ್ಮಿ',lakshmi:'ಲಕ್ಷ್ಮಿ',status:'ಸ್ಥಿತಿ',ration:'ರೇಷನ್',card:'ಕಾರ್ಡ್',scholarship:'ವಿದ್ಯಾರ್ಥಿವೇತನ',kisan:'ಕಿಸಾನ್',aadhaar:'ಆಧಾರ್',seva:'ಸೇವಾ',sindhu:'ಸಿಂಧು',payment:'ಪಾವತಿ',check:'ಪರಿಶೀಲಿಸಿ',pass:'ಪಾಸ್',bus:'ಬಸ್',job:'ಉದ್ಯೋಗ',jobs:'ಉದ್ಯೋಗ',certificate:'ಪ್ರಮಾಣಪತ್ರ'};
var box=document.getElementById('results'), none=document.getElementById('none');
function run(){
  var q=(new URLSearchParams(location.search).get('q')||'').toLowerCase().trim();
  document.getElementById('q').value=q;
  if(!q) return;
  var tokens=q.split(/\\s+/).filter(Boolean);
  fetch('/'+LANG+'/search-index.json').then(function(r){return r.json();}).then(function(items){
    var scored=items.map(function(it){
      var blob=(it.title+' '+it.summary+' '+it.slug+' '+(it.keywords||'')).toLowerCase();
      var m=0;
      tokens.forEach(function(t){ if(blob.indexOf(t)>-1 || (SYN[t] && blob.indexOf(SYN[t])>-1)) m++; });
      return {it:it,m:m};
    }).filter(function(x){ return x.m>0; })
      .sort(function(a,b){return b.m-a.m;});
    var allTok=scored.filter(function(x){return x.m===tokens.length;});
    var hits=(allTok.length?allTok:scored).map(function(x){return x.it;});
    if(!hits.length){ none.textContent='No results. Try a popular guide from the homepage.'; return; }
    box.innerHTML=hits.map(function(it){return '<a class="card" href="/'+LANG+'/'+it.slug+'/"><h3>'+it.title+'</h3><p>'+it.summary+'</p></a>';}).join('');
  });
}
document.getElementById('f').addEventListener('submit',function(e){e.preventDefault();location.search='?q='+encodeURIComponent(document.getElementById('q').value);});
run();
</script></body></html>"""


class Command(BaseCommand):
    help = "Export public site to static HTML (static_site/) for GitHub Pages."

    def add_arguments(self, parser):
        parser.add_argument("--out", default="static_site")

    def handle(self, *args, **options):
        out = Path(options["out"]).resolve()
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        backend = settings.PUBLIC_BACKEND_URL
        client = Client(raise_request_exception=False)

        paths = []
        for lang in ("kn", "en", "hi"):
            paths += [f"/{lang}/", f"/{lang}/jobs/", f"/{lang}/news/", f"/{lang}/about/", f"/{lang}/contact/",
                      f"/{lang}/privacy-policy/", f"/{lang}/terms/", f"/{lang}/disclaimer/",
                      f"/{lang}/editorial-policy/", f"/{lang}/help/"]
            for c in Category.objects.all():
                paths.append(f"/{lang}/{c.slug}/")
            for t in ArticleTranslation.objects.filter(language=lang, status=Status.PUBLISHED):
                if t.is_live:
                    paths.append(f"/{lang}/{t.slug}/")
            for u in UpdatePost.objects.filter(language=lang, is_published=True):
                paths.append(f"/{lang}/news/{u.slug}/")

        saved = 0
        for path in dict.fromkeys(paths):
            resp = client.get(path)
            if resp.status_code != 200:
                self.stdout.write(f"skip {resp.status_code} {path}")
                continue
            html = resp.content.decode("utf-8")
            lang = path.strip("/").split("/")[0]
            # Subscribe forms -> backend JSON API (GitHub Pages cannot POST to Django routes)
            html = html.replace(
                f'action="/{lang}/subscribe/"',
                f'data-cl-subscribe="{backend}/api/subscribe/" action="#"',
            )
            # RSS links -> exported xml files
            html = html.replace(f'href="/{lang}/rss/"', f'href="/{lang}/rss.xml"')
            # Project-site subpath (e.g. <user>.github.io/kannada.life/): prefix
            # every root-relative internal URL so CSS/JS/links resolve there.
            # At the custom-domain apex STATIC_BASE_PATH="" and nothing changes.
            base = getattr(settings, "STATIC_BASE_PATH", "")
            if base:
                html = html.replace('href="/', f'href="{base}/')
                html = html.replace('src="/', f'src="{base}/')
                html = html.replace('action="/', f'action="{base}/')
            if "</body>" in html:
                html = html.replace("</body>", SUBSCRIBE_JS, 1)
            dest = out / path.strip("/") / "index.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(html, encoding="utf-8")
            saved += 1

        # Root redirect page
        (out / "index.html").write_text(
            '<!DOCTYPE html><html><head><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=/kn/">'
            '<title>kannada.life</title></head><body><a href="/kn/">ಕನ್ನಡ</a> · <a href="/en/">English</a> · <a href="/hi/">हिन्दी</a></body></html>',
            encoding="utf-8",
        )

        # Static search (client-side over exported index)
        for lang in ("kn", "en", "hi"):
            d = out / lang / "search"
            d.mkdir(parents=True, exist_ok=True)
            search_html = SEARCH_PAGE.replace("__LANG__", lang)
            base = getattr(settings, "STATIC_BASE_PATH", "")
            if base:
                search_html = search_html.replace('href="/', f'href="{base}/')
                search_html = search_html.replace("fetch('/'", f"fetch('{base}/'")
                search_html = search_html.replace("href=\"/'+LANG+'/'+it.slug+'/'\"", f"href=\"{base}/'+LANG+'/'+it.slug+'/'\"")
            (d / "index.html").write_text(search_html, encoding="utf-8")
            items = [
                {
                    "title": t.title,
                    "slug": t.slug,
                    "summary": t.summary or t.meta_description or "",
                    "category": t.article.category.slug,
                    "keywords": " ".join(
                        [f.get("q", "") + " " + f.get("a", "") for f in t.faqs]
                        + [s.get("heading", "") + " " + s.get("text", "") for s in t.steps]
                        + [(e.get("label", "") + " " + e.get("value", "")) for e in t.eligibility]
                    )[:2000],
                }
                for t in ArticleTranslation.objects.filter(language=lang, status=Status.PUBLISHED).select_related("article__category")
                if t.is_live
            ]
            (out / lang / "search-index.json").write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
            feed = client.get(f"/{lang}/rss/")
            if feed.status_code == 200:
                (out / lang / "rss.xml").write_bytes(feed.content)

        # Assets + root files
        shutil.copytree(settings.BASE_DIR / "static", out / "static")
        for name in ("sitemap.xml", "news-sitemap.xml", "robots.txt", "ads.txt"):
            r = client.get(f"/{name}")
            if r.status_code == 200:
                (out / name).write_bytes(r.content)
        # Persistent root files that must survive re-exports (e.g. the Google
        # Search Console verification file in verification/).
        verification_dir = settings.BASE_DIR / "verification"
        if verification_dir.exists():
            for vf in verification_dir.glob("*.html"):
                shutil.copy2(vf, out / vf.name)
        host = settings.SITE_URL.replace("https://", "").replace("http://", "").strip("/")
        (out / "CNAME").write_text(host + "\n", encoding="utf-8")
        (out / ".nojekyll").write_text("", encoding="utf-8")

        self.stdout.write(self.style.SUCCESS(f"Exported {saved} pages to {out} (backend API: {backend})"))

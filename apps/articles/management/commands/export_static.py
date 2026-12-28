"""Export the public site to static HTML for GitHub Pages hosting.

Backend (Django: Studio, subscriptions API, analytics, AI) still runs on the
device/server. Subscribe forms post to a free form endpoint
(SUBSCRIBE_FORM_ENDPOINT, default FormSubmit AJAX to CONTACT_EMAIL) — the
dead api.kannada.life backend is NOT called from the static site, and the
first-party analytics beacon script is stripped from exported pages.
Everything else is pre-rendered HTML.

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
(function(){
  var M={
    kn:{ok:'ಸಲ್ಲಿಸಲಾಗಿದೆ! ಚಂದಾ ಪಡೆದಿದ್ದಕ್ಕಾಗಿ ಧನ್ಯವಾದಗಳು.',err:'ಕ್ಷಮಿಸಿ, ಈಗ ಸಲ್ಲಿಸಲಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.'},
    hi:{ok:'हो गया! सदस्यता के लिए धन्यवाद।',err:'क्षमा करें, अभी भेजा नहीं जा सका। कृपया फिर कोशिश करें।'},
    en:{ok:'Done! Thanks for subscribing — updates will come to this email.',err:'Sorry, could not subscribe right now. Please try again later.'}
  };
  var lang=document.documentElement.lang||'en';
  var msg=M[lang]||M.en;
  document.querySelectorAll('form[data-cl-subscribe]').forEach(function(form){
    form.addEventListener('submit', function(e){
      e.preventDefault();
      var data={_subject:'kannada.life subscribe ('+lang+')', _template:'table'};
      form.querySelectorAll('input[name]').forEach(function(i){
        if(i.name==='csrfmiddlewaretoken'||i.name==='_next') return;
        if(i.name==='topic_slug'&&!i.value) return;
        data[i.name]=i.value;
      });
      function show(text,cls){ var p=form.parentNode.querySelector('.submsg'); if(!p){ p=document.createElement('p'); form.parentNode.insertBefore(p, form.nextSibling); } p.className='submsg '+cls; p.textContent=text; }
      fetch(form.dataset.clSubscribe, {method:'POST', headers:{'Content-Type':'application/json','Accept':'application/json'}, body: JSON.stringify(data)})
        .then(function(r){ return r.json().catch(function(){return {};}).then(function(j){ return {ok:r.ok, j:j}; }); })
        .then(function(res){
          var success=res.ok && (res.j.success===true || res.j.success==='true');
          if(success){ show(msg.ok,''); form.reset(); }
          else { show(msg.err,'err'); }
        })
        .catch(function(){ show(msg.err,'err'); });
    });
  });
})();
</script>
</body>"""

SEARCH_PAGE = """<!DOCTYPE html><html lang="__LANG__"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Search — kannada.life</title><meta name="robots" content="noindex,follow">
<link rel="stylesheet" href="/static/css/site.css"></head><body>
<header class="topbar"><div class="wrap"><a class="logo" href="/__LANG__/">kannada<span>.life</span></a><nav class="nav"><a href="/__LANG__/schemes/">Schemes</a><a href="/__LANG__/jobs/">Jobs</a><a href="/__LANG__/news/">News</a><a href="/__LANG__/help/">Help</a><span class="langs"><a href="/kn/search/">ಕನ್ನಡ</a><a href="/en/search/">English</a><a href="/hi/search/">हिन्दी</a></span></nav></div></header>
<main class="wrap" style="padding-top:28px;max-width:820px">
<form id="f" style="display:flex;gap:8px;margin-bottom:22px">
<input type="search" name="q" id="q" placeholder="Search…" style="flex:1;padding:13px 15px;border:2px solid #1c1917;border-radius:4px">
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
        subscribe_endpoint = getattr(settings, "SUBSCRIBE_FORM_ENDPOINT", "")
        # Classic (no-JS) form endpoint: FormSubmit AJAX URL minus the /ajax/ segment.
        subscribe_classic = subscribe_endpoint.replace("/ajax/", "/") if "/ajax/" in subscribe_endpoint else subscribe_endpoint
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
            # Subscribe forms -> free form endpoint (FormSubmit AJAX + classic
            # no-JS fallback + _next redirect home). The api.kannada.life
            # backend does not exist in DNS, so it must never be baked in.
            html = html.replace(
                f'action="/{lang}/subscribe/">',
                f'data-cl-subscribe="{subscribe_endpoint}" action="{subscribe_classic}">'
                f'<input type="hidden" name="_next" value="{settings.SITE_URL}/{lang}/">',
            )
            # Drop Django CSRF hidden inputs: meaningless on a static page and
            # their per-export randomness churns every committed HTML file.
            import re as _re

            html = _re.sub(r'<input type="hidden" name="csrfmiddlewaretoken"[^>]*>', "", html)
            # Strip the first-party analytics beacon (posts to the dead backend).
            html = _re.sub(
                r"<script>\s*\(function\(\)\{try\{var vid=localStorage.*?</script>",
                "",
                html,
                flags=_re.DOTALL,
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
            '<title>kannada.life</title></head>'
            '<body style="background:#f4efe3;font-family:Georgia,serif;text-align:center;padding-top:22vh;color:#1c1917">'
            '<p style="font-size:22px">kannada.life</p>'
            '<p><a href="/kn/">ಕನ್ನಡ</a> · <a href="/en/">English</a> · <a href="/hi/">हिन्दी</a></p></body></html>',
            encoding="utf-8",
        )

        # Themed 404 (GitHub Pages serves /404.html for unknown paths)
        (out / "404.html").write_text(
            '<!DOCTYPE html><html lang="kn"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<meta name="theme-color" content="#f4efe3">'
            '<title>ಪುಟ ಸಿಕ್ಕಲಿಲ್ಲ — kannada.life</title><meta name="robots" content="noindex">'
            '<link rel="stylesheet" href="/static/css/site.css"></head><body>'
            '<header class="topbar"><div class="wrap"><a class="logo" href="/kn/">kannada<span>.life</span></a>'
            '<nav class="nav"><a href="/kn/schemes/">ಯೋಜನೆಗಳು</a><a href="/kn/jobs/">ಉದ್ಯೋಗಗಳು</a>'
            '<a href="/kn/news/">ಸುದ್ದಿ</a><span class="langs"><a href="/kn/">ಕನ್ನಡ</a><a href="/en/">English</a><a href="/hi/">हिन्दी</a></span></nav></div></header>'
            '<main><article class="articlewrap"><h1>404 — ಪುಟ ಸಿಕ್ಕಲಿಲ್ಲ</h1>'
            '<p>ಕ್ಷಮಿಸಿ, ನೀವು ಹುಡುಕುತ್ತಿರುವ ಪುಟ ಸಿಗಲಿಲ್ಲ. ಮುಖಪುಟದಿಂದ ಹುಡುಕಬಹುದು ಅಥವಾ ಕೆಳಗಿನ ವಿಭಾಗಗಳನ್ನು ನೋಡಬಹುದು.</p>'
            '<p><a class="btn orange" href="/kn/">ಮುಖಪುಟಕ್ಕೆ ಹೋಗಿ</a> '
            '<a class="btn ghost" href="/kn/news/">ಇತ್ತೀಚಿನ ಅಪ್‌ಡೇಟ್‌ಗಳು</a></p>'
            '</article></main></body></html>',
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

        self.stdout.write(self.style.SUCCESS(f"Exported {saved} pages to {out} (subscribe: {subscribe_endpoint})"))

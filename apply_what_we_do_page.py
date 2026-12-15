from pathlib import Path
import json, re

ROOT = Path('/mnt/data/ges_current_task')

# 1) Align the About Us data with the supplied final WHAT WE DO introduction.
about_json = ROOT / 'data/about-page.json'
about_data = json.loads(about_json.read_text(encoding='utf-8'))
if not about_data:
    raise RuntimeError('about-page.json is empty')
about = about_data[0]
about['focusTitle'] = 'Creating pathways for learning and growth'
about['focusIntro'] = 'GES brings together education, digital skills, leadership, creativity, global opportunities and community support to help young people build skills, access opportunities and contribute to their communities.'
# Keep the six summaries aligned with the canonical What We Do data.
what_data = json.loads((ROOT / 'data/what-we-do.json').read_text(encoding='utf-8'))
about['focusAreas'] = [
    {'number': f'{i+1:02d}', 'title': item['title'], 'summary': item['summary']}
    for i, item in enumerate([x for x in what_data if x.get('published') is True][:6])
]
about_json.write_text(json.dumps(about_data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

# 2) Update about.html What We Do section to match the supplied content and two CTA cards.
about_html = ROOT / 'about.html'
s = about_html.read_text(encoding='utf-8')
start = s.find('<section class="section work-showcase-section about-work-section" id="what-we-do"')
if start < 0:
    raise RuntimeError('Could not locate about.html WHAT WE DO section')
end = s.find('</section>', start)
if end < 0:
    raise RuntimeError('Could not locate end of about.html WHAT WE DO section')
end += len('</section>')
new_section = '''<section class="section work-showcase-section about-work-section" id="what-we-do" aria-labelledby="aboutWhatWeDoTitle"><div class="wrap">
<div class="section-head work-showcase-heading"><div><p class="eyebrow">WHAT WE DO</p><h2 id="aboutWhatWeDoTitle">Creating pathways for learning and growth</h2><p id="aboutFocusIntro">GES brings together education, digital skills, leadership, creativity, global opportunities and community support to help young people build skills, access opportunities and contribute to their communities.</p></div></div>
<div class="work-grid about-what-grid" id="aboutWhatWeDoList"><p class="empty-state">Our areas of work will appear here.</p></div>
</div></section>'''
s = s[:start] + new_section + s[end:]
about_html.write_text(s, encoding='utf-8')

# 3) Replace dedicated About Us > What We Do page main content with the requested structure.
wwd_html = ROOT / 'what-we-do.html'
s = wwd_html.read_text(encoding='utf-8')
s = s.replace('<meta content="Explore GES programs and initiatives." name="description"/>',
              '<meta content="Explore the six areas through which Global Elite Students expands learning, digital skills, leadership, creativity, global opportunities and community support." name="description"/>')
main_start = s.find('<main>')
main_end = s.find('</main>', main_start)
if main_start < 0 or main_end < 0:
    raise RuntimeError('Could not locate main in what-we-do.html')
main_end += len('</main>')
new_main = '''<main>
<section class="section work-showcase-section what-we-do-page-section" aria-labelledby="whatWeDoPageTitle">
  <div class="wrap">
    <div class="section-head work-showcase-heading">
      <div>
        <div class="crumb what-we-do-breadcrumb"><a href="index.html">Home</a> / What We Do</div>
        <p class="eyebrow">WHAT WE DO</p>
        <h1 id="whatWeDoPageTitle">Creating pathways for learning and growth</h1>
        <p>GES brings together education, digital skills, leadership, creativity, global opportunities and community support to help young people build skills, access opportunities and contribute to their communities.</p>
      </div>
    </div>
    <div class="work-grid what-we-do-page-grid" id="whatWeDoPageGrid">
      <p class="empty-state">Our areas of work will appear here.</p>
    </div>
  </div>
</section>
</main>'''
s = s[:main_start] + new_main + s[main_end:]
wwd_html.write_text(s, encoding='utf-8')

# 4) Update the embedded LOCAL_DATA fallback to keep offline/local data in sync.
site_js = ROOT / 'site.js'
js = site_js.read_text(encoding='utf-8')
lines = js.splitlines()
local_line_index = next((i for i, line in enumerate(lines) if line.startswith('const LOCAL_DATA = ')), None)
if local_line_index is None:
    raise RuntimeError('Could not find embedded LOCAL_DATA')
local_line = lines[local_line_index]
raw = local_line[len('const LOCAL_DATA = '):].rstrip(';')
local = json.loads(raw)
local_about = local['data/about-page.json'][0]
local_about['focusTitle'] = about['focusTitle']
local_about['focusIntro'] = about['focusIntro']
local_about['focusAreas'] = about['focusAreas']
lines[local_line_index] = 'const LOCAL_DATA = ' + json.dumps(local, ensure_ascii=False, separators=(',', ':')) + ';'
js = '\n'.join(lines) + '\n'

# 5) Add the same two action cards to About Us' dynamically rendered WHAT WE DO grid.
old_about_render = "aboutWork.innerHTML=areas.length?areas.map(a=>`<article class=\\\"work-card work-card-text-only about-work-card\\\"><div class=\\\"work-card-content\\\"><span class=\\\"work-icon\\\">${aboutIcons[a.slug]||''}</span><h3>${safe(a.title||'')}</h3><p>${safe(a.summary||'')}</p></div></article>`).join(''):'<p class=\\\"empty-state\\\">Areas of work will be added soon.</p>';"
# Replace a stable smaller substring to avoid brittle whole-template matching.
needle = "aboutWork.innerHTML=areas.length?areas.map(a=>`<article class=\\\"work-card work-card-text-only about-work-card\\\"><div class=\\\"work-card-content\\\"><span class=\\\"work-icon\\\">${aboutIcons[a.slug]||''}</span><h3>${safe(a.title||'')}</h3><p>${safe(a.summary||'')}</p></div></article>`).join(''):'<p class=\\\"empty-state\\\">Areas of work will be added soon.</p>';"
replacement = "aboutWork.innerHTML=areas.length?areas.map(a=>`<article class=\\\"work-card work-card-text-only about-work-card\\\" data-work-slug=\\\"${safe(a.slug||'')}\\\"><div class=\\\"work-card-content\\\"><span class=\\\"work-icon\\\">${aboutIcons[a.slug]||''}</span><h3>${safe(a.title||'')}</h3><p>${safe(a.summary||'')}</p></div></article>`).join('')+`<a class=\\\"work-cta-card\\\" href=\\\"programs.html\\\"><span class=\\\"work-cta-icon\\\" aria-hidden=\\\"true\\\">→</span><h3>Explore Our Programs</h3><p>Explore programs that build knowledge, skills and leadership.</p><span class=\\\"work-cta-link\\\">View all programs&nbsp; →</span></a><a class=\\\"work-cta-card\\\" href=\\\"gallery.html\\\"><span class=\\\"work-cta-icon\\\" aria-hidden=\\\"true\\\">▧</span><h3>Our Work in Pictures</h3><p>See moments from GES activities, events and community initiatives.</p><span class=\\\"work-cta-link\\\">View gallery&nbsp; →</span></a>`:'<p class=\\\"empty-state\\\">Areas of work will be added soon.</p>';initWorkGridMotion(aboutWork);"
if needle not in js:
    raise RuntimeError('Could not locate About Us work grid renderer')
js = js.replace(needle, replacement, 1)

# 6) Add a page renderer so the dedicated Home / What We Do page uses the canonical data and same cards.
marker = 'async function initHomeSections(){'
if marker not in js:
    raise RuntimeError('Could not find initHomeSections marker')
page_renderer = r'''async function initWhatWeDoPage(){
 const grid=$('#whatWeDoPageGrid');if(!grid)return;
 const items=(await readList('data/what-we-do.json')).filter(x=>x.published===true).slice(0,6);
 const icons={'education-learning':'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21z"/><path d="M4 5.5v13A2.5 2.5 0 0 1 6.5 16H20M8 7h8M8 10h7"/></svg>','technology-digital-development':'<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="5" width="14" height="14" rx="2"/><path d="M9 9h6v6H9zM9 1v4m6-4v4M9 19v4m6-4v4M1 9h4m-4 6h4m14-6h4m-4 6h4"/></svg>','leadership-personal-development':'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8" r="3"/><path d="M3 20v-1a6 6 0 0 1 12 0v1M16 5.5a3 3 0 0 1 0 5.8M18 14a5 5 0 0 1 3 4.6V20"/></svg>','arts-culture-communication':'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 1 0 0 18h1.2a2 2 0 0 0 1.4-3.4 1.8 1.8 0 0 1 1.3-3.1H18a3 3 0 0 0 3-3c0-4.7-4-8.5-9-8.5Z"/><circle cx="7.5" cy="10" r="1"/><circle cx="11" cy="7" r="1"/><circle cx="15.5" cy="8.5" r="1"/></svg>','opportunities-global-engagement':'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.2"/><path d="M2.8 12h18.4M12 2.8c2.6 2.6 3.8 5.7 3.8 9.2s-1.2 6.6-3.8 9.2c-2.6-2.6-3.8-5.7-3.8-9.2S9.4 5.4 12 2.8Z"/></svg>','community-support-humanitarian-assistance':'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9" cy="8" r="2.6"/><circle cx="17" cy="9" r="2.1"/><path d="M3.5 19a5.5 5.5 0 0 1 11 0M14.5 15.5a4.4 4.4 0 0 1 6 3.5"/></svg>'};
 grid.innerHTML=items.length?items.map((x,i)=>`<article class="work-card work-card-text-only" data-work-slug="${safe(x.slug)}" style="--work-order:${i}"><div class="work-card-content"><span class="work-icon">${icons[x.slug]||''}</span><h3>${safe(x.title)}</h3><p>${safe(x.summary||'')}</p></div></article>`).join('')+`<a class="work-cta-card" href="programs.html"><span class="work-cta-icon" aria-hidden="true">→</span><h3>Explore Our Programs</h3><p>Explore programs that build knowledge, skills and leadership.</p><span class="work-cta-link">View all programs&nbsp; →</span></a><a class="work-cta-card" href="gallery.html"><span class="work-cta-icon" aria-hidden="true">▧</span><h3>Our Work in Pictures</h3><p>See moments from GES activities, events and community initiatives.</p><span class="work-cta-link">View gallery&nbsp; →</span></a>`:'<p class="empty-state">Areas of work will be added soon.</p>';
 initWorkGridMotion(grid);
}

'''
js = js.replace(marker, page_renderer + marker, 1)
# Call it alongside the other page/home initializers.
needle_call = 'initNavigationIcons();initImpactGallery();initProgramDetail();initHomePrograms();initFaqs();initSiteSettings();initAboutPage();initHomePurpose();initHomeSections();'
replace_call = 'initNavigationIcons();initImpactGallery();initProgramDetail();initHomePrograms();initFaqs();initSiteSettings();initAboutPage();initWhatWeDoPage();initHomePurpose();initHomeSections();'
if needle_call not in js:
    raise RuntimeError('Could not find startup initializer sequence')
js = js.replace(needle_call, replace_call, 1)
site_js.write_text(js, encoding='utf-8')

# 7) Add refined responsive card styles and subtle, distinct homepage activity animations.
css = ROOT / 'styles.css'
styles = css.read_text(encoding='utf-8')
styles += r'''

/* GES WHAT WE DO — consistent structure on Home, About Us and the dedicated page. */
.about-what-grid .work-cta-card,
.what-we-do-page-grid .work-cta-card{min-height:218px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;padding:24px 22px;border-radius:16px;background:linear-gradient(135deg,#123b5d 0%,#159a9c 100%);color:#fff;text-decoration:none;box-shadow:0 8px 22px rgba(18,59,93,.13);transition:transform .22s ease,box-shadow .22s ease}
.about-what-grid .work-cta-card:hover,
.what-we-do-page-grid .work-cta-card:hover{transform:translateY(-4px);box-shadow:0 14px 28px rgba(18,59,93,.17)}
.about-what-grid .work-cta-icon,
.what-we-do-page-grid .work-cta-icon{display:grid;place-items:center;width:38px;height:38px;margin-bottom:12px;border-radius:12px;background:rgba(242,184,75,.18);color:#f2b84b;font-size:23px}
.about-what-grid .work-cta-card h3,
.what-we-do-page-grid .work-cta-card h3{margin:0 0 8px;color:#fff;font-size:18px;line-height:1.35}
.about-what-grid .work-cta-card p,
.what-we-do-page-grid .work-cta-card p{margin:0 0 13px;color:#f1f7f8;font-size:13px;line-height:1.65}
.about-what-grid .work-cta-link,
.what-we-do-page-grid .work-cta-link{color:#f2b84b;font-size:13px;font-weight:750}
.about-work-section .work-showcase-heading>div{max-width:800px}
.about-work-section .work-showcase-heading h2{font-size:clamp(27px,3vw,36px)}
.what-we-do-page-section{padding-top:58px;padding-bottom:64px}
.what-we-do-page-section .work-showcase-heading{max-width:830px;margin-bottom:30px!important}
.what-we-do-page-section .what-we-do-breadcrumb{margin:0 0 17px;color:#73818b;font-size:13px;font-weight:600;letter-spacing:0}
.what-we-do-page-section .what-we-do-breadcrumb a{color:#159a9c;text-decoration:none}
.what-we-do-page-section .what-we-do-breadcrumb a:hover{text-decoration:underline}
.what-we-do-page-section .work-showcase-heading h1{margin:0 0 12px;color:#123b5d;font-size:clamp(30px,3.4vw,40px);line-height:1.18}
.what-we-do-page-section .work-showcase-heading>div>p:last-child{max-width:760px;margin:0 auto;color:#647482;font-size:15px;line-height:1.75}
.what-we-do-page-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;align-items:stretch}
.what-we-do-page-grid .work-card-text-only{min-height:176px;padding:20px;border:1px solid #e4e9ec;border-radius:16px;background:#fff;box-shadow:0 5px 18px rgba(18,59,93,.055);display:flex;align-items:stretch}
.what-we-do-page-grid .work-card-content{width:100%;display:flex;flex-direction:column;align-items:flex-start}
.what-we-do-page-grid .work-icon{display:grid;place-items:center;width:42px;height:42px;margin:0 0 14px;border-radius:12px;background:#fff5e4;color:#159a9c}
.what-we-do-page-grid .work-icon svg{width:21px;height:21px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
.what-we-do-page-grid .work-card-text-only h3{margin:0 0 8px;color:#17202a;font-size:16px;line-height:1.4}
.what-we-do-page-grid .work-card-text-only p{margin:0;color:#586775;font-size:13px;line-height:1.65}
.what-we-do-page-grid .work-motion-item{opacity:0;transform:translateY(18px);transition:opacity .65s ease,transform .65s cubic-bezier(.2,.7,.25,1);transition-delay:var(--work-reveal-delay,0ms)}
.what-we-do-page-grid .work-motion-item.work-motion-visible{opacity:1;transform:translateY(0)}
.what-we-do-page-grid .work-card-text-only:hover{transform:translateY(-3px);border-color:rgba(21,154,156,.38);box-shadow:0 12px 25px rgba(18,59,93,.10)}
.what-we-do-page-grid .work-card-text-only:hover .work-icon{transform:translateY(-2px)}
@media(max-width:900px){.about-what-grid,.what-we-do-page-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){.about-what-grid,.what-we-do-page-grid{grid-template-columns:1fr;gap:12px}.about-what-grid .work-cta-card,.what-we-do-page-grid .work-cta-card{min-height:0;padding:21px}.what-we-do-page-section{padding-top:44px;padding-bottom:48px}.what-we-do-page-section>.wrap{width:calc(100% - 32px)}.what-we-do-page-grid .work-card-text-only{min-height:0;padding:20px}}

/* Gentle, subject-specific animated illustrations for all six Home activity cards. */
#whatWeDoList .work-card-text-only{transition:transform .24s ease,border-color .24s ease,box-shadow .24s ease!important}
#whatWeDoList .work-card-text-only:hover{transform:translateY(-4px)!important;border-color:rgba(21,154,156,.38)!important;box-shadow:0 13px 26px rgba(18,59,93,.10)!important}
#whatWeDoList .work-icon svg{transform-box:fill-box;transform-origin:center;will-change:transform}
#whatWeDoList [data-work-slug="education-learning"] .work-icon svg{animation:ges-learning-book 4.2s ease-in-out infinite}
#whatWeDoList [data-work-slug="technology-digital-development"] .work-icon svg{animation:ges-tech-pulse 3.5s ease-in-out infinite}
#whatWeDoList [data-work-slug="leadership-personal-development"] .work-icon svg{animation:ges-leadership-rise 3.8s ease-in-out infinite}
#whatWeDoList [data-work-slug="arts-culture-communication"] .work-icon svg{animation:ges-arts-sway 4.4s ease-in-out infinite}
#whatWeDoList [data-work-slug="opportunities-global-engagement"] .work-icon svg{animation:ges-global-orbit 5.2s ease-in-out infinite}
#whatWeDoList [data-work-slug="community-support-humanitarian-assistance"] .work-icon svg{animation:ges-community-care 3.9s ease-in-out infinite}
#whatWeDoList .work-card-text-only:nth-child(2) .work-icon svg{animation-delay:-.8s}
#whatWeDoList .work-card-text-only:nth-child(3) .work-icon svg{animation-delay:-1.4s}
#whatWeDoList .work-card-text-only:nth-child(4) .work-icon svg{animation-delay:-.5s}
#whatWeDoList .work-card-text-only:nth-child(5) .work-icon svg{animation-delay:-1.8s}
#whatWeDoList .work-card-text-only:nth-child(6) .work-icon svg{animation-delay:-1.1s}
#whatWeDoList .work-cta-icon{display:grid;place-items:center;transition:transform .25s ease}
#whatWeDoList .work-cta-card:hover .work-cta-icon{transform:translateX(4px) rotate(-5deg)}
@keyframes ges-learning-book{0%,100%{transform:translateY(0) rotate(0)}35%{transform:translateY(-2px) rotate(-2deg)}65%{transform:translateY(0) rotate(1deg)}}
@keyframes ges-tech-pulse{0%,100%{transform:scale(1)}45%{transform:scale(1.07)}70%{transform:scale(.98)}}
@keyframes ges-leadership-rise{0%,100%{transform:translateY(0)}40%{transform:translateY(-2px)}60%{transform:translateY(1px)}}
@keyframes ges-arts-sway{0%,100%{transform:rotate(0) scale(1)}35%{transform:rotate(-5deg) scale(1.04)}70%{transform:rotate(4deg) scale(1)}}
@keyframes ges-global-orbit{0%,100%{transform:rotate(0)}50%{transform:rotate(8deg)}}
@keyframes ges-community-care{0%,100%{transform:translateY(0) scale(1)}40%{transform:translateY(-2px) scale(1.04)}75%{transform:translateY(0) scale(.99)}}
@media(prefers-reduced-motion:reduce){
 #whatWeDoList .work-icon svg{animation:none!important;will-change:auto}
 #whatWeDoList .work-card-text-only,#whatWeDoList .work-cta-icon,.what-we-do-page-grid .work-motion-item{transition:none!important}
 #whatWeDoList .work-card-text-only:hover,.what-we-do-page-grid .work-card-text-only:hover{transform:none!important}
}
'''
css.write_text(styles, encoding='utf-8')

print('Applied requested What We Do content, matching cards/CTAs, and homepage icon animations.')

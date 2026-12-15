from pathlib import Path
import re, json
root=Path('/mnt/data/ges_programs')
js=root/'site.js'
s=js.read_text()
start=s.index('async function initProgramDetail(){')
end=s.index('\nasync function initHomePrograms(){', start)
new=r'''async function initProgramDetail(){
 const host=$('#programArticle');if(!host)return;
 const slug=new URLSearchParams(location.search).get('slug');
 const all=(await readList('data/programs.json')).filter(x=>x.published===true);
 const slugify=x=>String(x.slug||x.title||'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
 const p=all.find(x=>slugify(x)===slug);
 if(!p){host.innerHTML='<div class="empty-state program-not-found"><h1>Program not found</h1><p>This program may not be published yet or its link may have changed.</p><a class="btn" href="programs.html">View all programs</a></div>';return;}
 const splitItems=value=>String(value||'').split(/[\n;•]+/).map(x=>x.trim()).filter(Boolean);
 const activities=splitItems(p.activities||p.focusAreas||'');
 const focus=splitItems(p.focusAreas||p.activities||'');
 const others=all.filter(x=>x!==p).slice(0,3);
 const gallery=Array.isArray(p.gallery)?p.gallery.filter(g=>g&&g.image):[];
 const audience=p.audience||'Students and young people';
 const format=p.format||'Details are shared when activities are confirmed';
 host.innerHTML=`<div class="program-breadcrumb"><a href="index.html">Home</a><span>/</span><a href="programs.html">Programs</a><span>/</span><strong>${safe(p.title)}</strong></div>
 <section class="program-detail-hero"><div class="program-detail-copy"><span class="tag">${safe(p.category||'GES Program')}</span><p class="eyebrow">GLOBAL ELITE STUDENTS · PROGRAM AREA</p><h1>${safe(p.title)}</h1><p class="program-lead">${safe(p.tagline||p.summary||'')}</p><p>${safe(p.summary||'')}</p><a class="btn btn-gold program-hero-link" href="contact.html">Ask about this program <span aria-hidden="true">→</span></a></div>${p.image?`<figure class="program-detail-visual"><img class="program-detail-image" src="${safe(validUrl(p.image))}" alt="${safe(p.imageCaption||p.title)}"><figcaption>${safe(p.imageCaption||'GES program area')}</figcaption></figure>`:'<div class="program-detail-image program-image-placeholder"><span>GES PROGRAM</span></div>'}</section>
 <section class="program-detail-section program-overview"><div class="program-section-heading"><p class="eyebrow">ABOUT THIS PROGRAM</p><h2>Learning that opens pathways</h2></div><p class="program-overview-copy">${safe(p.story||p.summary||'')}</p><div class="program-facts program-facts-detailed"><article><span class="program-fact-icon" aria-hidden="true">◎</span><small>Who it is for</small><strong>${safe(audience)}</strong></article><article><span class="program-fact-icon" aria-hidden="true">◷</span><small>Format</small><strong>${safe(format)}</strong></article><article><span class="program-fact-icon" aria-hidden="true">✦</span><small>GES approach</small><strong>Accessible, practical learning</strong></article></div></section>
 <section class="program-detail-section program-focus-section"><div class="program-section-heading"><p class="eyebrow">WHAT YOU CAN EXPLORE</p><h2>Key learning areas</h2><p>Activities and learning themes may include:</p></div><div class="program-focus-grid">${(activities.length?activities:focus).map((x,i)=>`<article><span>${String(i+1).padStart(2,'0')}</span><p>${safe(x)}</p></article>`).join('')}</div></section>
 ${p.whatSetsApart?`<section class="program-detail-section program-distinction"><div class="program-distinction-mark" aria-hidden="true">✦</div><div><p class="eyebrow">OUR APPROACH</p><h2>Learning with purpose</h2><p>${safe(p.whatSetsApart)}</p></div></section>`:''}
 ${gallery.length?`<section class="program-detail-section program-gallery-section"><div class="program-section-heading"><p class="eyebrow">IN THE FIELD</p><h2>Learning, creativity and community</h2><p>Visuals for this program area. Illustrative images are labelled; approved GES activity photos can be added through the content panel.</p></div><div class="program-photo-grid">${gallery.map(g=>`<figure><img src="${safe(validUrl(g.image))}" alt="${safe(g.caption||p.title)}" loading="lazy"><figcaption>${safe(g.caption||p.title)}</figcaption></figure>`).join('')}</div></section>`:''}
 <section class="program-detail-section program-participate"><div><p class="eyebrow">TAKE THE NEXT STEP</p><h2>Interested in this learning area?</h2><p>Follow GES announcements for confirmed activities, learning resources, eligibility and participation details. Specific schedules, places and registration steps are shared when available.</p></div><div class="program-action-buttons"><a class="btn btn-gold" href="opportunities.html">Explore opportunities <span aria-hidden="true">→</span></a><a class="btn btn-outline" href="contact.html">Contact GES</a></div></section>
 ${others.length?`<section class="program-detail-section other-programs"><p class="eyebrow">EXPLORE MORE</p><h2>Discover other GES programs</h2><p class="other-programs-intro">Explore more areas of learning, creativity and youth development.</p><div class="card-grid">${others.map(x=>`<a class="card content-card program-related-card" href="program-detail.html?slug=${encodeURIComponent(slugify(x))}"><div class="program-list-image">${imageBlock(x.image,x.imageCaption||x.title)}</div><div class="card-body"><span class="tag">${safe(x.category||'GES Program')}</span><h3>${safe(x.title)}</h3><p>${safe(x.summary||'')}</p><span class="program-learn-more">Learn more&nbsp; →</span></div></a>`).join('')}</div><a class="text-link" href="programs.html">View all programs →</a></section>`:''}
 <section class="program-movement-cta"><div class="program-movement-glow" aria-hidden="true"></div><p class="eyebrow">GET INVOLVED</p><h2>Be part of the movement</h2><p>Whether you are a young learner, volunteer, organization or supporter, there is a place to contribute to the GES community.</p><div class="program-movement-actions"><a class="btn btn-gold" href="get-involved.html#donate">Donate</a><a class="btn btn-light-outline" href="volunteer.html">Volunteer With Us</a><a class="btn btn-light-outline" href="partner.html">Partner With Us</a></div></section>`;
 document.title=p.title+' | GES Programs';
}
'''
s=s[:start]+new+s[end:]
js.write_text(s)

# Update programs directory copy and closing CTA
p=root/'programs.html'; h=p.read_text()
h=h.replace('<p class="eyebrow">PROGRAMS</p><h1>Pathways for Every Learner</h1><p>Discover the nine areas that support learning, skills and opportunity.</p>', '<p class="eyebrow">OUR PROGRAMS</p><h1>Pathways for Learning, Growth &amp; Opportunity</h1><p>Explore GES learning areas designed to help young people build knowledge, practical skills, confidence and meaningful connections.</p>')
h=h.replace('<div class="section-head"><div><p class="eyebrow">GES PROGRAMS</p><h2>Explore our areas</h2></div></div>', '<div class="section-head"><div><p class="eyebrow">LEARN · CREATE · CONNECT</p><h2>Explore our program areas</h2><p class="section-intro">Select a program to discover its focus, learning themes and ways to stay informed.</p></div></div>')
h=h.replace('<p class="small-note">These pages introduce GES areas of work. Specific courses, schedules, partnerships and registration opportunities will be announced separately when confirmed.</p>', '<p class="small-note">Each program page introduces an area of GES work. Specific courses, schedules, partnerships, eligibility and registration opportunities are announced separately when confirmed.</p>')
old='<section class="callout"><div class="wrap callout-inner"><div><p class="eyebrow">Take part</p><h2>Have an idea for a program?</h2><p>Contact GES to discuss a possible activity or collaboration.</p></div><a class="btn btn-gold" href="contact.html">Contact GES</a></div></section>'
newcta='<section class="program-movement-cta"><div class="program-movement-glow" aria-hidden="true"></div><p class="eyebrow">GET INVOLVED</p><h2>Be part of the movement</h2><p>Whether you are a young learner, volunteer, organization or supporter, you can help turn ideas into meaningful learning and community action.</p><div class="program-movement-actions"><a class="btn btn-gold" href="get-involved.html#donate">Donate</a><a class="btn btn-light-outline" href="volunteer.html">Volunteer With Us</a><a class="btn btn-light-outline" href="partner.html">Partner With Us</a></div></section>'
h=h.replace(old,newcta)
p.write_text(h)

# Append design system styles for program directory/detail pages
css=root/'styles.css'; c=css.read_text()
c += r'''

/* GES programs — polished directory and individual program pages */
.programs-page-intro{max-width:760px}
#programList{align-items:stretch;gap:24px}
#programList .program-list-card{border:1px solid rgba(18,59,93,.10);border-radius:18px;background:#fff;box-shadow:0 8px 28px rgba(17,34,51,.055);transition:transform .25s ease,box-shadow .25s ease,border-color .25s ease;text-decoration:none}
#programList .program-list-card:hover{transform:translateY(-5px);box-shadow:0 18px 38px rgba(17,34,51,.11);border-color:rgba(217,173,85,.55)}
#programList .program-list-card .card-body{padding:23px}
#programList .program-list-card h3{font-size:clamp(19px,2vw,23px);line-height:1.3;margin:10px 0}
#programList .program-list-card .tag{letter-spacing:.06em;text-transform:uppercase;font-size:10px}
.program-breadcrumb{display:flex;flex-wrap:wrap;gap:9px;align-items:center;padding:28px 0 20px;color:#7b8791;font-size:13px}
.program-breadcrumb a{color:#123b5d;text-decoration:none}.program-breadcrumb strong{color:#263746;font-weight:650}
.program-detail-hero{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(340px,.95fr);gap:clamp(28px,5vw,64px);align-items:center;padding:28px 0 54px}
.program-detail-copy .eyebrow{margin:13px 0 12px;color:#c94a12;font-size:11px;font-weight:800;letter-spacing:.16em}
.program-detail-copy h1{max-width:680px;margin:0 0 18px;font-size:clamp(36px,5vw,58px);line-height:1.08;letter-spacing:-.035em;color:#102f49}
.program-detail-copy>p:not(.eyebrow){max-width:650px;color:#53616c;line-height:1.8}
.program-detail-copy .program-lead{font-size:19px;font-weight:600;color:#253d50!important;line-height:1.55}
.program-hero-link{margin-top:16px}
.program-detail-visual{margin:0;min-width:0}.program-detail-image{width:100%;height:auto;aspect-ratio:5/4;object-fit:cover;border-radius:22px;box-shadow:0 18px 44px rgba(13,34,51,.14)}
.program-detail-visual figcaption{margin:9px 4px 0;color:#82909a;font-size:11px;line-height:1.5}
.program-detail-section{padding:clamp(34px,5vw,66px) 0}
.program-section-heading{max-width:760px;margin-bottom:26px}.program-section-heading h2,.program-detail-section>h2{font-size:clamp(27px,3.4vw,39px);line-height:1.2;color:#123b5d;margin:7px 0 12px;letter-spacing:-.025em}.program-section-heading>p:not(.eyebrow){color:#687680;line-height:1.75}
.program-overview{border-top:1px solid #e8edf0;border-bottom:1px solid #e8edf0}
.program-overview-copy{max-width:900px;font-size:17px;line-height:1.9;color:#4d5d68}
.program-facts-detailed{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:30px}
.program-facts-detailed article{display:grid;grid-template-columns:42px 1fr;column-gap:12px;align-items:center;padding:18px;border:1px solid #e8edf0;border-radius:15px;background:#fbfcfc}
.program-fact-icon{grid-row:span 2;width:42px;height:42px;border-radius:12px;background:#fff3e8;color:#d65314;display:grid;place-items:center;font-size:22px}
.program-facts-detailed small{font-size:11px;color:#8a969e;text-transform:uppercase;letter-spacing:.08em}.program-facts-detailed strong{font-size:14px;color:#1d3548;line-height:1.45}
.program-focus-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:15px}
.program-focus-grid article{display:flex;gap:15px;align-items:flex-start;padding:21px;border:1px solid #e8edf0;border-radius:15px;background:#fff;box-shadow:0 5px 18px rgba(16,47,73,.035)}
.program-focus-grid article>span{flex:0 0 34px;width:34px;height:34px;border-radius:10px;background:#123b5d;color:#fff;display:grid;place-items:center;font-size:11px;font-weight:800}
.program-focus-grid article p{margin:3px 0 0;color:#31495b;font-weight:650;line-height:1.55}
.program-distinction{display:grid;grid-template-columns:66px 1fr;gap:20px;align-items:start;padding:34px;border-radius:20px;background:linear-gradient(120deg,#f5f8fa,#fff8f1);border:1px solid #edf0f1}
.program-distinction-mark{width:58px;height:58px;border-radius:17px;background:#f2b84b;color:#123b5d;display:grid;place-items:center;font-size:25px}.program-distinction h2{margin:5px 0 10px;color:#123b5d;font-size:27px}.program-distinction p:last-child{max-width:850px;color:#596873;line-height:1.8;margin:0}
.program-photo-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}.program-photo-grid figure{margin:0;min-width:0}.program-photo-grid img{width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;border-radius:15px}.program-photo-grid figcaption{padding:9px 3px;color:#71808a;font-size:12px;line-height:1.5}
.program-participate{display:flex;justify-content:space-between;gap:30px;align-items:center;padding:34px;border-radius:20px;background:#f5f8f9}.program-participate>div:first-child{max-width:700px}.program-participate h2{margin:6px 0 10px;color:#123b5d;font-size:clamp(25px,3vw,34px)}.program-participate p:not(.eyebrow){color:#5b6972;line-height:1.75;margin:0}.program-action-buttons{display:flex;gap:10px;flex-wrap:wrap;flex-shrink:0}
.program-movement-cta{position:relative;isolation:isolate;overflow:hidden;margin:44px 0 58px;padding:clamp(44px,6vw,76px) 24px;text-align:center;border-radius:22px;background:#101112;color:#fff}
.program-movement-glow{position:absolute;z-index:-1;width:440px;height:300px;left:-120px;top:-110px;background:radial-gradient(ellipse,rgba(214,83,20,.28),transparent 70%);filter:blur(16px)}
.program-movement-cta .eyebrow{color:#f2b84b;font-size:11px;font-weight:800;letter-spacing:.16em}.program-movement-cta h2{margin:10px 0 13px;color:#fff;font-size:clamp(30px,4.5vw,48px);letter-spacing:-.03em}.program-movement-cta>p:not(.eyebrow){max-width:680px;margin:0 auto;color:#d5dce1;line-height:1.8;font-size:16px}.program-movement-actions{display:flex;justify-content:center;gap:12px;flex-wrap:wrap;margin-top:27px}.program-movement-cta .btn{min-width:150px;border-radius:999px}.btn-light-outline{display:inline-flex;align-items:center;justify-content:center;padding:12px 22px;border:1px solid rgba(255,255,255,.42);border-radius:999px;color:#fff;background:rgba(255,255,255,.07);font-weight:700;text-decoration:none;transition:background .2s,border-color .2s}.btn-light-outline:hover{background:rgba(255,255,255,.16);border-color:#f2b84b;color:#fff}
.program-not-found{margin:70px auto;max-width:700px;text-align:center;padding:40px}
@media(max-width:900px){.program-detail-hero{grid-template-columns:1fr 1fr;gap:26px}.program-focus-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.program-photo-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.program-participate{align-items:flex-start;flex-direction:column}.program-facts-detailed{grid-template-columns:1fr}}
@media(max-width:620px){.program-detail-hero{grid-template-columns:1fr;padding-top:10px}.program-detail-copy h1{font-size:36px}.program-detail-image{aspect-ratio:16/10}.program-focus-grid,.program-photo-grid{grid-template-columns:1fr}.program-distinction{grid-template-columns:1fr;padding:24px}.program-facts-detailed{gap:10px}.program-participate{padding:25px 20px}.program-action-buttons{width:100%}.program-action-buttons .btn{flex:1}.program-movement-cta{margin:28px 0 38px;border-radius:16px}.program-movement-actions{flex-direction:column;align-items:stretch;max-width:320px;margin:24px auto 0}.program-movement-actions .btn{width:100%}.program-breadcrumb{padding-top:18px;font-size:12px}}
'''
css.write_text(c)

# Update README with operational notes
readme=root/'README_FA.txt'
r=readme.read_text(encoding='utf-8')
r += '''\n\n============================================================\nبه‌روزرسانی بخش پروگرام‌ها – نوامبر ۲۰۲۶\n============================================================\n\n- صفحه programs.html اکنون فهرست پروگرام‌های منتشرشده GES را از data/programs.json می‌خواند.\n- با کلیک روی هر کارت یا Learn more، صفحه اختصاصی همان پروگرام از طریق program-detail.html?slug=... باز می‌شود.\n- محتوای صفحه جزئیات شامل معرفی، مخاطبان، شیوه اجرا، حوزه‌های یادگیری، رویکرد GES، گالری و پروگرام‌های مرتبط است.\n- در پایین صفحه فهرست پروگرام‌ها و هر صفحه جزئیات، بخش Be part of the movement با دکمه‌های Donate، Volunteer With Us و Partner With Us قرار دارد.\n- برای تغییر یا پنهان‌کردن پروگرام، از پنل مدیریت بخش «برنامه‌ها» فایل data/programs.json را ویرایش و گزینه «نشر شود؟» را فعال یا غیرفعال کنید.\n- برای تغییر عکس، متن، فعالیت‌ها، مخاطبان و شیوه اجرا، همان رکورد پروگرام را در پنل مدیریت ویرایش کنید.\n- عکس‌های فعلی برخی پروگرام‌ها نمونه/تصویری هستند؛ توضیحات آن‌ها این موضوع را مشخص می‌کند. برای نمایش فعالیت واقعی، عکس‌های تأییدشده GES را جایگزین کنید.\n- زمان‌بندی، ثبت‌نام، گواهی و همکاری با ارائه‌دهندگان فقط پس از تأیید رسمی اعلام شود.\n'''
readme.write_text(r,encoding='utf-8')

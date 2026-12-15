from pathlib import Path
p=Path('/mnt/data/ges_flip/about.html')
s=p.read_text()
s=s.replace('A Story Worth Turning Through','The Story of GES')
s=s.replace('Discover the journey of Global Elite Students — from its beginnings in Afghanistan to its wider outlook today.','Turn through the history, founding leadership, areas of work, and Afghan roots of Global Elite Students.')
s=s.replace('Every organization has a beginning. The GES story began in Afghanistan with a student-focused initiative and grew through shared ideas, learning, service, and the commitment of young people.','Global Elite Students began in Afghanistan in 2016 as a youth-led initiative known as Afghan Elite Students. Its story has been shaped by a continuing commitment to education, shared learning, and opportunities for young people.')
s=s.replace('These pages trace that journey — its roots, its development, the people who helped shape it, and the work it continues to strengthen.','This book presents the organization’s beginnings, its development into GES, the people behind its founding, and the work it continues to advance.')
s=s.replace('Its early identity was rooted in supporting students, encouraging learning, and connecting young people with educational opportunities in their communities.','From the beginning, the initiative brought a student-centred focus to learning and educational opportunity. Its Afghan roots remain an important part of GES’s identity today.')
s=s.replace('As the initiative matured, its work took shape through wider collaboration, new areas of activity, and a growing commitment to support students and communities.','Over time, the initiative developed its activities, departments, ideas, and community engagement while maintaining its focus on learning and opportunities across Afghanistan.')
s=s.replace('The organization’s development has been shaped by the commitment and collaboration of its founding leadership.','GES’s journey has been shaped by the leadership and continued collaboration of its founding team.')
s=s.replace('Leading GES since its beginning in 2016.','Founded the initiative in 2016 and has led its development as President.')
s=s.replace('Working alongside the President and contributing to organizational progress, departmental development, and new initiatives.','Worked alongside the President, contributing to organizational progress, departmental development, and the advancement of ideas and initiatives.')
s=s.replace('Together, they have helped advance the organization’s ideas, shape its development, and bring young people, volunteers, and collaborators together around learning and opportunity.','Their shared work has supported the organization’s development and helped bring young people, volunteers, and collaborators together around learning and opportunity.')
s=s.replace('What this journey continues to strengthen','What GES continues to advance')
s=s.replace('Explore the locations where GES has established coverage. Select a marker or province to focus the map.','Explore GES coverage across six Afghan provinces. Select a marker or province name to view its location.')
s=s.replace('Markers identify provincial administrative centres as reference points; they do not represent province boundaries.','Markers show city-centre reference points within the listed provinces; they do not indicate provincial boundaries or office addresses.')
s=s.replace('From Afghan Roots<br/>to a Worldwide Outlook','An Afghan Beginning<br/>A Wider Outlook')
s=s.replace('Turn pages with the controls, use the arrow keys, or swipe across the page on touch screens. Map markers remain interactive.','Use the page controls, arrow keys, or swipe to turn pages. The map remains interactive when its page is open.')
p.write_text(s)

css=Path('/mnt/data/ges_flip/assets/ges-about-story.css')
css.write_text(css.read_text()+'''\n\n/* Final storybook refinement: readable book proportions and consistent page rhythm. */
.ges-storybook-section{padding:58px 0 68px}
.ges-storybook-section>.ges-storybook-wrap{width:min(1120px,calc(100% - 40px));max-width:1120px}
.ges-storybook-heading{margin-bottom:25px}
.ges-storybook-heading h2{font-size:clamp(30px,3.1vw,39px)}
.ges-storybook-heading .story-heading-lead{font-size:13px}
.ges-storybook{max-width:1060px}
.ges-storybook-stage{height:650px;border-radius:12px;background:linear-gradient(90deg,#cfc5b2 0%,#eee8dc 2%,#f8f4eb 49.7%,#d8cfbf 50%,#f8f4eb 50.3%,#eee8dc 98%,#cfc5b2 100%);box-shadow:0 18px 42px rgba(24,39,48,.13),0 4px 12px rgba(18,59,93,.07)}
.ges-storybook-page{padding:31px 34px 29px}
.ges-book-page-top{font-size:7px;letter-spacing:.11em}
.ges-book-page-content{padding:25px 0 48px}
.ges-book-page-content h3{font-size:clamp(23px,2vw,28px);line-height:1.2;margin-bottom:14px}
.ges-book-page-content>p:not(.ges-book-kicker):not(.ges-book-small-note):not(.story-map-caption):not(.ges-book-map-note){font-size:12px;line-height:1.78;margin-bottom:12px}
.ges-book-opening{padding-top:48px}
.ges-book-opening h3{font-size:30px;max-width:390px}
.ges-book-chapter-number{font-size:65px}
.ges-book-highlight{margin-top:20px;padding:13px 15px}
.ges-book-margin-note{margin-top:18px;padding:12px 14px}
.ges-book-founder{padding:12px 13px}
.ges-book-founder h4{font-size:14px}
.ges-book-founder p{font-size:10px}
.ges-book-commitments{gap:7px;margin-top:14px}
.ges-book-commitments li{padding:7px 0}
.ges-book-commitments li p{font-size:10px;line-height:1.48}
.ges-book-map-page .ges-book-page-content{padding-top:13px}
.ges-book-map-page .ges-coverage-map{height:230px;min-height:210px}
.ges-book-map-page .ges-book-page-content h3{font-size:21px}
.ges-book-map-page .ges-book-page-lead{font-size:10px!important;line-height:1.5!important;margin-bottom:9px!important}
.ges-book-office-content{padding-top:37px}
.ges-book-office-mark{width:65px;height:65px;margin:15px auto 18px}
.ges-book-address{font-size:19px!important}
.ges-storybook-controls{margin-top:13px;gap:11px}
.ges-book-control,.ges-book-close-button{min-height:40px}
.ges-storybook-hint{font-size:10px}
@media(max-width:760px){
 .ges-storybook-section{padding:46px 0 54px}
 .ges-storybook-section>.ges-storybook-wrap{width:min(100% - 26px,560px)}
 .ges-storybook-stage{height:720px;border-radius:10px;background:linear-gradient(90deg,#d7cebf,#f8f4eb 5%,#fffdf7 95%,#d7cebf)}
 .ges-storybook-page{padding:27px 25px 30px}
 .ges-book-page-content{padding-top:24px}
 .ges-book-opening{padding-top:52px}
 .ges-book-page-content h3{font-size:26px}
 .ges-book-opening h3{font-size:30px}
 .ges-book-page-content>p:not(.ges-book-kicker):not(.ges-book-small-note):not(.story-map-caption):not(.ges-book-map-note){font-size:12px;line-height:1.8}
 .ges-book-map-page .ges-book-page-content{padding-top:12px}
 .ges-book-map-page .ges-coverage-map{height:245px;min-height:225px}
 .ges-book-office-content{padding-top:43px}
 .ges-storybook-turn-leaf{width:100%}
}
@media(max-width:420px){
 .ges-storybook-stage{height:740px}
 .ges-storybook-page{padding:24px 20px 29px}
 .ges-book-page-top{font-size:6.5px}
 .ges-book-page-content h3{font-size:24px}
 .ges-book-opening h3{font-size:27px}
 .ges-book-map-page .ges-coverage-map{height:225px;min-height:210px}
 .ges-book-map-toolbar{font-size:7px}
 .ges-book-map-toolbar button{font-size:7px}
 .ges-book-provinces .story-province-jump{font-size:8px}
}
''')

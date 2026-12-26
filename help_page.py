# Help pages: /help, /ru/help, /hi/help, /ml/help, /ur/help.
# Texts: src/help-data.json, the one text file for the site, the bot and the posts (published as /assets/help-data.json).
# Interface words: src/help-ui.json. Pictures: assets/help/screen_<section>_<step>.jpg, Russian ones end with _ru.
# The whole text is in the page, so it reads without scripts and search engines see it; help.js only shows one part at a time.
import html, json, os, re

HELP = {'en': '/help', 'ru': '/ru/help', 'hi': '/hi/help', 'ml': '/ml/help', 'ur': '/ur/help'}
ORDER = {'ru': [['start', 'ru_signup'], ['ru_qr', 'ru_cash', 'ru_usdt'], ['send_test', 'send_upi', 'ru_help']],
         'uae': [['start', 'uae_signup'], ['uae_cash', 'uae_usdt', '#bank'], ['send_test', 'send_upi', 'uae_help']]}
ICON = {'start': '★', 'signup': 'ID', 'qr': 'QR', 'cash': '₽', 'usdt': '₮', 'upi': '₹', 'test': '✓', 'help': '?', 'bank': 'B'}
WAYS = {'ru': ['ru-qr', 'ru-cash', 'ru-usdt'], 'ae': ['uae-cash', 'uae-usdt', None]}   # top-up methods on the landing pages, in page order
# Words for the page itself and for the links to it from the other pages.
HS = {
    'en': dict(title='Barkat Help: send money to India step by step', desc='Short guides with pictures: sign up, top up your balance in Russia or the UAE, send rupees to UPI or a bank account, check a transfer.',
               steps='See every step with pictures', howto='How to do it', faq='More help: step-by-step guides with pictures', foot='Help: step by step'),
    'ru': dict(title='Помощь Barkat: как отправить деньги в Индию по шагам', desc='Короткие инструкции с картинками: регистрация, пополнение баланса в России и ОАЭ, перевод рупий на UPI или счёт, проверка перевода.',
               steps='Посмотреть каждый шаг с картинками', howto='Как это сделать', faq='Ещё помощь: инструкции по шагам с картинками', foot='Помощь: по шагам'),
    'hi': dict(title='Barkat मदद: भारत पैसे कैसे भेजें, कदम दर कदम', desc='तस्वीरों के साथ छोटे निर्देश: रजिस्ट्रेशन, रूस या यूएई में बैलेंस भरना, UPI या बैंक खाते में रुपये भेजना, ट्रांसफर जाँचना।',
               steps='हर कदम तस्वीरों के साथ देखें', howto='यह कैसे करें', faq='और मदद: तस्वीरों के साथ कदम दर कदम निर्देश', foot='मदद: कदम दर कदम'),
    'ml': dict(title='Barkat സഹായം: ഇന്ത്യയിലേക്ക് പണം അയക്കുന്നത് എങ്ങനെ, ഘട്ടം ഘട്ടമായി', desc='ചിത്രങ്ങളുള്ള ചെറിയ നിർദ്ദേശങ്ങൾ: രജിസ്ട്രേഷൻ, റഷ്യയിലോ യുഎഇയിലോ ബാലൻസ് നിറയ്ക്കൽ, UPI-യിലേക്കോ ബാങ്ക് അക്കൗണ്ടിലേക്കോ രൂപ അയക്കൽ, ട്രാൻസ്ഫർ പരിശോധിക്കൽ.',
               steps='ഓരോ ഘട്ടവും ചിത്രങ്ങളോടെ കാണുക', howto='ഇത് എങ്ങനെ ചെയ്യാം', faq='കൂടുതൽ സഹായം: ചിത്രങ്ങളുള്ള ഘട്ടം ഘട്ടമായ നിർദ്ദേശങ്ങൾ', foot='സഹായം: ഘട്ടം ഘട്ടമായി'),
    'ur': dict(title='Barkat مدد: بھارت پیسے کیسے بھیجیں، قدم بہ قدم', desc='تصویروں کے ساتھ مختصر ہدایات: رجسٹریشن، روس یا امارات میں بیلنس بھرنا، UPI یا بینک اکاؤنٹ میں روپے بھیجنا، ٹرانسفر چیک کرنا۔',
               steps='ہر قدم تصویروں کے ساتھ دیکھیں', howto='یہ کیسے کریں', faq='مزید مدد: تصویروں کے ساتھ قدم بہ قدم ہدایات', foot='مدد: قدم بہ قدم'),
}
UI = json.load(open('src/help-ui.json', encoding='utf-8'))
for _k in HS: HS[_k]['nav'] = UI[_k]['help']


def data():
    d = json.load(open('src/help-data.json', encoding='utf-8'))
    for f in d:
        for s in f['steps']: s['img'] = s['img'].replace('focus_', 'screen_')
    return d


def txt(s, lg):
    # Step texts in Hindi, Malayalam and Urdu name the buttons in English, in straight quotes, as the pictures show them.
    # The name is kept together and left to right, so an Urdu line does not tear it apart.
    s = html.escape(s, quote=False)
    if lg in ('hi', 'ml', 'ur'):
        s = re.sub(r'"([^"<>]+)"', lambda m: (f'<bdi class="ui" dir="ltr">“{m[1]}”</bdi>' if m[1].isascii() else f'<bdi>“{m[1]}”</bdi>'), s)
    return s


def link(lg, where=''):
    return HELP[lg] + (('#' + where) if where else '')


def pages(B):
    D = data(); by = {f['id']: f for f in D}; out = []
    assert [f['id'] for f in D] == ['start', 'ru_signup', 'ru_qr', 'ru_cash', 'ru_usdt', 'send_upi', 'send_test', 'ru_help', 'uae_signup', 'uae_cash', 'uae_usdt', 'uae_help'], 'help-data.json: the list of guides changed'
    for lg, _name in B.LNAME:
        L = B.LANGS[lg]; t = UI[lg]; h = HS[lg]; sfx = '_ru' if lg == 'ru' else ''
        esc = lambda s: html.escape(s, quote=True)
        n = lambda k: esc(t['nsteps'].replace('{n}', str(k)))
        flag = lambda c: f'<span class="hflag {c}" aria-hidden="true"></span>'

        def cty(c):
            return f'<a class="hcty" href="#{c}">{flag(c)}<span><b>{esc(t["c"][c])}</b><small>{esc(t["ch"][c])}</small></span><span class="hchev" aria-hidden="true">›</span></a>'

        def row(i, c):
            if i == '#bank':
                return f'<div class="hrow soon"><span class="hic">{ICON["bank"]}</span><span><b>{esc(t["bank"])}</b><small>{esc(t["bankHint"])}</small></span><span class="hpill">{esc(t["soon"])}</span></div>'
            f = by[i]; x = f['t'][lg]; k = 'start' if i == 'start' else i.split('_')[1]; ic = 'AED' if i == 'uae_cash' else ICON.get(k, '•')
            return f'<a class="hrow" href="#{f["hash"]}"><span class="hic{" s" if len(ic) > 1 else ""}" aria-hidden="true">{ic}</span><span><b>{esc(x["menu"])}</b><small>{esc(x["hint"])}</small></span><span class="hn">{n(len(f["steps"]))}</span></a>'

        def lst(c):
            groups = ''.join(f'<p class="hkick">{esc(t["g"][k])}</p><div class="hrows">{"".join(row(i, c) for i in ids)}</div>' for k, ids in enumerate(ORDER[c]))
            return f'<section class="hv" data-v="{c}" id="{c}"><div class="hhere"><span>{flag(c)}{esc(t["c"][c])}</span><a class="hcrumb" href="#home">{esc(t["change"])}</a></div><h2 class="hq">{esc(t["whatQ"])}</h2>{groups}</section>'

        def step(f, i, s):
            y = s['t'][lg]; sid = f'{f["hash"]}-{i}'
            more = ''.join([f'<p><b>{esc(t["see"])}</b> {txt(y["see"], lg)}</p>' if y.get('see') else ''] + [f'<p>{txt(m, lg)}</p>' for m in y.get('more') or []]
                           + ([f'<ul>{"".join(f"<li>{txt(m, lg)}</li>" for m in y["wrong"])}</ul>'] if y.get('wrong') else []))
            warn = f'<p class="hwarn{"" if y.get("kind") == "safe" else " limit"}"><i aria-hidden="true">!</i><span>{txt(y["warn"], lg)}</span></p>' if y.get('warn') else ''
            # a step can point to another guide ("go": its id): a link under the advice
            go = f'<p class="hgo"><a href="#{by[s["go"]]["hash"]}">{esc(h["howto"])}: {esc(by[s["go"]]["t"][lg]["menu"])}</a></p>' if s.get('go') else ''
            return f'''<div class="hstep" id="{sid}"><div class="hsth"><span class="hnum">{i}</span><h3>{txt(y["title"], lg)}</h3></div>
<div class="hshot"><img src="/assets/help/{s["img"]}{sfx}.jpg" width="926" height="1175" loading="lazy" decoding="async" alt="{esc(y["title"])}"></div>
<p class="hdo">{txt(y["do"], lg)}</p>{warn}{go}{f'<details><summary>{esc(t["more"])}</summary>{more}</details>' if more else ''}</div>'''

        def guide(f):
            x = f['t'][lg]; c = f['country']                      # 'ru', 'uae' or 'all' (the guide is in both lists)
            nxt = ''
            for cc in (['ru', 'uae'] if c == 'all' else [c]):
                ids = [i for g in ORDER[cc] for i in g if i[0] != '#']; k = ids.index(f['id'])
                if k < len(ids) - 1:
                    nf = by[ids[k + 1]]
                    nxt += f'<a class="hbtn l" href="#{nf["hash"]}"{f" data-nc={cc}" if c == "all" else ""}>{esc(t["nextG"])}: {esc(nf["t"][lg]["menu"])}</a>'
            back = '#home' if c == 'all' else '#' + c
            bot = B.BOT + ('' if c == 'all' else '?start=' + ('russia' if c == 'ru' else 'uae') + '_' + lg)
            steps = ''.join(step(f, i, s) for i, s in enumerate(f['steps'], 1))
            return f'''<article class="hv hguide" data-v="g" data-c="{c}" id="{f["hash"]}"><a class="hcrumb" href="{back}" data-back>‹ {esc(t["all"])}</a><h2 class="hq">{esc(x["name"])}</h2>
<p class="hintro">{txt(x["intro"], lg)}</p><p class="hmeta">{n(len(f["steps"]))}</p>{steps}
<div class="hend"><h3>{esc(t["endT"])}</h3><div class="hbtns"><a class="hbtn" href="{bot}">{esc(t["openBot"])}</a><a class="hbtn l" href="{B.MGR}">{esc(t["writeMgr"])}</a>{nxt}<a class="hbtn l" href="{back}" data-back>{esc(t["all"])}</a></div></div></article>'''

        contacts = [('@barkat_app_bot', B.BOT), ('@barkat_help', B.MGR), ('@barkat_app', B.CH), (B.MAIL, 'mailto:' + B.MAIL), ('mybarkat.com', B.SITE)]
        path = HELP[lg]
        alts = [(k, p) for k, p in HELP.items()] + [('x-default', HELP['en'])]
        hd = B.head(L, h['title'], h['desc'], path, alts, ld=[B.ORG]).replace('</head>',
            f'<link rel="stylesheet" href="/assets/help.css?v={B.VER}"><script>document.documentElement.className+=" hjs";setTimeout(function(){{if(!window.__hp)document.documentElement.className=document.documentElement.className.replace(" hjs","")}},4000)</script></head>')
        foot = B.final_and_foot(L); foot = foot[foot.index('<footer'):].replace('</body>', f'<script src="/assets/help.js?v={B.VER}" defer></script></body>')
        page = hd + f'''<header class="hero slim htop"><div class="w">{B.nav(L, None, path)}<div class="hhero"><div class="eyebrow"><i></i>{esc(t["help"])}</div><h1>{esc(t["h1"])}</h1><p class="sub">{esc(t["sub"])}</p></div></div></header>
<main class="help"><div class="w">
<section class="hv" data-v="home" id="home"><h2 class="hq">{esc(t["whereQ"])}</h2><p class="hlead">{esc(t["whereLead"])}</p><div class="hctys">{cty("ru")}{cty("uae")}</div></section>
{lst("ru")}{lst("uae")}
{"".join(guide(f) for f in D)}
<section class="hcontacts"><h2>{esc(t["contacts"])}</h2><ul>{"".join(f'<li><a href="{u}" dir="ltr">{esc(a)}</a></li>' for a, u in contacts)}</ul><p class="hsafe">{esc(t["safe"])}</p><p class="hsafe">{esc(t["foot"])}</p></section>
</div></main>''' + foot
        assert '\u2014' not in page and not re.search('[\u2190-\u21ff]', page), lg
        out.append((path, page))
    return out


def assets(B):
    # the shared text file, with the picture names the site uses
    os.makedirs(B.OUT + '/assets', exist_ok=True)
    open(B.OUT + '/assets/help-data.json', 'w', encoding='utf-8').write('[\n' + ',\n'.join(json.dumps(f, ensure_ascii=False, separators=(',', ':')) for f in data()) + '\n]\n')
    for f in ('help.css', 'help.js'): open(f'{B.OUT}/assets/{f}', 'w', encoding='utf-8').write(open('src/' + f, encoding='utf-8').read())


def missing_pictures(B):
    need = [f'{s["img"]}{x}.jpg' for f in data() for s in f['steps'] for x in ('', '_ru')]
    return [p for p in need if not os.path.exists(f'{B.OUT}/assets/help/{p}')]

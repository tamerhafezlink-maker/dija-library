#!/usr/bin/env python3
"""
يبني index.html:
  • لوجو DIJA (SVG مدمج)
  • بوابة دخول (SHA-256 للباسورد — مش تشفير حقيقي)
  • بحث لايف في كل المشاريع (البيانات مدمجة = يشتغل أوفلاين)
  • تصميم داكن حديث

الاستخدام:
  python3 make_index.py
  DIJA_PASSWORD='كلمتي' python3 make_index.py
"""
import json, hashlib, os, re, pathlib, html, collections

ROOT = pathlib.Path(__file__).resolve().parent
rows = json.loads((ROOT / "data_dija.json").read_text(encoding="utf-8"))

# كلمة السر: env → ملف محفوظ → الافتراضي (بترتيب الأولوية)
HASH_FILE = ROOT / "pwd_hash.txt"
_env = os.environ.get("DIJA_PASSWORD", "").strip()
if _env:
    PWD_HASH = hashlib.sha256(_env.encode()).hexdigest()
    HASH_FILE.write_text(PWD_HASH, encoding="utf-8")
elif HASH_FILE.exists() and len(HASH_FILE.read_text(encoding="utf-8").strip()) == 64:
    PWD_HASH = HASH_FILE.read_text(encoding="utf-8").strip()
else:
    PWD_HASH = hashlib.sha256(b"dija2026").hexdigest()
    HASH_FILE.write_text(PWD_HASH, encoding="utf-8")

total = len(rows)
cats = collections.Counter(r.get("Category") or "غير مصنّف" for r in rows)
build = sum(1 for r in rows if (r.get("role") or "").upper() == "BUILD")

PILLAR_NAMES = {
    "P1": "جذب العملاء والبيع", "P2": "المال والعقود والامتثال",
    "P3": "التشغيل: مصنع ومخزون ولوجستيات", "P4": "قطاعات جاهزة للبيع",
    "P5": "التواصل والأتمتة والتعريب", "P6": "الحضور الرقمي والقياس",
    "P7": "التوظيف والموارد البشرية", "P8": "قوائم عملاء B2B",
}
# ── المحاور: الأرقام الحقيقية من LIBRARY_8_PILLARS.md (مصدر الحقيقة) ──
PILLARS_SRC = ROOT.parent / "LIBRARY_8_PILLARS.md"
pc = {}
if PILLARS_SRC.exists():
    txt = PILLARS_SRC.read_text(encoding="utf-8")
    for m in re.finditer(r"^##\s*(\d)\)\s*([^—\n]+?)\s*—\s*(\d+)\s*مشروع", txt, re.M):
        idx, name, n = m.group(1), m.group(2).strip(), int(m.group(3))
        pc["P" + idx] = (name, n)
if not pc:  # fallback: صفر بدل أرقام غلط
    pc = {f"P{i}": (PILLAR_NAMES[f"P{i}"], 0) for i in range(1, 9)}

# ── بيانات البحث: مضغوطة للحد الأدنى ──
pack = []
for r in rows:
    pack.append([
        r.get("Repo_Name") or "",
        int(r.get("stars") or 0),
        (r.get("license") or "—").replace("NOASSERTION", "—"),
        r.get("Category") or "",
        (r.get("role") or "BUILD").upper(),
        (r.get("Use_Case") or r.get("desc") or "")[:110],
        1 if (r.get("tag") or "").upper() == "API" else 0,
        1 if (r.get("tag") or "").upper() == "SKILLS" else 0,
        1 if (r.get("tag") or "").upper() == "MEDIA" else 0,
        1 if (r.get("Owner") == "drive" or r.get("source") == "drive") else 0,
    ])
DATA_JS = json.dumps(pack, ensure_ascii=False, separators=(",", ":"))

CATS_JS = json.dumps(sorted(cats.keys()), ensure_ascii=False)

pillar_rows = "\n".join(
    f'<tr><td class="pk">{k}</td><td>{html.escape(v[0])}</td>'
    f'<td class="num">{v[1]}</td></tr>' for k, v in sorted(pc.items())
)

def logo(size_css="", uid="a"):
    return f"""<svg class="logo" viewBox="0 0 64 64" role="img" aria-label="DIJA Library" style="{size_css}">
<defs>
<linearGradient id="grad-{uid}" x1="0" y1="0" x2="1" y2="1">
<stop offset="0%" stop-color="#4ade80"/><stop offset="100%" stop-color="#22d3ee"/>
</linearGradient>
</defs>
<rect x="2" y="2" width="60" height="60" rx="16" fill="#12151c" stroke="url(#grad-{uid})" stroke-width="2.5"/>
<path d="M18 16h12a14 14 0 0 1 0 28H18z" fill="none" stroke="url(#grad-{uid})" stroke-width="4.5" stroke-linejoin="round"/>
<path d="M18 16v28" stroke="url(#grad-{uid})" stroke-width="4.5" stroke-linecap="round"/>
<circle cx="30" cy="30" r="3.2" fill="#4ade80"/>
<path d="M46 20v16M46 44v2" stroke="#22d3ee" stroke-width="4" stroke-linecap="round" opacity=".85"/>
</svg>"""

LOGO_GATE = logo("width:66px;height:66px;margin-bottom:12px", "gate")
LOGO_HEAD = logo("width:46px;height:46px;flex:0 0 46px", "head")

ICON_SEARCH = """<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>"""
ICON_LOCK = """<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" style="vertical-align:-3px;margin-inline-end:5px"><rect x="4" y="11" width="16" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>"""

PAGE = f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>مكتبة DIJA — {total} مشروع</title>
<style>
*{{box-sizing:border-box}}
:root{{
  --bg:#0b0d12; --bg2:#0f1218; --card:#151922; --card2:#1b202b;
  --line:#242a36; --line2:#2f3846;
  --txt:#e9ecf3; --dim:#8e98a9; --dim2:#6b7484;
  --acc:#4ade80; --acc2:#22d3ee; --warn:#fbbf24;
  --r:14px;
}}
html,body{{margin:0;padding:0}}
body{{
  background:
    radial-gradient(1200px 600px at 85% -10%, rgba(74,222,128,.10), transparent 60%),
    radial-gradient(900px 500px at 10% 0%, rgba(34,211,238,.08), transparent 55%),
    var(--bg);
  color:var(--txt);
  font-family:system-ui,-apple-system,"Segoe UI",Tahoma,"Noto Kufi Arabic",sans-serif;
  line-height:1.65; -webkit-font-smoothing:antialiased;
}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 18px 64px}}
a{{color:inherit}}

/* ───────── login ───────── */
#gate{{
  position:fixed;inset:0;z-index:100;display:flex;align-items:center;justify-content:center;
  background:radial-gradient(700px 400px at 50% 0%,rgba(74,222,128,.10),transparent 60%),var(--bg);
  padding:20px;
}}
#gate .box{{
  width:100%;max-width:380px;background:linear-gradient(180deg,var(--card2),var(--card));
  border:1px solid var(--line2);border-radius:20px;padding:34px 26px 26px;text-align:center;
  box-shadow:0 24px 60px -20px rgba(0,0,0,.9);
}}
#gate .logo{{width:66px;height:66px;margin-bottom:12px}}
#gate h1{{font-size:1.3rem;margin:0 0 4px;letter-spacing:.2px}}
#gate p{{color:var(--dim);font-size:.85rem;margin:0 0 22px}}
#gate input{{
  width:100%;padding:13px 16px;border-radius:11px;border:1px solid var(--line2);
  background:#0e1219;color:var(--txt);font-size:1rem;text-align:center;outline:none;
  font-family:inherit;letter-spacing:.05em;
}}
#gate input:focus{{border-color:var(--acc);box-shadow:0 0 0 3px rgba(74,222,128,.13)}}
#gate button{{
  width:100%;margin-top:12px;padding:13px;border:0;border-radius:11px;cursor:pointer;
  background:linear-gradient(135deg,var(--acc),#22c55e);color:#06240f;font-weight:700;
  font-size:1rem;font-family:inherit;transition:.15s;
}}
#gate button:hover{{filter:brightness(1.08)}}
#gate .err{{color:#f87171;font-size:.82rem;margin-top:10px;min-height:18px}}

/* ───────── header ───────── */
header{{display:flex;align-items:center;gap:14px;padding:26px 0 18px}}
header .logo{{width:46px;height:46px;flex:0 0 auto}}
.brand h1{{font-size:1.32rem;margin:0;line-height:1.25}}
.brand span{{color:var(--dim);font-size:.82rem}}
.spacer{{flex:1}}
.lock{{
  background:transparent;border:1px solid var(--line2);color:var(--dim);border-radius:10px;
  padding:8px 13px;font-size:.8rem;cursor:pointer;font-family:inherit;transition:.15s;
}}
.pfbtn{{
  display:inline-flex;align-items:center;gap:6px;text-decoration:none;
  border:1px solid #cdAA60;color:#e3c98d;background:rgba(205,170,96,.08);
  border-radius:10px;padding:8px 14px;font-size:.8rem;font-weight:700;transition:.15s;
}}
.pfbtn:hover{{background:#cdAA60;color:#0b1f3a}}
.lock:hover{{color:var(--txt);border-color:var(--line2);background:var(--card)}}

/* ───────── search ───────── */
.searchbox{{position:sticky;top:0;z-index:20;padding:10px 0 14px;background:linear-gradient(180deg,var(--bg) 65%,transparent)}}
.search{{position:relative}}
.search input{{
  width:100%;padding:15px 48px 15px 44px;border-radius:14px;font-size:1rem;font-family:inherit;
  background:var(--card2);border:1px solid var(--line2);color:var(--txt);outline:none;transition:.15s;
}}
.search input::placeholder{{color:var(--dim2)}}
.search input:focus{{border-color:var(--acc);box-shadow:0 0 0 4px rgba(74,222,128,.10)}}
.search .ico{{position:absolute;inset-inline-start:15px;top:50%;transform:translateY(-50%);color:var(--dim2);font-size:1.05rem}}
.search .kbd{{
  position:absolute;inset-inline-end:12px;top:50%;transform:translateY(-50%);
  font-size:.7rem;color:var(--dim2);border:1px solid var(--line2);border-radius:6px;padding:2px 7px;
}}

/* ───────── chips ───────── */
.chips{{display:flex;gap:7px;flex-wrap:wrap;margin:2px 0 16px}}
.chip{{
  background:var(--card);border:1px solid var(--line);color:var(--dim);
  border-radius:999px;padding:5px 12px;font-size:.76rem;cursor:pointer;
  font-family:inherit;transition:.13s;white-space:nowrap;
}}
.chip:hover{{border-color:var(--acc2);color:var(--txt);background:var(--card2)}}
.chip.on{{border-color:var(--acc);color:var(--acc);background:rgba(74,222,128,.10)}}
.chip.api{{border-color:rgba(56,189,248,.45);color:#7dd3fc}}
.chip.api.on{{border-color:#38bdf8;color:#38bdf8;background:rgba(56,189,248,.12)}}
.chip.skl{{border-color:rgba(167,139,250,.45);color:#c4b5fd}}
.chip.skl.on{{border-color:#a78bfa;color:#a78bfa;background:rgba(167,139,250,.12)}}
.chip.med{{border-color:rgba(251,146,60,.45);color:#fdba74}}
.chip.med.on{{border-color:#fb923c;color:#fb923c;background:rgba(251,146,60,.12)}}
.chip b{{font-weight:600;opacity:.65;font-size:.72rem;margin-inline-start:4px}}
.chip.mine{{border-color:rgba(201,162,39,.55);color:#e3c46a;background:rgba(201,162,39,.08)}}
.chip.mine.on{{border-color:#c9a227;color:#f0d78a;background:rgba(201,162,39,.18)}}

/* ───────── stats ───────── */
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(128px,1fr));gap:10px;margin:6px 0 26px}}
.stat{{
  background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid var(--line);
  border-radius:var(--r);padding:14px 16px;
}}
.stat b{{display:block;font-size:1.5rem;color:var(--acc);font-variant-numeric:tabular-nums;line-height:1.2}}
.stat span{{color:var(--dim);font-size:.78rem}}

/* ───────── results ───────── */
#count{{color:var(--dim);font-size:.86rem;margin:0 0 10px;display:none}}
#count.show{{display:block}}
#results{{display:grid;gap:8px}}
.hit{{
  display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;
  padding:13px 16px;text-decoration:none;transition:.13s;
}}
.hit:hover{{border-color:var(--acc);background:var(--card2);transform:translateX(-2px)}}
.hit .top{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}
.hit .name{{font-weight:600;font-size:.97rem;direction:ltr;unicode-bidi:isolate}}
.hit .star{{color:var(--warn);font-size:.8rem;font-variant-numeric:tabular-nums}}
.hit .lic{{font-size:.7rem;color:var(--dim);border:1px solid var(--line2);border-radius:5px;padding:1px 6px}}
.hit .lic.bad{{color:#f87171;border-color:#7f1d1d}}
.hit .cat{{font-size:.72rem;color:var(--acc2);background:rgba(34,211,238,.08);border-radius:5px;padding:1px 7px}}
.hit p{{margin:5px 0 0;color:var(--dim);font-size:.82rem;line-height:1.55}}
mark{{background:rgba(74,222,128,.22);color:var(--acc);border-radius:3px;padding:0 2px}}

/* ───────── cards ───────── */
h2{{font-size:.95rem;margin:26px 0 12px;color:var(--dim);font-weight:600;letter-spacing:.3px}}
.files{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:10px}}
.f{{
  display:block;background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid var(--line);
  border-radius:var(--r);padding:16px 18px;text-decoration:none;transition:.15s;
}}
.f:hover{{border-color:var(--acc);transform:translateY(-2px)}}
.f .t{{font-weight:600;font-size:.95rem;margin-bottom:3px}}
.f .d{{color:var(--dim);font-size:.8rem}}
.f.main{{grid-column:1/-1;border-color:rgba(74,222,128,.55);background:linear-gradient(135deg,rgba(74,222,128,.10),rgba(34,211,238,.05))}}

/* ───────── tables ───────── */
table{{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:var(--r);overflow:hidden;font-size:.88rem}}
td{{padding:9px 15px;border-bottom:1px solid var(--line)}}
tr:last-child td{{border-bottom:0}}
.num{{text-align:left;color:var(--acc);font-variant-numeric:tabular-nums;width:64px}}
.pk{{color:var(--dim2);font-size:.78rem;width:44px}}
footer{{margin-top:38px;padding-top:18px;border-top:1px solid var(--line);color:var(--dim2);font-size:.76rem;line-height:1.8}}
@media(max-width:560px){{
  .brand h1{{font-size:1.1rem}}
  header{{padding:18px 0 12px}}
  .stat b{{font-size:1.25rem}}
}}
</style>
</head>
<body>

<div id="gate">
  <div class="box">
    {LOGO_GATE}
    <h1>مكتبة DIJA</h1>
    <p>مدخل خاص · {total} مشروع</p>
    <form id="loginForm" autocomplete="off">
      <input id="pwd" type="password" placeholder="كلمة السر" autocomplete="current-password" autofocus>
      <button type="submit">دخول</button>
    </form>
    <div class="err" id="err"></div>
  </div>
</div>

<div class="wrap" id="app" style="display:none">
  <header>
    {LOGO_HEAD}
    <div class="brand">
      <h1>مكتبة DIJA</h1>
      <span>مشاريع مفتوحة المصدر · مصنّفة ومُراجَعة</span>
    </div>
    <div class="spacer"></div>
    <a class="pfbtn" href="https://tamerhafezlink-maker.github.io/tamer-portfolio/" target="_blank" rel="noopener">🌐 البورتفوليو</a>
    <button class="lock" id="logout">{ICON_LOCK}قفل</button>
  </header>

  <div class="searchbox">
    <div class="search">
      <span class="ico">{ICON_SEARCH}</span>
      <input id="q" type="search" placeholder="ابحث في {total} مشروع… (اسم · تصنيف · استخدام · رخصة)" autocomplete="off">
      <span class="kbd">/</span>
    </div>
  </div>

  <div class="stats">
    <div class="stat"><b>{total}</b><span>مستودع</span></div>
    <div class="stat"><b>{len(cats)}</b><span>تصنيف</span></div>
    <div class="stat"><b>{build}</b><span>للبيع/البناء</span></div>
    <div class="stat"><b>{total-build}</b><span>قوائم عملاء</span></div>
  </div>

  <div class="chips" id="chips"></div>
  <div id="count"></div>
  <div id="results"></div>

  <div id="home">
    <h2>الملفات</h2>
    <div class="files">
      <a class="f main" href="LIBRARY_FULL.html">
        <div class="t">★ المكتبة الكاملة — بحث وفلترة وCSV</div>
        <div class="d">كل الـ{total} في ملف واحد · يشتغل أوفلاين</div>
      </a>
      <a class="f" href="ALL_PROJECTS_TABLE.html"><div class="t">جدول كل المشاريع</div><div class="d">فلترة بالتصنيف والرخصة</div></a>
      <a class="f" href="DIJA_LIBRARY.xlsx"><div class="t">ملف Excel</div><div class="d">{total} صف</div></a>
      <a class="f" href="LIBRARY_8_PILLARS.md"><div class="t">المحاور الثمانية</div><div class="d">P1 → P8</div></a>
      <a class="f" href="data_dija.json"><div class="t">البيانات الخام</div><div class="d">JSON للقراءة الآلية</div></a>
      <a class="f" href="https://tamerhafezlink-maker.github.io/tamer-portfolio/" target="_blank" rel="noopener"><div class="t">🌐 البورتفوليو التنفيذي</div><div class="d">الموقع الشخصي · CV ودراسات الحالة</div></a>
    </div>

    <h2>المحاور الثمانية</h2>
    <table>{pillar_rows}</table>
  </div>

  <footer>
    MIT / Apache آمن للبيع · AGPL خطر على SaaS · fair-code ممنوع إعادة البيع<br>
    <span id="stamp"></span>
  </footer>
</div>

<script>
const DATA = {DATA_JS};
const CATS = {CATS_JS};
const HASH = "{PWD_HASH}";
const KEY = "dija_lib_ok";

async function sha256(s){{
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return [...new Uint8Array(buf)].map(b=>b.toString(16).padStart(2,"0")).join("");
}}

async function tryLogin(pwd){{
  const h = await sha256(pwd);
  if (h === HASH) {{ sessionStorage.setItem(KEY,"1"); unlock(); return true; }}
  return false;
}}

function unlock(){{
  document.getElementById("gate").style.display = "none";
  document.getElementById("app").style.display = "block";
  document.getElementById("q").focus();
  render("");
}}

document.getElementById("loginForm").addEventListener("submit", async (e)=>{{
  e.preventDefault();
  const v = document.getElementById("pwd").value;
  const ok = await tryLogin(v);
  if (!ok) {{
    document.getElementById("err").textContent = "كلمة السر غلط";
    document.getElementById("pwd").value = "";
  }}
}});

document.getElementById("logout").addEventListener("click", ()=>{{
  sessionStorage.removeItem(KEY);
  location.reload();
}});

const esc = (s)=> String(s).replace(/[&<>"']/g, c=>({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));

function hl(text, q){{
  const safe = esc(text);
  if(!q) return safe;
  try {{
    return safe.replace(new RegExp("("+q.replace(/[.*+?^${{}}()|[\\]\\\\]/g,"\\\\$&")+")","gi"), "<mark>$1</mark>");
  }} catch(_) {{ return safe; }}
}}

const qEl = document.getElementById("q");
const resEl = document.getElementById("results");
const cntEl = document.getElementById("count");

function render(q){{
  const query = (q||"").trim().toLowerCase();
  const apiMode = query === "__api__";
  const sklMode = query === "__skills__";
  const medMode = query === "__media__";
  const mineMode = query === "__mine__";
  const tagMode = apiMode || sklMode || medMode || mineMode;
  const tagIdx = apiMode ? 6 : sklMode ? 7 : medMode ? 8 : 9;
  document.getElementById("home").style.display = query ? "none" : "block";

  if (!query){{
    resEl.innerHTML = "";
    cntEl.textContent = "";
    cntEl.classList.remove("show");
    [...chipsEl.children].forEach(c=>c.classList.remove("on"));
    return;
  }}

  const words = query.split(/\\s+/).filter(Boolean);
  const hits = [];
  for (const r of DATA){{
    if (tagMode){{ if (r[tagIdx]===1 && hits.length <= 250) hits.push(r); continue; }}
    const hay = (r[0]+" "+r[3]+" "+r[5]+" "+r[2]).toLowerCase();
    if (!words.every(w=> hay.includes(w))) continue;
    hits.push(r);
    if (hits.length > 60) break;
  }}
  hits.sort((a,b)=> b[1]-a[1]);

  cntEl.classList.add("show");
  cntEl.innerHTML = hits.length
    ? (mineMode
        ? `<b style="color:var(--acc)">${{hits.length}}</b> مشروع من مشاريعي — حزم وأرشيفات على الدرايف`
        : apiMode
        ? `<b style="color:var(--acc)">${{hits.length}}</b> مشروع API · أدوات مطوّرين`
        : sklMode
        ? `<b style="color:var(--acc)">${{hits.length}}</b> مكتبة مهارات · Skills`
        : medMode
        ? `<b style="color:var(--acc)">${{hits.length}}</b> استوديو صور وفيديو AI`
        : `<b style="color:var(--acc)">${{hits.length}}</b> نتيجة${{hits.length>60?" (أول 60)":""}}`)
    : "مفيش نتيجة — جرّب كلمة أقصر";

  resEl.innerHTML = hits.slice(0, tagMode?250:60).map(r=>{{
    const lic = r[2]||"—";
    const bad = /AGPL|GPL/i.test(lic);
    return `<a class="hit" href="https://github.com/${{encodeURI(r[0])}}" target="_blank" rel="noopener">
      <div class="top">
        <span class="name">${{hl(r[0], tagMode?"":q.trim())}}</span>
        <span class="star">★ ${{r[1].toLocaleString("en-US")}}</span>
        <span class="lic ${{bad?"bad":""}}">${{esc(lic)}}</span>
        <span class="cat">${{esc(r[3])}}</span>
      </div>
      <p>${{hl(r[5], tagMode?"":q.trim())}}</p>
    </a>`;
  }}).join("");
}}

// ── chips التصنيفات ──
const chipsEl = document.getElementById("chips");
const catCount = {{}};
for (const r of DATA) catCount[r[3]] = (catCount[r[3]]||0)+1;
const topCats = Object.entries(catCount).sort((a,b)=>b[1]-a[1]).slice(0,10);
const apiN = DATA.filter(r=>r[6]===1).length;
const sklN = DATA.filter(r=>r[7]===1).length;
const medN = DATA.filter(r=>r[8]===1).length;
const mineN = DATA.filter(r=>r[9]===1).length;
chipsEl.innerHTML =
  `<button class="chip api" data-cat="__api__">🔌 APIs وأدوات المطوّرين<b>${{apiN}}</b></button>` +
  `<button class="chip skl" data-cat="__skills__">🧩 مكتبات مهارات Skills<b>${{sklN}}</b></button>` +
  `<button class="chip med" data-cat="__media__">🎬 AI صور وفيديو<b>${{medN}}</b></button>` +
  `<button class="chip mine" data-cat="__mine__">🏠 مشاريعي وأرشيفاتي<b>${{mineN}}</b></button>` +
  topCats.map(([c,n])=>
    `<button class="chip" data-cat="${{esc(c)}}">${{esc(c)}}<b>${{n}}</b></button>`
  ).join("");
let apiOn = false, sklOn = false, medOn = false, mineOn = false;
chipsEl.addEventListener("click", (e)=>{{
  const b = e.target.closest(".chip");
  if (!b) return;
  const cat = b.dataset.cat;
  if (cat === "__mine__"){{
    mineOn = !mineOn; apiOn = false; sklOn = false; medOn = false;
    qEl.value = "";
    [...chipsEl.children].forEach(c=>c.classList.toggle("on", mineOn && c.dataset.cat===cat));
    render(mineOn ? "__mine__" : "");
    return;
  }}
  if (cat === "__api__"){{
    apiOn = !apiOn; sklOn = false; medOn = false;
    qEl.value = "";
    [...chipsEl.children].forEach(c=>c.classList.toggle("on", apiOn && c.dataset.cat===cat));
    render(apiOn ? "__api__" : "");
    return;
  }}
  if (cat === "__media__"){{
    medOn = !medOn; apiOn = false; sklOn = false;
    qEl.value = "";
    [...chipsEl.children].forEach(c=>c.classList.toggle("on", medOn && c.dataset.cat===cat));
    render(medOn ? "__media__" : "");
    return;
  }}
  if (cat === "__skills__"){{
    sklOn = !sklOn; apiOn = false; medOn = false;
    qEl.value = "";
    [...chipsEl.children].forEach(c=>c.classList.toggle("on", sklOn && c.dataset.cat===cat));
    render(sklOn ? "__skills__" : "");
    return;
  }}
  apiOn = false; sklOn = false; medOn = false; mineOn = false;
  const same = qEl.value === cat;
  qEl.value = same ? "" : cat;
  [...chipsEl.children].forEach(c=>c.classList.toggle("on", !same && c.dataset.cat===cat));
  render(qEl.value);
}});

let t;
qEl.addEventListener("input", (e)=>{{
  clearTimeout(t);
  if (apiOn || sklOn || medOn || mineOn){{ apiOn = false; sklOn = false; medOn = false; mineOn = false; [...chipsEl.children].forEach?.((c)=>c.classList.remove("on")); }}
  const v = e.target.value;
  t = setTimeout(()=>render(v), 110);
}});

document.addEventListener("keydown", (e)=>{{
  if (e.key === "/" && document.activeElement !== qEl){{
    e.preventDefault(); qEl.focus();
  }}
}});

document.getElementById("stamp").textContent = "آخر بناء: {__import__('datetime').datetime.now().strftime('%Y-%m-%d')}";

if (sessionStorage.getItem(KEY)) unlock();
</script>
</body>
</html>
"""
(ROOT / "index.html").write_text(PAGE, encoding="utf-8")
print(f"✅ index.html · {total} مشروع · {len(cats)} تصنيف · حمولة البيانات {len(DATA_JS)//1024}KB · بوابة دخول مفعّلة")

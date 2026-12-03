#!/usr/bin/env python3
"""يبني index.html من data_dija.json — الأرقام دايمًا صح."""
import json, re, collections, pathlib, html

ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT / "data_dija.json"
rows = json.loads(DATA.read_text(encoding="utf-8"))

total = len(rows)
cats = collections.Counter(r.get("Category") or "غير مصنّف" for r in rows)
build = sum(1 for r in rows if (r.get("role") or "").upper() == "BUILD")
client = sum(1 for r in rows if (r.get("role") or "").upper() == "CLIENT")

PILLARS = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8"]
PILLAR_NAMES = {
    "P1": "جذب العملاء والبيع", "P2": "المال والعقود والامتثال",
    "P3": "التشغيل: مصنع ومخزون ولوجستيات", "P4": "قطاعات جاهزة للبيع",
    "P5": "التواصل والأتمتة والتعريب", "P6": "الحضور الرقمي والقياس",
    "P7": "التوظيف والموارد البشرية", "P8": "قوائم عملاء B2B",
}
# المحاور محسوبة من التصنيفات الحقيقية لو مفيش حقل pillar
pillar_counts = collections.Counter()
PILLAR_MAP = {
    "P1": ("مبيعات", "تسويق", "ليدز", "عملاء", "crm", "واتساب", "بريد"),
    "P2": ("مال", "فاتور", "محاسب", "عقود", "امتثال", "ضريب"),
    "P3": ("مخزون", "مصنع", "لوجست", "مشتريات", "ERP", "MES", "POS"),
    "P4": ("قطاعات", "ضيافة", "عياد", "مدارس", "مطاعم", "عقار"),
    "P5": ("أتمتة", "تعريب", "تواصل", "n8n", "بوت"),
    "P6": ("SEO", "تحليل", "موقع", "هبوط", "تصميم"),
    "P7": ("توظيف", "موارد", "HR"),
    "P8": ("B2B", "قوائم"),
}
for r in rows:
    cat = (r.get("Category") or "")
    for p, kws in PILLAR_MAP.items():
        if any(k.lower() in cat.lower() for k in kws):
            pillar_counts[p] += 1
            break

top = cats.most_common(8)

def esc(s): return html.escape(str(s))

pillar_rows = "\n".join(
    f'<tr><td><b>{p}</b></td><td>{esc(PILLAR_NAMES[p])}</td><td class="num">{pillar_counts.get(p,0)}</td></tr>'
    for p in PILLARS
)
cat_rows = "\n".join(
    f'<tr><td>{esc(c)}</td><td class="num">{n}</td></tr>' for c, n in top
)

PAGE = f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>مكتبة DIJA — {total} مشروع</title>
<style>
:root{{--bg:#0f1115;--card:#181b22;--line:#262b36;--txt:#e8eaf0;--dim:#9aa3b2;--acc:#4ade80}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--txt);font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;line-height:1.7}}
.wrap{{max-width:920px;margin:0 auto;padding:44px 20px}}
h1{{font-size:2rem;margin:0 0 6px}}
.sub{{color:var(--dim);margin:0 0 28px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin-bottom:30px}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}}
.stat b{{display:block;font-size:1.6rem;color:var(--acc)}}
.stat span{{color:var(--dim);font-size:.85rem}}
a.card{{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 20px;margin-bottom:10px;text-decoration:none;color:inherit;transition:.15s}}
a.card:hover{{border-color:var(--acc);transform:translateY(-2px)}}
a.card b{{display:block;font-size:1.02rem;margin-bottom:2px}}
a.card span{{color:var(--dim);font-size:.88rem}}
.big{{border-color:var(--acc);background:linear-gradient(180deg,rgba(74,222,128,.08),transparent)}}
h2{{font-size:1.1rem;margin:34px 0 10px;color:var(--dim);font-weight:600}}
table{{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;font-size:.92rem}}
td{{padding:9px 14px;border-bottom:1px solid var(--line)}}
tr:last-child td{{border-bottom:0}}
.num{{text-align:left;color:var(--acc);font-variant-numeric:tabular-nums;width:70px}}
footer{{margin-top:34px;padding-top:18px;border-top:1px solid var(--line);color:var(--dim);font-size:.8rem}}
</style>
</head>
<body>
<div class="wrap">
  <h1>📚 مكتبة DIJA</h1>
  <p class="sub">مكتبة مشاريع مفتوحة المصدر — مصنّفة ومُراجَعة</p>

  <div class="stats">
    <div class="stat"><b>{total}</b><span>مستودع</span></div>
    <div class="stat"><b>{len(cats)}</b><span>تصنيف</span></div>
    <div class="stat"><b>{build}</b><span>للبيع/البناء</span></div>
    <div class="stat"><b>{client}</b><span>قوائم عملاء</span></div>
  </div>

  <a class="card big" href="LIBRARY_FULL.html">
    <b>⭐ المكتبة الكاملة — بحث وفلترة</b>
    <span>كل الـ{total} في ملف واحد · يشتغل أوفلاين · تصدير CSV</span>
  </a>
  <a class="card" href="ALL_PROJECTS_TABLE.html"><b>جدول كل المشاريع</b><span>فلترة بالتصنيف والدور والرخصة</span></a>
  <a class="card" href="DIJA_LIBRARY.xlsx"><b>ملف Excel</b><span>{total} صف · للمشاركة والتعديل</span></a>
  <a class="card" href="LIBRARY_8_PILLARS.md"><b>المحاور الثمانية</b><span>P1 → P8</span></a>
  <a class="card" href="data_dija.json"><b>البيانات الخام</b><span>JSON · للقراءة الآلية</span></a>

  <h2>المحاور الثمانية</h2>
  <table>{pillar_rows}</table>

  <h2>أكبر التصنيفات</h2>
  <table>{cat_rows}</table>

  <footer>
    راجع رخصة كل مستودع قبل الاستخدام التجاري · MIT/Apache آمن · AGPL خطر على SaaS · fair-code ممنوع إعادة البيع<br>
    آخر تحديث: {pathlib.Path(ROOT/'data_dija.json').stat().st_mtime and __import__('datetime').datetime.now().strftime('%Y-%m-%d')}
  </footer>
</div>
</body>
</html>
"""
(ROOT / "index.html").write_text(PAGE, encoding="utf-8")
print(f"✅ index.html — {total} مشروع · {len(cats)} تصنيف")

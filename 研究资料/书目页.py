"""由同一书夹的文库索引.json 重建离线目录。仅使用 Python 标准库。"""

import json
from pathlib import Path
from urllib.parse import urlsplit


BASE = Path(__file__).resolve().parents[1] / "文献研读记录"


def safe_url(url):
    try:
        parsed = urlsplit(url)
    except (TypeError, ValueError):
        return False
    return (
        parsed.scheme in {"https", "http"}
        and parsed.netloc.lower() in {"www.marxists.org", "marxists.org"}
        and not any(ord(c) < 32 for c in url)
    )


def clean(value):
    return " ".join(str(value or "").split())


def build_index(raw):
    sources = []
    errors = []
    by_url = {}
    skipped = 0
    for url, item in raw.items():
        title = clean(item.get("title")) or url
        if item.get("error") or not safe_url(url):
            errors.append([title, url if safe_url(url) else ""])
            continue
        entries = item.get("links") or {}
        source_id = len(sources)
        count = 0
        for link, name in entries.items():
            if not safe_url(link):
                skipped += 1
                continue
            label = clean(name) or urlsplit(link).path.rsplit("/", 1)[-1] or link
            by_url.setdefault(link, []).append([source_id, label])
            count += 1
        sources.append([title, url, item.get("level", 0), count])
    return {
        "sources": sources,
        "rows": list(by_url.items()),
        "errors": errors,
        "skipped": skipped,
    }


PAGE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta name="color-scheme" content="light dark">
<title>文库目录 · 新马克思主义</title>
<style>
:root{--paper:#f8f5ee;--ink:#222520;--muted:#64655b;--red:#a52d22;--line:#d4cfc2;--focus:#fffdf8;--serif:"Songti SC","STSong","Noto Serif CJK SC","SimSun",serif}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.7 system-ui,"Microsoft YaHei",sans-serif}
main,header,footer{width:min(1040px,91%);margin:auto}
a{color:inherit;text-decoration:none}
a:hover{text-decoration:underline;text-underline-offset:4px;color:var(--red)}
button,input,select{font:inherit;color:inherit;background:var(--focus);border:1px solid var(--line);border-radius:4px;padding:.55rem .8rem;min-width:0;max-width:100%}
button,select,summary{cursor:pointer}
button:disabled{cursor:default;opacity:.48}
button:hover:enabled,select:hover{border-color:var(--red)}
:focus-visible{outline:2px solid var(--red);outline-offset:3px}
header,footer,.results,.pager,.actions,.heading,.stats,.quick{display:flex;align-items:center;gap:1rem;flex-wrap:wrap}
header,footer,.results,.heading,.pager{justify-content:space-between}
header,footer{padding:1.15rem 0;font-size:.9rem;letter-spacing:.04em}
header{border-bottom:1px solid var(--ink)}
header a:first-child,.red,.quick button:hover:enabled{color:var(--red)}
.heading{align-items:end;margin:3rem 0 1.3rem}
h1{font:700 clamp(2.6rem,6vw,4.8rem)/1.14 var(--serif);letter-spacing:.06em;margin:.5rem 0 0}
.eyebrow{font-size:.8rem;font-weight:600;color:var(--red);letter-spacing:.16em}
.stats{gap:0;font-size:.85rem;color:var(--muted)}
.stats div{padding:0 1.55rem;border-left:1px solid var(--line)}
.stats div:last-child{padding-right:0}
.stats b{display:block;font:normal clamp(1.6rem,3.6vw,2.35rem)/1.28 Georgia,serif;color:var(--red);font-variant-numeric:tabular-nums}
.scope{color:var(--muted);font-size:.93rem}
.scope p{margin:.45rem 0}
summary{width:fit-content;color:var(--red)}
details p{max-width:74ch}
#errors{margin:.5rem 0 0}
.search{display:grid;grid-template-columns:minmax(10rem,1.75fr) minmax(9rem,1.18fr) minmax(6rem,.62fr) auto;align-items:end;gap:.8rem;border-top:2px solid var(--red);margin-top:2rem;padding-top:1rem;scroll-margin-top:.7rem}
.search label{display:grid;gap:.35rem;min-width:0}
.search label span{font-size:.83rem;color:var(--muted)}
.search input,.search select,.search button{height:3rem;width:100%;font-size:1rem}
.search button{color:var(--red);background:transparent}
.quick{font-size:.9rem;gap:.25rem .95rem;color:var(--muted);margin:.65rem 0 1.5rem}
.quick button,.origin{padding:.22rem 0;border:0;border-radius:0;background:none;color:var(--red)}
.quick button:hover,.origin:hover{text-decoration:underline}
.results{border-bottom:1px solid var(--ink);padding:.6rem 0;font-size:.9rem;color:var(--muted);gap:.6rem}
#status{color:var(--ink);font-variant-numeric:tabular-nums}
#original{color:var(--red);overflow-wrap:anywhere}
ol{margin:0;padding:0;list-style:none}
li{display:grid;grid-template-columns:3.5rem minmax(0,1fr) 4.4rem;gap:1rem;align-items:baseline;padding:1rem 0;border-bottom:1px solid var(--line)}
.serial{font:normal .96rem Georgia,serif;color:var(--muted);font-variant-numeric:tabular-nums}
.record{font:600 1.17rem/1.65 var(--serif);overflow-wrap:anywhere}
.format{justify-self:end;color:var(--muted);font-size:.78rem;letter-spacing:.02em;overflow-wrap:anywhere}
.origins{display:flex;align-items:baseline;flex-wrap:wrap;gap:0 .8rem;font-size:.83rem;color:var(--muted);margin-top:.15rem}
.origin{text-align:left;overflow-wrap:anywhere}
mark{color:var(--red);background:transparent;border-bottom:1px solid currentColor}
.pager{padding:1.5rem 0 2.5rem;font-size:.92rem}
.pager button{background:transparent}
.actions{gap:.55rem}
.actions input{width:5.1rem;text-align:center;font-size:1rem}
#empty{padding:2rem 0;text-align:center;color:var(--muted)}
footer{border-top:1px solid var(--ink);color:var(--muted)}
[hidden]{display:none!important}
@media(max-width:730px){
  .heading{margin:1.8rem 0 1rem;gap:1.2rem;align-items:start;flex-direction:column}
  .stats{width:100%;justify-content:space-between}
  .stats div{padding:0 0 0 .75rem}
  .stats div:first-child{padding:0;border:none}
  .search{grid-template-columns:minmax(0,1fr) minmax(0,1fr);margin-top:1.3rem}
  .search label:first-child,.search label:nth-child(2){grid-column:1/-1}
  .quick{gap:.1rem .75rem;margin-bottom:.8rem}
  li{grid-template-columns:minmax(0,1fr) 3.1rem;gap:.4rem}
  .serial{display:none}
  .record{font-size:1.08rem}
  .format{font-size:.72rem}
  .pager{justify-content:center;gap:.7rem}
  .actions{order:3;justify-content:center;width:100%}
  header,footer{gap:.5rem;font-size:.85rem}
}
@media(prefers-color-scheme:dark){
  :root{--paper:#1e1f1c;--ink:#f2ede4;--muted:#bdb9ae;--red:#f09280;--line:#514f46;--focus:#272822}
}
@media print{.search,.quick,.pager,header,footer,summary,.serial{display:none}li{display:block;break-inside:avoid}.record::after{content:"  " attr(href);font:10pt/1.3 monospace}.stats{font-size:10pt}.format{display:none}body{background:white;color:black}}
</style>
</head>
<body>
<header><a href="../新马克思主义.html">← 返回《新马克思主义》</a><a href="../参考文献.html">参考文献 →</a></header>
<main>
<section class="heading" aria-labelledby="heading">
<div><div class="eyebrow">附录　/　马克思主义文库中文版</div><h1 id="heading">文库目录</h1></div>
<div class="stats"><div><b id="sources">—</b>来源目录</div><div><b id="entries">—</b>目录内链接</div><div><b id="unique">—</b>去重后链接</div></div>
</section>
<section class="scope">
<p>本页可离线检索题名和来源目录。链接数不代表作品数或已读篇数。点击题名将联网打开原站页面或文件。</p>
<details><summary>编目范围与局限</summary>
<p id="scope"></p>
<p>同一目录内的相同网址已在采集时合并。此处再按完整网址跨目录合并，保留不同目录中的题名。不同网址可能指向同一作品，单个页面也可能收录多篇文章。目录、正文、图片和下载文件均可能出现在结果中。</p>
<p>题名取自原页面的链接文字，可能为简称、旧译名或章节号。来源表示在哪个目录找到链接，不能据此判定作者。本页不检索正文，未逐一验证目标页面是否仍可打开。查阅本书具体使用的文献，请看<a class="red" href="../参考文献.html">参考文献</a>。</p>
<div id="errors"></div></details>
</section>
<noscript>本地索引需要启用 JavaScript。你也可以直接打开<a href="https://www.marxists.org/chinese/index.html">文库首页</a>。</noscript>
<div id="search" class="search" role="search" aria-label="检索目录">
<label><span>关键词</span><input id="query" type="search" placeholder="搜题名或来源，空格分隔多个词" autocomplete="off"></label>
<label><span>来源目录</span><select id="source"><option value="">全部来源</option></select></label>
<label><span>链接类型</span><select id="format"><option value="">全部类型</option><option value="网页">网页</option><option value="PDF">PDF</option><option value="其他">其他文件</option></select></label>
<button type="button" id="reset">重置</button>
</div>
<div class="quick">试着查找<button>工作日</button><button>工资</button><button>机器</button><button>妇女</button><button>调查</button></div>
<section id="results" aria-label="检索结果">
<div class="results"><span id="status" role="status"></span><a id="original" href="https://www.marxists.org/chinese/index.html" target="_blank" rel="noopener noreferrer">文库首页 ↗</a></div>
<ol id="list"></ol>
<div id="empty" hidden>没有匹配的链接。试试更短的词、旧译名，或重置来源和类型。</div>
<nav class="pager" aria-label="结果页" id="pager">
<button id="prev">← 上一页</button>
<form class="actions" id="goto"><label for="page">第</label><input id="page" required type="number" min="1" value="1" inputmode="numeric" aria-label="页码"><span id="count"></span><button>跳转</button></form>
<button id="next">下一页 →</button>
</nav>
</section>
</main>
<footer><a href="#heading">回到页首 ↑</a><a href="../新马克思主义.html">返回正文</a><a href="../参考文献.html">参考文献</a></footer>
<script type="application/json" id="data">__DATA__</script>
<script>
'use strict';
const $ = id => document.getElementById(id);
const {sources, rows, errors, skipped} = JSON.parse($('data').textContent);
const fmt = number => number.toLocaleString('zh-CN');
const refUrl = $('original').href;
function el(type, cls, label) {
  const n = document.createElement(type);
  if (cls) n.className = cls;
  if (label != null) n.textContent = label;
  return n;
}
function external(url, label, cls) {
  const a = el('a', cls, label);
  a.href = url;
  a.target = '_blank';
  a.rel = 'noopener noreferrer';
  return a;
}
const groups = [el('optgroup'), el('optgroup')];
groups[0].label = '首页入口';
groups[1].label = '卷册及下级目录';
let first = 0, totals = 0;
sources.forEach(([name, url, level, count], i) => {
  if (!level) first++;
  totals += count;
  const option = new Option(name + '（' + fmt(count) + '）', String(i));
  option.title = url;
  groups[level ? 1 : 0].append(option);
});
groups.filter(group => group.children.length).forEach(group => $('source').append(group));
$('sources').textContent = fmt(sources.length);
$('entries').textContent = fmt(totals);
$('unique').textContent = fmt(rows.length);
$('scope').textContent = '本次整理了文库中文首页所列的 ' + fmt(first) + ' 个入口目录，以及 ' + fmt(sources.length-first) + ' 个卷册或下级目录。范围以本地索引为准，未穷尽全站各层级。' +
  (skipped ? '另有 ' + fmt(skipped) + ' 个站外或格式异常的链接未收录。' : '');
if (errors.length) {
  $('errors').append(el('p', '', '另有 ' + fmt(errors.length) + ' 个目录未能收录。'));
  errors.forEach(([name,url]) => $('errors').append(url ? external(url, name + ' ↗', 'red') : el('span','',name), document.createTextNode('　')));
}
const normal = s => s.normalize('NFKC').toLowerCase();
const aliases = sources.map(s => normal(s[0]));
const records = rows.map(([url, names]) => {
  const ext = url.split(/[?#]/)[0].split('.').pop().toUpperCase();
  const type = ['HTM','HTML','SHTML'].includes(ext) || url.endsWith('/') ? '网页' : ext === 'PDF' ? 'PDF' : '其他';
  const display = type === '其他' && /^[A-Z0-9]{1,6}$/.test(ext) ? ext : type;
  const labels = names.map(([id, label]) => ({id, label, search:normal(label)+' '+aliases[id]}));
  return {url,type,display,labels};
});
const size = 30;
let matches = [], current = 1, terms = [];
function render() {
  const start = (current-1)*size, total=matches.length, pages=Math.ceil(total/size);
  const result = document.createDocumentFragment();
  matches.slice(start,start+size).forEach(([record, label], index) => {
    const row = el('li');
    const title = external(record.url, '', 'record');
    const term = terms.find(t => label.toLowerCase().includes(t));
    if (term && label.length===label.toLowerCase().length) {
      const at = label.toLowerCase().indexOf(term);
      title.append(label.slice(0,at), el('mark','',label.slice(at,at+term.length)), label.slice(at+term.length));
    } else title.textContent=label;
    const origins = el('div','origins');
    origins.append(el('span','','来源'));
    record.labels.forEach(({id,label:alias}) => {
      const pick = el('button','origin',sources[id][0]);
      pick.type='button';
      pick.title = '筛选此目录 · ' + alias;
      pick.onclick = () => {
        $('source').value = String(id);
        if (!terms.every(t => (normal(alias)+' '+aliases[id]).includes(t))) $('query').value='';
        filter(); $('search').scrollIntoView();
      };
      origins.append(pick);
    });
    const text = el('div');
    text.append(title, origins);
    row.append(el('span','serial',String(start+index+1).padStart(3,'0')), text, el('span','format',record.display+' ↗'));
    result.append(row);
  });
  $('list').replaceChildren(result);
  $('list').start = start+1;
  $('status').textContent = '共 ' + fmt(total) + ' 个链接' + (total ? '　显示 ' + fmt(start+1) + '–' + fmt(Math.min(total,start+size)) : '');
  $('empty').hidden = total>0;
  $('pager').hidden = pages<=1;
  $('page').value = current;
  $('page').max = pages || 1;
  $('count').textContent = '页 / 共 ' + fmt(pages) + ' 页';
  $('prev').disabled = current<=1;
  $('next').disabled = current>=pages;
}
function filter() {
  const id = $('source').value==='' ? -1 : Number($('source').value);
  const type = $('format').value;
  terms = normal($('query').value).trim().split(/\s+/).filter(Boolean);
  matches = [];
  for (const r of records) {
    if (type && r.type!==type) continue;
    const hit = r.labels.find(a => (id<0 || a.id===id) && terms.every(t => a.search.includes(t)));
    if (hit) matches.push([r,hit.label]);
  }
  $('original').href = id<0 ? refUrl : sources[id][1];
  $('original').textContent = id<0 ? '文库首页 ↗' : '打开原目录 ↗';
  current=1;
  render();
}
function jump(n) {
  if (!Number.isInteger(n) || n<1 || n>Math.ceil(matches.length/size)) return;
  current=n; render(); $('search').scrollIntoView();
}
$('prev').onclick = () => jump(current-1);
$('next').onclick = () => jump(current+1);
$('goto').onsubmit = e => {e.preventDefault(); jump(Number($('page').value));};
$('query').oninput = e => {if (!e.isComposing) filter();};
$('query').oncompositionend = filter;
$('source').onchange = $('format').onchange = filter;
$('reset').onclick = () => {
  $('query').value = $('source').value = $('format').value = '';
  filter(); $('query').focus();
};
document.querySelectorAll('.quick button').forEach(button => {
  button.onclick = () => { $('query').value=button.textContent; filter(); };
});
$('query').value = (new URLSearchParams(location.search).get('q') || '').slice(0,100);
filter();
</script>
</body>
</html>
"""


def build():
    raw = json.loads((BASE / "文库索引.json").read_text(encoding="utf-8-sig"))
    index = build_index(raw)
    data = json.dumps(index, ensure_ascii=False, separators=(",", ":"))
    # 嵌入非执行脚本，避免题名或网址中的字符提前闭合脚本标签。
    data = data.replace("&", r"\u0026").replace("<", r"\u003c").replace(">", r"\u003e")
    (BASE / "文库目录.html").write_text(PAGE.replace("__DATA__", data), encoding="utf-8")
    print(f"sources={len(index['sources'])}, unique={len(index['rows'])}, "
          f"errors={len(index['errors'])}, skipped={index['skipped']}")


if __name__ == "__main__":
    build()

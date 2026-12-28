"""提取中文文库目录链接，不保存文献正文。只访问分区目录与三套全集、文集的卷目录。"""
from html.parser import HTMLParser
import json, time, re, urllib.request
from urllib.parse import urljoin, urlsplit, urldefrag, quote
from pathlib import Path
base='https://www.marxists.org/chinese/'
dest=Path(__file__).resolve().parents[1]/'文献研读记录'/'文库索引.json'
conn=None
last=0

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.href=None
        self.a=[]
        self.active=True
    def handle_starttag(self,t,attrs):
        if t=='a':
            self.finish()
            self.href=dict(attrs).get('href')
            self.words=[]
        if t in ('style','script'): self.active=False
    def handle_endtag(self,t):
        if t=='a': self.finish()
        if t in ('style','script'):self.active=True
    def handle_data(self,s):
        if self.active and self.href: self.words.append(s)
    def finish(self):
        if self.href:
            title=re.sub(r'\s+',' ',''.join(self.words)).strip()
            href=self.href.strip().replace('\\','/')
            if title and href and not href.startswith('#'):self.a.append((title,href))
            self.href=None

def fetch(url):
    global conn,last
    assert url.startswith(base) and '/update/' not in url
    for attempt in range(2):
        time.sleep(max(0,1.12-(time.monotonic()-last)))
        last=time.monotonic()
        try:
            req=urllib.request.Request('https://www.marxists.org'+quote(urlsplit(url).path,safe='/%-_.:~'),headers={"User-Agent":"LibraryCatalog/1.0 (personal research, index pages only)"})
            with urllib.request.urlopen(req,timeout=15) as r:
                b=r.read()
            break
        except Exception as e:
            if getattr(e,'code',0) in [429,403]:raise SystemExit(e.code)
            if attempt:raise
    try:s=b.decode("utf-8-sig")
    except UnicodeDecodeError:s=b.decode("gb18030",errors="replace")
    p=Links()
    p.feed(s)
    p.finish()
    out={}
    for k,v in p.a:
        u=urldefrag(urljoin(url,v))[0].replace("http://www.marxists.org/","https://www.marxists.org/")
        if u.startswith(base) and u!=url and not any(x in u for x in ('/update/','/search/')) and u not in (base,base+'index.html',base+'index.htm'):
            if u not in out or len(k)>len(out[u]): out[u]=k[:240]
    return out

if __name__=='__main__':
    cache=json.loads(dest.read_text('utf-8')) if dest.exists() else {}
    root=fetch(base+'index.html')
    queue={u:t for u,t in root.items() if u.endswith('/index.htm') or '/reference-books/' in u or '/dictionary-of-marxism/' in u}
    print(len(queue),list(queue.items())[:8],flush=True)
    for part in (0,1):
        extra={}
        for ix,(u,t) in enumerate(queue.items()):
            if u not in cache or 'error' in cache[u]:
                try:
                    items=fetch(u)
                    cache[u]=dict(title=t,level=part,links=items)
                except Exception as e:
                    cache[u]=dict(title=t,level=part,links={},error=str(e))
                if ix%8==0 or 'error' in cache[u]:
                    print(ix,t,len(cache[u]['links']),cache[u].get('error',''),flush=True)
                    dest.write_text(json.dumps(cache,ensure_ascii=False,indent=1),'utf-8')
            if not part and re.search('/(marx-engels2?|lenin-cworks)/index.htm$',u):
                for v,n in cache[u]['links'].items():
                    if v.startswith(u.rsplit('/',1)[0]+'/') and v.lower().endswith(('.htm','.html')) and ('卷' in n or '册' in n or '/index.' in v):
                        extra[v]=t+' · '+n
        dest.write_text(json.dumps(cache,ensure_ascii=False,indent=1),'utf-8')
        queue=extra
        print(len(cache),len(extra),sum(len(x['links']) for x in cache.values()),flush=True)

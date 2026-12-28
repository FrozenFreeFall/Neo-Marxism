"""在项目任意位置运行本文件，利用书稿和本地资料重新排版。无需联网或安装依赖。"""
from pathlib import Path
import base64, re, json, html
from zipfile import ZipFile,ZIP_DEFLATED
from collections import defaultdict
from urllib.parse import quote
src=Path(__file__).resolve().parent
root=src.parent
esc=html.escape
def read(f):return f.read_text(encoding='utf-8')
def data(name):return json.loads(read(root/(name+'.json')))
manuscripts=['第一篇','第二篇','第三篇','第四篇','第五篇']
records=['经典原著','历史与论争','阶级与分配','工资与积累']
research=['历史与政策','统计资料','青年与居住','劳动实践','工时制度','生产与市场','报酬与用工规则','报酬与用工案例','婚育统计','婚育案例与制度','家庭与青年选择','青年处境']
sources=[x for folder,files in [('文献研读记录',records),('研究资料',research)] for f in files for x in data(folder+'/'+f)]
refs={x['id']:x for x in sources}
assert len(refs)==len(sources)
index=data('文献研读记录/文库索引')
unique=len({u for x in index.values() for u in x['links']})
used=defaultdict(list)
names={'M':'经典原著','H':'历史与论争','K':'阶级与分配','T':'工资与积累','P':'中国历史与政策','D':'统计与社会调查','L':'劳动法规与案例','S':'生产与市场','R':'报酬与用工规则','E':'报酬与用工案例','B':'婚育统计','F':'婚育案例与制度','N':'家庭与青年选择','Y':'青年处境'}
assert {key[0] for key in refs}==set(names)
def inline(t):
    def cite(m):
        k=m[1]; r=refs[k]
        if ix not in used[k]:used[k].append(ix)
        return f'<sup><a class="cite" href="#{k}" title="{esc(r["title"])}" aria-label="注释 {k}，{esc(r["title"])}">{k}</a></sup>'
    return re.sub(r'\[([A-Z]\d\d)\]',cite,re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',esc(t)))
def image(title,alt):
    b=base64.b64encode((root/'插画'/(title+'.png')).read_bytes()).decode()
    return f'<img width="1942" height="809" src="data:image/png;base64,{b}" alt="{alt}"'+(' loading="lazy"' if title!='早班' else '')+'>'
def fig(title,body,cap):
    return '<figure><h4>'+title+'</h4>'+body+'<figcaption>'+inline(cap)+'</figcaption></figure>'
def bars(labels,vs,vs_text=None):
    return '<div class="bars">'+''.join(f'<div><span>{l}</span><i><b style="width:{v/max(vs)*100:.3f}%"></b></i><strong>{vs_text[i] if vs_text else format(v,",")}</strong></div>' for i,(l,v) in enumerate(zip(labels,vs)))+'</div>'
def grid(head,rows):
    return '<table><thead><tr>'+''.join('<th>'+c+'</th>' for c in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(('<th scope="row">'+c+'</th>') if i==0 else ('<td>'+c+'</td>') for i,c in enumerate(r.split('|')))+'</tr>' for r in rows)+'</tbody></table>'
def fields(nv):
    return '<div class="fields">'+''.join(f'<label>{s}<input type="number" id="{k}" min="0" max="10000000" step="any" value="{v}" inputmode="decimal"></label>' for k,s,v in nv)+'</div>'
def graphic(which):
    if which=='shares':
        return fig('图 11　工资增加，工资所占份额下降', '''<div class="allocation"><div><b>第一期</b><span>新增价值 100 万元</span></div>
        <div class="stack" style="width:71.42857%"><b style="width:60%">60 万</b><span>40 万</span></div>
        <div><b>第二期</b><span>新增价值 140 万元</span></div>
        <div class="stack"><b style="width:50%">70 万</b><span>70 万</span></div>
        <div class="legend"><span>工资总额</span><span>剩余价值</span></div></div>
        <p>工资总额增加 10 万元，工资份额从 60% 降到 50%。</p>''','两期简化模型。设劳动力按价值支付，新增价值只分为工资和剩余价值。两条色带长度按金额同比例绘制，剩余价值与企业净利润含义不同。[K03][T01]')
    if which=='effective':
        def period(k,label,value,hours):
            return '<fieldset><legend>'+label+'</legend>'+fields([(k+'Pay','实际到账（元）',value),(k+'Hours','投入时间（小时）',hours),(k+'Cost','另付工作成本（元）',0)])+'</fieldset>'
        return fig('图 12　月收入涨了，每小时能留下多少','<form id="compare" autocomplete="off"><div class="periods">'+period('prev','上月',6000,160)+period('next','本月',6600,200)+'''</div>
        <div class="bars" id="compareBars"><div><span>上月</span><i><b style="width:100%"></b></i><strong id="prevRate">37.50 元</strong></div><div><span>本月</span><i><b style="width:88%"></b></i><strong id="nextRate">33.00 元</strong></div></div>
        <p id="change" aria-live="polite">每小时少 4.50 元，下降 12%。</p><button type="reset">恢复小梁的例子</button></form>''','可改数字。每小时所得按实际到账减去另外自付且未报销的工作成本，再除以不重复的投入小时。时间口径前后须相同。这里只比较个人收支，不能据此计算法定工资、欠薪或剩余价值率。')
    if which=='mechanisms':
        topics=['包薪与延时','一岗顶两岗','计件与定额','奖金与审批','末位排名','损耗与罚款','拖薪与提现','派单与冲奖','外包与多头用工','试用与招转培','社保换补贴','竞业限制']
        return '<nav id="methods" aria-label="十二种手段速查"><h4>按遇到的问题查阅</h4>'+''.join(f'<a href="#method{n}"><b>{n:02}</b>{t}</a>' for n,t in enumerate(topics,1))+'</nav>'
    if which=='marriages':
        return fig('图 13　全国结婚登记总数 · 万对',bars([str(y) for y in range(2020,2026)],[814.33,764.30,683.50,768.21,610.56,676.51],['814.33','764.30','683.50','768.21','610.56','676.51']),'全国登记总数，含初婚和再婚。按《中国统计年鉴 2026》表 22-24 的全年口径。[B01]')
    if which=='births':
        return fig('图 14　出生人数和粗出生率分别怎样变',grid('年份|出生人口（万人）|粗出生率',['2020|1202|8.52‰','2021|1062|7.52‰','2022|956|6.77‰','2023|902|6.39‰','2024|954|6.77‰','2025|792|5.63‰']),'按自然年。出生人数按统计局公布的当年数及同比增减数整理，2020 年以 1062 加 140 得到 1202 万人，未混用七普初步汇总的 1200 万人。粗出生率取自同版统计年鉴。[B02][B04][B05][B06][B07]')
    if which=='fertility':
        vs=[1.236,1.117,1.034,.999,1.013]
        return fig('图 15　中国总和生育率 · 每名妇女的生育子女数',bars(list(map(str,range(2020,2025))),vs,[f'{v:.3f}' for v in vs])+'<p>国家统计局七普公布的 2020 年数值为 1.3。上图使用另一套独立序列。</p>','图中五年均来自世界银行世界发展指标，本次读取时 2025 年为空，未作补值。机构的估计方法和数据修订可能不同，不将两个来源拼成一条趋势。[B03][B08]')
    if which=='youth':
        return fig('图 16　同一句“躺平”，可能需要不同的支持',grid('看到的现象|还需了解|可以先试什么',['不再争排名|额外努力能否带来回报|核对评价规则，保留可带走的作品','暂时不求职|在恢复精力，还是被照护任务困住|协商休息期限或照护替班','长期备考|是否有进展、负担由谁承担|定复查日期，并试投一种可接受的岗位','有零工没稳定工作|缺岗位、技能还是稳定排班|对照工时和收入记录，寻找具体缺口']),'这是帮助谈话的示例，几种状态可以重叠。不能凭一个标签判断个人意愿、统计身份或身心状况。')
    if which=='sewing':
        return '<figure class="photo">'+image('对花','车间里，一位女工把两片印花布的纹样对齐，向同事示范工序。')+'<figcaption>《对花》　情境插画。计件单上同样写着“一件”，工序可以大不相同。</figcaption></figure>'
    if which=='family':
        return '<figure class="photo">'+image('晚饭后','厨房有人在洗碗，餐桌旁的老人陪孩子看书，一位穿工装的女子刚进家门。')+'<figcaption>《晚饭后》　情境插画。洗碗、陪读、记住第二天要带的东西，都是家庭生活需要的劳动。</figcaption></figure>'
    if which=='piece':
        return fig('图 01　单价上升，每小时收入却下降',grid('项目|三月 · 甲款|四月 · 乙款',['单价|2 元|2.70 元','合格件数|3000 件|2000 件','平均每件|4 分钟|6 分钟','计件收入|6000 元|5400 元'])+bars(['甲款','乙款'],[30,27],['30 元 / 时','27 元 / 时']),'假设案例。每月都工作 200 小时，单价提高 35%，每小时计件收入下降 10%。')
    if which=='surplus':
        return fig('图 02　把八小时分成两个部分','''<form id="model"><div class="split"><span id="need" style="width:62.5%"></span></div><div class="legend"><span>必要劳动 <b id="nh">5</b> 小时</span><span>剩余劳动 <b id="sh">3</b> 小时</span></div>
        <label>劳动力日价值　<output id="price">250</output> 元<input type="range" id="wage" min="100" max="350" step="10" value="250"></label><p aria-live="polite" id="rate">剩余价值 150 元，剩余价值率 60%。</p></form>''','理论示意。拖动滑块，观察日新价值固定为 400 元时的变化。色条表示分析上的比例。')
    if which=='income':
        return fig('图 03　2025 年全国居民五等份收入组',bars(['低收入组','中间偏下','中间组','中间偏上','高收入组'],[10150,22702,35536,55586,103778]),'单位为元 / 人 · 年。调查户按人均可支配收入排序后等分，图中为各组人均值，不能当成分组门槛。国家统计局。[D02]')
    if which=='housing':
        return fig('图 04　一名上海快递员的搬家经历',grid('采访项目|原先在闵行合租|搬进静安四人间',['本人月租|1600 元|800 元','路程自述|上班两段地铁约 80 分钟，另须骑车|站点回住处骑车约 3 分钟','午休去处|难找合适地点|可以回住处休息']),'同一位受访者的自述。两次叙述的路程方向和交通方式有差异。2024 年 7 月《解放日报》。[D15]')
    if which=='jobs':
        return fig('图 05　2026 年 11 月分年龄组城镇调查失业率',bars(['16 至 24 岁','25 至 29 岁','30 至 59 岁'],[16.7,7.4,3.9],['16.7%','7.4%','3.9%']),'三组均不含在校学生。分母是本组劳动力人数。新华财经转引国家统计局数据。[D13][D05]')
    if which=='hours':
        return fig('图 06　标准工时下的三种加班报酬',bars(['工作日延时','休息日¹','法定休假日'],[150,200,300],['≥ 150%','≥ 200%','≥ 300%']),'¹ 休息日安排工作且不能安排补休的情形。按相应工资标准计付，具体基数须核实。特殊工时另查适用规则。《劳动法》第四十四条。[L15]')
    if which=='riders':
        return fig('图 07　两名骑手与用工方的实际关系',grid('观察点|圣某欢 · 专送|徐某 · 众包',['时间安排|站点排班和考勤|本人决定何时上线','订单选择|不能自行拒单，特殊情况申请调配|自主抢单，无最低接单量要求','管理方式|承包公司控制考勤、薪资等|平台有服务及结算规则','个案结果|法院确认与承包公司的劳动关系|仲裁未支持确认劳动关系的请求']),'两个典型案例的事实对读。不同的案件仍要查自己的实际管理情况。[L03][L04]')
    if which=='care':
        return fig('图 08　一天里的无酬劳动',bars(['男性参与者','女性参与者'],[112,209],['1 时 52 分','3 时 29 分'])+grid('调查项目|男性|女性',['参与率|67.5%|83.9%']),'按一周七天计算的参与者日均时长。参与率另以各自群体为分母。国家统计局第三次全国时间利用调查，2024 年。[D04][D09]')
    if which=='budget':
        return fig('图 09　收入波动时还剩多少','<form id="cash">'+fields([('pay','到手收入（元）',6000),('needs','必要支出（元）',4200),('debt','固定还款（元）',1200),('loss','收入减少（元）',1000)])+'<p class="result" id="balance" aria-live="polite">平常结余 600 元，收入减少后缺口 400 元。</p><button type="reset">恢复书中示例</button></form>','数字可改，只在当前页计算。收支分类应避免重复，例如已列入还款的房贷不再计入必要支出。')
    if which=='deadline':
        return fig('图 10　分开检查三种期限',grid('先分清请求或文书|从什么时间开始核对',['一般劳动争议|知道或应当知道权利被侵害之日，一般为一年','存续期拖欠劳动报酬|存续期间有特别规定，终止后自终止之日起一年内提出','劳动者不服仲裁裁决|自收到裁决书之日起十五日内依法起诉']),'每行各有起点，不能接力相加。中止、中断和其他特别程序应单独核实。《劳动争议调解仲裁法》第二十七、四十八、五十条。[L06]')
    if which=='worksheet':
        titles=['眼下最想弄清的一件事','我已核对的事实和来源','另一种可能的解释','下一步、投入上限与停止条件','复查日期和实际结果']
        return '<figure><h4>我的实践记录</h4><form id="sheet">'+''.join(f'<label>{s}<textarea rows="2" autocomplete="off"></textarea></label>' for s in titles)+'<button type="button" id="save">下载我的记录</button></form><figcaption>只在当前页填写，离开前可下载为文本。请勿填写身份证号、账户等敏感信息。</figcaption></figure>'
    raise ValueError(which)
chapters=[]
parts=['认识社会的方法','生产、收入与居住','工作与生活的选择','劳动权益和社会变革','当代中国的五个现实问题']
sections=[(num,raw) for num,m in enumerate(manuscripts) for raw in re.split(r'(?m)^# ',read(src/f'{m}.md'))[1:]]
sections.sort(key=lambda s:s[1].startswith('附录｜'))
appendix=len(sections)-1
assert sections[-1][1].startswith('附录｜')
for ix,(num,raw) in enumerate(sections):
        lines=raw.strip().splitlines()
        lab,title=lines[0].split('｜',1)
        method=0
        blocks=[]
        for s in lines[1:]:
            if not s:continue
            if s.startswith('@'): blocks.append(graphic(s[1:]))
            elif s.startswith('> '):blocks.append('<p class="lead">'+inline(s[2:])+'</p>')
            elif s.startswith('## '):
                attr=''
                if ix==20 and re.match(r'^## [一二三四五六七八九十]+　',s):
                    method+=1
                    attr=f' id="method{method}"'
                blocks.append('<h3'+attr+'>'+inline(s[3:])+'</h3>')
            elif s.startswith('! '):
                a,b=s[2:].split('｜')
                blocks.append(f'<aside><h4>{a}</h4><p>{inline(b)}</p></aside>')
            else:blocks.append('<p>'+inline(s)+'</p>')
        if ix==20:assert method==12
        pt=parts[num] if 1<=ix<appendix else '卷首' if ix==0 else '实践手册'
        chapters.append((num,lab,title,'<section class="chapter" id="c'+str(ix)+'"><div class="kicker">'+pt+'　/　'+lab+'</div><h2>'+title+'</h2>'+''.join(blocks)+'</section>'))
assert len(chapters)==25
assert set(refs)==set(used),set(refs)-set(used)
chars=sum(len(re.findall(r'[\u4e00-\u9fff]',read(src/f'{m}.md'))) for m in manuscripts)
print('正文汉字',chars,'章节含序附录',len(chapters),'资料',len(refs),'网址',unique)
def navlink(target,badge,title):
    return f'<a class="entry" href="#{target}"><b>{badge}</b><span>{title}</span></a>'
def ref_item(k,external):
    v=refs[k]; prefix='新马克思主义.html' if external else ''
    backlink='　'.join(f'<a href="{prefix}#c{n}">{chapters[n][1]}</a>' for n in used[k])
    meta=(v['depth']+' · '+v['section']) if 'section' in v else v['date']
    return f'''<article id="{k}"><div class="kicker">{k}　/　{esc(v['author'])}</div><h3>{esc(v['title'])}</h3><div class="meta">{esc(meta)}</div><p>{esc(v.get("note",v.get("facts")))}</p><p class="limit">{esc(v['limit'])}</p><div class="links"><a target="_blank" rel="noopener noreferrer" href="{esc(v["url"])}">查看原文 ↗</a><span>{backlink}</span></div></article>'''
def biblio(external):
    return f'''<section class="refs" id="sources"><div class="kicker">书末资料　/　2026 年 12 月增订版</div><h2>参考文献与研读记录</h2><p>正文使用 {len(refs)} 条资料记录，其中中文马克思主义文库原文及编选材料 {len([k for k in refs if k[0] in 'MHKT'])} 条。同一作品不同章分别编号。条目列出核对位置、内容提要和使用限制。文中理论延伸、模拟算例和提案由本书负责。</p>
    <p>从<a href="https://www.marxists.org/chinese/index.html" target="_blank" rel="noopener">中文马克思主义文库首页</a>出发，整理了 {sum(a['level']==0 for a in index.values())} 个分区等入口及 {sum(a['level']==1 for a in index.values())} 个卷目页。目录内网址去重得到 {unique:,} 条，含导航、重复作品的不同版本等。未遍历每一级子目录，未通读全部正文，亦未逐个验证目标页。选读范围以本页记录为准。统计、法律、案例和政策按各条日期理解，原站可能修订。</p>
    <div class="jump"><a href="文献研读记录/文库目录.html">查阅离线书目 ↗</a>{''.join(f'<a href="#group{k}">{s}</a>' for k,s in names.items())}</div>
    {''.join(f'<h2 class="group" id="group{k}">{s}</h2>'+''.join(ref_item(c,external) for c in refs if c.startswith(k)) for k,s in names.items())}</section>'''
keywords=['调查 实践','矛盾 辩证法','阶级 所有制','经济政策 合作社','工资 剩余价值','信用 资本','分配 平等','住宅 农业','青年 失业','工作日 工人状况','劳动 管理','家庭 妇女','消费 异化','机器 技术','劳动 工资','工会 管理','改良 革命','自然 工业','阶级 工人','工资 劳动','婚姻 家庭','人口 妇女','青年 失业']
def topics(i):
    if not 1<=i<appendix:return ''
    terms=keywords[i-1].split()
    links=[]
    for term in terms:
        hits={url for entry in index.values() for url,name in entry['links'].items() if term in name+' '+entry['title']}
        assert hits,term
        links.append(f'<a href="文献研读记录/文库目录.html?q={quote(term)}" target="_blank" rel="noopener">{term}（{len(hits)}）↗</a>')
    further={3:(19,'一张外卖券里的利益冲突'),5:(20,'识别十二种剥削和转嫁风险的手段'),8:(21,'首付、彩礼与结婚选择'),9:(23,'考公、年龄门槛和求职空档'),10:(20,'复算每小时实际所得'),11:(19,'促销成本由谁负担'),12:(22,'生育率和家庭照护'),13:(23,'年轻人说的躺平是什么意思')}
    more=''
    if i in further:
        target,label=further[i]
        more=f'<a href="#c{target}" class="continue">延伸阅读　{label} →</a>'
    return more+'<div class="topics"><span>查文库目录 · 相关链接数</span>'+''.join(links)+'</div>' 
for external in [False,True]:
    style=read(src/'阅读.css')
    script=read(src/'阅读.js')
    title='新马克思主义'
    logo='<svg viewBox="0 0 32 32" width="29" height="29" aria-hidden="true"><path fill="currentColor" d="M1 5q9 0 14 4v19Q8 24 1 24zm30 0q-9 0-14 4v19q7-4 14-4z"/><path fill="none" stroke="var(--paper)" stroke-width="1.5" d="M4 11l8 2.2m-8 3 8 2.2m8-5.2 8-2.2m-8 7.4 8-2.2"/></svg>'
    toc=''
    if external:
        title='参考文献 · 新马克思主义'
        body=biblio(True)
        toc=navlink('sources','目','研读范围与使用方法')+'<h4>分类索引</h4>'+''.join(navlink("group"+k,k,s) for k,s in names.items())+'<h4>资料条目</h4>'+''.join(navlink(k,k,r["title"]) for k,r in refs.items())
    else:
        toc=navlink("cover","卷","封面")
        for i,(n,lab,t,_) in enumerate(chapters):
            if i in (1,5,9,15,19):toc+=f'<h4>第{"一二三四五"[n]}篇　{parts[n]}</h4>'
            if i==appendix:toc+='<h4>附录与资料</h4>'
            toc+=navlink(f'c{i}',f'{i:02}' if 0<i<appendix else '序' if not i else '附',t)
        toc+=navlink('sources','注','参考文献与研读记录')
        contents='<section class="printtoc"><h2>目录</h2>'+toc.replace('class="entry"', 'class="printitem"')+'</section>'
        body=f'''<section id="cover"><div class="folio"><span>社会科学　／　当代中国</span><span>二〇二六年十二月增订</span></div><h1>新马克思主义</h1><div class="subtitle">当代中国青年与劳动者的思想解放与实践指南</div>
        {image('早班','套色版画《早班》。年轻通勤者、产业工人和骑手经过城市路口，背后是高架列车与清晨的楼群。')}
        <div class="coverfoot"><span>五篇 · 二十三章</span><a href="#c19">直达第五篇</a><a href="#c0">开始阅读 ↓</a></div></section>'''+contents+''.join(z[3].replace('</section>',topics(i)+'</section>') for i,z in enumerate(chapters))+biblio(False)
    home='新马克思主义.html' if external else '#cover'
    markup=f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light dark"><title>{title}</title><style>{style}</style></head><body>
    <a class="skip" href="#book">跳至正文</a>
    <header><button id="menu" aria-controls="rail" aria-label="展开或收起目录">☰　目录</button><a class="logo" href="{home}">{logo}<b>新马克思主义</b></a><div class="actions"><button id="smaller" aria-label="减小字号">A−</button><button id="larger" aria-label="增大字号">A＋</button><button id="dark" aria-label="切换夜间阅读">夜间</button><button id="print">打印</button></div><div id="bar"></div></header>
    <button id="scrim" aria-label="关闭目录"></button><nav id="rail" aria-label="全书目录"><div class="tools"><label><input type="search" id="search" placeholder="{'检索资料' if external else '搜索正文或章节'}" aria-label="输入关键词筛选目录"></label><span id="hits" role="status"></span></div><div id="entries">{toc}</div><div class="extras"><a href="{home if external else '参考文献.html'}">{'返回正文' if external else '参考文献'} ↗</a><a href="文献研读记录/文库目录.html">文库目录 ↗</a></div></nav>
    <main id="book">{body}<footer><a href="{home}">{'返回正文' if external else '回到封面'} ↑</a>　<a href="文献研读记录/文库目录.html">浏览文库目录</a></footer></main>
    <dialog aria-label="查阅注释"><form method="dialog"><button>关闭 ×</button></form><div id="note"></div></dialog><script>{script}</script></body></html>'''
    (root/('参考文献.html' if external else '新马克思主义.html')).write_text(markup,encoding='utf-8')

files=['新马克思主义.html','参考文献.html','文献研读记录/文库目录.html']
archive=root/'新马克思主义·图文版.zip'
with ZipFile(archive,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
    for f in files:z.write(root/f,f)
with ZipFile(archive) as z:
    assert z.testzip() is None
    assert all(z.read(f)==(root/f).read_bytes() for f in files)

"""Fixed offline report renderer. It formats analysis; it never scores material."""
import argparse, html, json, math, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
META=json.loads((ROOT/'assets/types.json').read_text(encoding='utf8'))
NAMES=[m['name_zh'] for m in META.values()]
AXES=['taskmasters','box_tickers','duct_tapers','flunkies','goons']
SOURCE='五类概念受 David Graeber《Bullshit Jobs: A Theory》（2018）启发；通俗标签、扫描评论与金句为 SkillNode 原创表达，非作者原话。BS 指数及五维为启发式工具设计，并非科学量表或个人绩效评价。独立产品，非作者官方工具。'
def esc(v): return html.escape(str(v),quote=True)
def num(v,maximum):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<=v<=maximum:raise ValueError('分值缺失或越界')
    return v

def validate(d,mode):
    if not isinstance(d,dict):raise ValueError('数据必须为对象')
    if mode=='share' and d.get('share_confirmed') is not True:raise ValueError('分享前须确认脱敏内容')
    for key in ['title','scope','band','summary','calculation','question','limitations','headline_quote','closing_commentary','missing_information']:
        if key in d and not isinstance(d[key],str):raise ValueError(key+' 必须为纯文本')
    for key in ['value','conditions','evidence','jargon_scoring_details']:
        if key in d and (not isinstance(d[key],list) or any(not isinstance(x,str) for x in d[key])):raise ValueError(key+' 必须为纯文本数组')
    for key,fields in [('decoding',['term','meaning','context']),('subtext_decoder',['expression','interpretation']),('findings',['type','evidence','interpretation'])]:
        if key not in d:continue
        if not isinstance(d[key],list):raise ValueError(key+' 必须为数组')
        for x in d[key]:
            if not isinstance(x,dict):raise ValueError(key+' 项目必须为对象')
            for f in fields:
                if f in x and not isinstance(x[f],str):raise ValueError(f+' 必须为纯文本')
            required=fields[:2] if key=='decoding' else fields
            if any(not x.get(f,'').strip() for f in required):raise ValueError(key+' 必须提供 '+','.join(required))
            if key=='decoding' and 'confirmed' in x and not isinstance(x['confirmed'],bool):raise ValueError('confirmed 必须为布尔值')
    if 'estimated' in d and not isinstance(d['estimated'],bool):raise ValueError('estimated 必须为布尔值')
    if 'score_breakdown' in d:
        b=d['score_breakdown']
        if not isinstance(b,dict) or any(not isinstance(b.get(k),str) or not b[k].strip() for k in ['penalty_summary','formula','jargon_summary']):raise ValueError('score_breakdown 需要三项非空纯文本摘要')
    if d.get('scan_status')=='insufficient':return
    if d.get('scan_status')!='complete':raise ValueError('必须明确扫描状态 complete 或 insufficient')
    for key in ['score','logic','jargon','penalty']:num(d.get(key),100)
    if not isinstance(d.get('types'),dict):raise ValueError('五维分数缺失')
    for name in NAMES:num(d['types'].get(name),10)
    for x in d.get('findings',[]):
        if x.get('type') not in META:raise ValueError('发现类型无效')
        if d['types'][META[x['type']]['name_zh']]<=0:raise ValueError('零分类型不能生成检出发现')

def icon(m):return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+m['icon_path']+'"/></svg>'
def paragraphs(rows):return ''.join('<p>'+esc(x)+'</p>' for x in rows)
def bulletlist(rows):return '<ul>'+''.join('<li>'+esc(x)+'</li>' for x in rows)+'</ul>'
def radar(d):
    def point(i,v):
        a=-math.pi/2+i*2*math.pi/5
        return f'{180+90*v/10*math.cos(a):.2f},{142+90*v/10*math.sin(a):.2f}'
    values=[d['types'][META[k]['name_zh']] for k in AXES]
    desc='五维雷达图：'+ '，'.join(META[k]['name_zh']+f'{v:g}/10' for k,v in zip(AXES,values))+'；固定刻度0至10'
    s='<svg class="radar" viewBox="0 0 360 290" role="img" aria-label="'+esc(desc)+'">'
    for v in [2,4,6,8,10]:s+='<polygon class="radar-grid" points="'+' '.join(point(i,v) for i in range(5))+'"/>'
    for i in range(5):s+='<path class="radar-grid" d="M180 142 L'+point(i,10).replace(',',' ')+'"/>'
    s+='<polygon class="radar-area" points="'+' '.join(point(i,v) for i,v in enumerate(values))+'"/>'
    for i,v in enumerate(values):
        x,y=point(i,v).split(',');s+=f'<circle class="radar-point" cx="{x}" cy="{y}" r="3"/>'
    for k,v,(x,y) in zip(AXES,values,[(180,20),(319,105),(257,250),(103,250),(41,105)]):
        s+=f'<text x="{x}" y="{y}" text-anchor="middle">'+META[k]['display_label']+f'<tspan x="{x}" dy="17">{v:g}/10</tspan></text>'
    return s+'</svg>'
def typeblock(d):
    rows=[]
    for k,m in META.items():
        v=d['types'][m['name_zh']]
        rows.append('<div class="component" data-type="'+k+'">'+icon(m)+'<div><h3>'+m['display_label']+'</h3><div class="original">'+m['name_zh']+' · '+m['name_en']+'</div><p>'+m['description']+'</p><div class="track"><div class="fill" style="width:'+f'{v*10:g}'+'%"></div></div></div><strong>'+f'{v:g}'+'<small>/10</small></strong></div>')
    return '<section class="components"><div class="scan-overview"><h2>BS 成分扫描</h2><p class="muted">你的工作中有哪些 BS 成分？</p>'+radar(d)+'</div>'+''.join(rows)+'<p class="limit">0 分表示本次材料未检出对应特征，不代表整个岗位不存在。分值仅反映当前输入中的特征强度。</p></section>'
def details(d):
    metrics='<div class="metrics">'+''.join(f'<div class="metric {key}"><div class="metric-line"><span>{name}</span><b>{prefix}{d[key]:g}</b></div>'+('' if key=='penalty' else f'<div class="track"><div class="fill" style="width:{d[key]:g}%"></div></div>')+'</div>' for name,key,prefix in [('语义荒谬度（60%）','logic',''),('空话浓度（40%）','jargon',''),('行为惩罚','penalty','+')])+'</div>'
    notes=list(d.get('jargon_scoring_details',[]))
    notes += [x['term']+'：'+x['context'] for x in d.get('decoding',[]) if x.get('context')]
    notes += [x['term']+'：'+x['meaning'] for x in d.get('decoding',[]) if x.get('confirmed') is False]
    original='<p class="original-calculation">'+esc(d.get('calculation','计算明细未提供，请补齐。'))+'</p>'+paragraphs(list(dict.fromkeys(notes)))
    compact=d.get('score_breakdown')
    if compact:
        body='<p>'+esc(compact['penalty_summary'])+'</p><p class="formula">'+esc(compact['formula'])+'</p><div class="tech"><p>'+esc(compact['jargon_summary'])+'</p></div>'
    else:body='<div class="formula">'+original+'</div>'
    return '<details class="score-details"><summary aria-controls="score-calculation" aria-label="计算明细" title="计算明细"><span aria-hidden="true">ⓘ</span></summary><div class="calculation'+(' compact' if compact else '')+'" id="score-calculation"><h2>计算明细</h2>'+metrics+body+'</div></details>'

def table(rows,left,right):
    return '<table><thead><tr><th scope="col">'+left+'</th><th scope="col">'+right+'</th></tr></thead><tbody>'+''.join('<tr><td>'+esc(a)+'</td><td>'+esc(b)+'</td></tr>' for a,b in rows)+'</tbody></table>'
def render(d,mode='full'):
    validate(d,mode)
    insufficient=d['scan_status']=='insufficient'
    score=None if insufficient else d['score']
    color='#a3a3a3' if insufficient else '#22c55e' if score<=20 else '#eab308' if score<=50 else '#f97316' if score<=80 else '#ef4444'
    gauge='';content=''
    if not insufficient:
        gauge=f'<div class="gauge" role="img" aria-label="BS 指数 {score:g}，满分100"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52" fill="none" stroke="#353535" stroke-width="7"/><circle cx="60" cy="60" r="52" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round" stroke-dasharray="{score/100*326.726:g} 326.726"/></svg><div class="value">{score:g}<small>BS INDEX'+(' · 估算' if d.get('estimated') else '')+'</small></div></div>'
    if insufficient:
        content='<section class="insufficient"><h2>信息不足，暂不评分</h2><p>'+esc(d.get('missing_information','请补充具体任务、工作产出及其用途。'))+'</p><p>这次材料不足以有效扫描；不把缺失信息填成五个零分。</p></section>'
    else:
        content=typeblock(d)
        if mode=='full':
            content+='<section class="work-value"><h2>工作价值扫描</h2>'+('<p class="value-summary">'+esc(d['summary'])+'</p>' if d.get('summary') else '')+'<div class="value-grid"><div class="value-box"><h3>有价值的工作</h3>'+bulletlist(d.get('value',[]) or ['材料尚未说明工作产出的用途。'])+'</div><div class="value-box risk"><h3>值得审视的流程与要求</h3>'+bulletlist(d.get('conditions',[]) or ['本次材料未提供相关信息。'])+'</div></div></section>'
            findings=[]
            for x in d.get('findings',[]):
                m=META[x['type']];v=d['types'][m['name_zh']]
                findings.append('<article class="finding"><h3>'+icon(m)+m['display_label']+f' · {v:g}/10</h3><p class="original">'+m['name_zh']+' · '+m['name_en']+'</p><p class="caption">扫描证据</p><blockquote>'+esc(x['evidence'])+'</blockquote><p class="caption">扫描仪解读</p><p>'+esc(x['interpretation'])+'</p></article>')
            content+='<section class="findings"><h2>扫描发现</h2>'+(''.join(findings) or '<p>本次未检出值得展开的 BS 成分。</p>')+paragraphs(d.get('evidence',[]))+'</section>'
            decoded=[(x['term'],x['meaning']) for x in d.get('decoding',[]) if x.get('confirmed') is not False]
            content+='<section class="decoder"><h2>职场黑话解码</h2>'+(table(decoded,'职场黑话','扫描仪翻译') if decoded else '<p class="muted">未检出空洞黑话；有具体用途的专业术语不计为空话。</p>')
            sub=d.get('subtext_decoder',[])
            if sub:content+='<div class="subtext"><h3>潜台词扫描</h3><p class="limit">对表达的玩味解读，不推断说话者动机，不额外参与评分。</p>'+table([(x['expression'],x['interpretation']) for x in sub],'原始表达','扫描仪翻译')+'</div>'
            content+='</section>'
        content+='<section class="closing"><h2>灵魂拷问</h2>'+('<p>'+esc(d['closing_commentary'])+'</p>' if d.get('closing_commentary') else '')+'<blockquote class="quote">'+esc(d.get('question','如果这项流程消失，谁会失去必要的信息？'))+'</blockquote></section>'
    # Older data has no new commentary fields: use its summary faithfully, never invent a quote.
    headline=d.get('headline_quote') or d.get('summary','')
    vals={'TITLE':esc(d.get('title','工作扫描报告')),'REPORT_CSS':(ROOT/'assets/report.css').read_text(),'MODE':'share' if mode=='share' else 'full','COLOR':color,'META':esc(d.get('scope','单次材料扫描')),'GAUGE':gauge,'BAND':'信息不足' if insufficient else esc(d.get('band','')),'HEADLINE':('<blockquote class="headline">'+esc(headline)+'</blockquote>') if headline and not insufficient else '', 'DETAILS':details(d) if mode=='full' and not insufficient else '', 'CONTENT':content,'FOOTER':esc(d.get('limitations','仅依据当前材料，不外推整个岗位或个人。'))+'<br>'+esc(SOURCE)}
    template=(ROOT/('assets/report-card.html' if mode=='share' else 'assets/report.html')).read_text()
    return re.sub(r'\{\{([A-Z_]+)\}\}',lambda m:vals[m[1]],template)

def markdown(d):
    validate(d,'markdown')
    lines=['# '+d.get('title','工作扫描报告'),'',d.get('scope','')]
    if d['scan_status']=='insufficient':return '\n'.join(html.escape(line,quote=False) for line in lines+['','信息不足，暂不评分。',d.get('missing_information','请补充具体任务及工作产出。')])+'\n'
    lines+=['',f"BS 指数：{d['score']:g}/100"+('（估算）' if d.get('estimated') else ''),'',d.get('headline_quote') or d.get('summary',''),'','基于当前材料的启发式扫描。','','## BS 成分扫描']
    for m in META.values():lines+=['',f"- {m['display_label']}（{m['name_zh']} · {m['name_en']}）：{d['types'][m['name_zh']]:g}/10。{m['description']}"]
    lines+=['','0 分表示本次材料未检出，不代表整个岗位不存在。','','## 工作价值扫描',d.get('summary',''),'有价值的工作：',*d.get('value',[]),'值得审视的流程与要求：',*d.get('conditions',[]),'','## 扫描发现']
    for x in d.get('findings',[]):lines+=['',META[x['type']]['display_label'],'证据：'+x['evidence'],'解读：'+x['interpretation']]
    lines+=['',*d.get('evidence',[]),'','## 职场黑话解码',*[x['term']+'：'+x['meaning'] for x in d.get('decoding',[]) if x.get('confirmed') is not False]]
    if d.get('subtext_decoder'):lines+=['','### 潜台词扫描（不额外计分）',*[x['expression']+'：'+x['interpretation'] for x in d['subtext_decoder']]]
    lines+=['','## 灵魂拷问',d.get('closing_commentary',''),d.get('question',''),'','## 计算明细（文本宿主直接展开）',*[f"{key}：{d[key]:g}" for key in ['logic','jargon','penalty']]]
    if d.get('score_breakdown'):
        lines += [d['score_breakdown'][k] for k in ['penalty_summary','formula','jargon_summary']]
    else:
        lines += [d.get('calculation','计算明细未提供，请补齐。')]
    return '\n'.join(html.escape(line,quote=False) for line in lines+['',d.get('limitations',''),SOURCE])+'\n'
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('output',type=Path);p.add_argument('--mode',choices=['full','share','markdown'],default='full');a=p.parse_args();d=json.loads(a.data.read_text(encoding='utf8'));a.output.write_text(markdown(d) if a.mode=='markdown' else render(d,a.mode),encoding='utf8')

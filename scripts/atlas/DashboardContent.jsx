import React, { useState, useMemo, useRef } from "react";
import { DataComponent, SortableRegion, SortableItem, useDataApp } from "../../data-app-public.jsx";
import "./dashboard.css";

const years=["2025","2026"];
const list=s=>s?s.split(" | "):[];
const count=n=>n.toLocaleString("en-US");
const share=(n,t)=>t?(n*100/t).toFixed(2)+"%":"—";
const short=c=>c.replace("IEEE ","").replace(" Security","");
const defaults={year:"",venue:"",subject:"",tag:"",query:"",word:""};
const stop=new Set(("and in of for the with on via to from against an using through towards toward by under at you is how when your can non over or into out who what as why if are our their a do it be we not no all has its so than have that this about after between without beyond new revisiting rethinking study understanding practical based efficient analysis attacks attack security secure large real world high low more scale novel approach framework using based").split(" "));
// Preserve spelling variants. One vote per distinct token per title.
function tokens(title){
  return new Set((title.normalize("NFKC").toLowerCase().match(/[a-z0-9]+/g)||[])
    .filter(w=>w.length>=2&&/[a-z]/.test(w)&&!stop.has(w)));
}
function Select({name,values,value,onPick}) {
  return <select aria-label={name} value={value} onChange={e=>onPick(e.target.value)}>
    <option value="">{name}</option>
    {values.map(v=><option key={v}>{v}</option>)}
  </select>;
}
function download(rows){
  const fields=Object.keys(rows[0]);
  const escape=s=>'"'+String(s??"").replace(/^[=+@\-\t\r]/,"'$&").replaceAll('"','""')+'"';
  const csv=[fields,...rows.map(r=>fields.map(k=>r[k]))].map(row=>row.map(escape).join(",")).join("\r\n");
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob(["\ufeff",csv],{type:"text/csv;charset=utf-8"}));
  a.download="security-papers-"+rows.length+".csv";a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),3000);
}
const layout=[
  ["scope"],["matrix","cloud"],["growth"],["library"],["sources"]
].map(items=>({id:"atlas:"+items[0],items}));
const byCount=(a,b)=>b.total-a.total;
const summ=(name,items)=>{
  const a=items.filter(r=>r.year===years[0]).length;
  return {name,a,b:items.length-a,total:items.length};
};
function analyze(rows,venues,topics,areas){
  const total=summ("总计",rows);
  const split=(names,test)=>names.map(name=>summ(name,rows.filter(r=>test(r,name))));
  const conf=split(venues,(r,c)=>r.conference===c);
  const grid=areas.map(name=>{
    const sub=rows.filter(r=>r.primary===name);
    return {...summ(name,sub),...Object.fromEntries(venues.map(c=>[c,sub.filter(r=>r.conference===c).length]))};
  }).filter(r=>r.total).sort(byCount);
  const tags=split(topics,(r,k)=>list(r.keywords).includes(k)).filter(r=>r.total).sort(byCount);
  const counts=new Map();
  for(const r of rows)for(const w of tokens(r.title))counts.set(w,1+(counts.get(w)||0));
  const words=Array.from(counts,([name,total])=>({name,total})).sort((a,b)=>byCount(a,b)||a.name.localeCompare(b.name,"en")).slice(0,50);
  const trend=items=>items.map(r=>({...r,
    share2025:share(r.a,total.a),share2026:share(r.b,total.b),
    delta:total.a&&total.b?100*(r.b/total.b-r.a/total.a):null}));
  return {total,conf,grid,tags,words,areaTrend:trend(grid),tagTrend:trend(tags)};
}
function Coverage({data,all,pick}){
  const {total,conf}=data;
  const peak=Math.max(1,...conf.flatMap(c=>[c.a,c.b]));
  return <div className="at-coverage">
    <div className="at-hero"><small>研究论文题录　/　当前筛选</small>
      <div className="at-number">{count(total.total)} <span>篇</span></div>
      <div className="at-years"><span>2025　<b>{count(total.a)}</b></span><span>2026　<b>{count(total.b)}</b></span></div>
      <small>全库 {count(all)} 篇 · 按会议举办年份统计</small>
    </div>
    <div className="at-compare">
      <div className="at-row"><b>会议</b><b>2025</b><b>2026</b><b>合计</b></div>
      {conf.map(c=><div className="at-row" key={c.name}>
        <button onClick={()=>pick({venue:c.name})} title={c.name}>{short(c.name)}</button>
        {[c.a,c.b].map((n,i)=><button className={"at-cell y"+i} key={i} disabled={!n} aria-label={c.name+" "+years[i]+" "+n+" 篇"}
          onClick={()=>pick({venue:c.name,year:years[i]})}>
          <span><i style={{width:n/peak*100+"%"}}/></span>{n}</button>)}
        <b>{c.total}</b></div>)}
    </div>
  </div>;
}
function Matrix({data,pick}){
  const [pct,setPct]=useState(false);
  const {grid,conf,total}=data;
  const cols=conf.filter(r=>r.total);
  const val=(r,c)=>pct?r[c.name]/c.total:r[c.name];
  const peak=Math.max(0.00001,...grid.flatMap(r=>cols.map(c=>val(r,c))));
  return <><div className="at-tools"><span>点击色块查看论文，颜色越深数值越大</span>
    <button className="at-link" onClick={()=>setPct(!pct)}>{pct?"切换篇数":"切换会内占比"}</button></div>
    <div className="at-scroll"><table><thead><tr><th>主方向</th>{cols.map(c=><th key={c.name}>{short(c.name)}</th>)}<th>合计</th></tr></thead>
    <tbody>{grid.map(r=><tr key={r.name}>
      <th><button onClick={()=>pick({subject:r.name})}>{r.name}</button></th>
      {cols.map(c=><td key={c.name}><button className="at-heat" disabled={!r[c.name]} style={{"--pct":(r[c.name]?9+84*Math.sqrt(val(r,c)/peak):0)+"%",color:val(r,c)/peak>.4?"white":"var(--text)"}}
        title={r.name+" · "+c.name+" · "+r[c.name]+" 篇 / "+c.total}
        onClick={()=>pick({subject:r.name,venue:c.name})}>{pct?share(r[c.name],c.total):r[c.name]}</button></td>)}
      <td><b>{pct?share(r.total,total.total):r.total}</b></td></tr>)}</tbody></table></div>
    {!grid.length&&<p>没有匹配的论文，请调整筛选条件。</p>}</>;
}
function Cloud({tags,rows,pick,raw,setRaw}){
  const n=rows.filter(r=>r.keywords).length;
  return <><div className="at-tools"><div className="at-pair">{["专题词云","标题高频词"].map((s,i)=><button key={s} aria-pressed={raw===!!i} onClick={()=>setRaw(!!i)}>{s}</button>)}</div></div>
  <div className="at-note">{raw?"统计当前 "+count(rows.length)+" 篇标题，去除常见词后显示前 50 个英文词。每篇每词只计一次，保留单复数区别。":<>标题命中 {tags.length} 个专题，覆盖 {count(n)} / {count(rows.length)} 篇。字号随篇数增大，同一篇可命中多个专题。</>}</div>
  <div className="at-cloud">{tags.map((r,i)=><button key={r.name}
    style={{fontSize:12+31*Math.sqrt(r.total/tags[0].total)+"px",color:"var(--ink"+i%4+")"}}
    title={r.name+" · "+r.total+" 篇"} onClick={()=>pick(raw?{word:r.name}:{tag:r.name})}>{r.name}<sup>{r.total}</sup></button>)}
  {!tags.length&&<p>当前范围没有匹配词语，可按标题检索。</p>}</div>
  <div className="at-note">{raw?"上标为包含该词的论文数。":"专题来自预设词表。"}点击词语可查看标题、作者和官方链接。</div></>;
}
function Growth({data,pick,area,setArea,trend}){
  const [more,setMore]=useState(false);
  const [order,setOrder]=useState("升幅优先");
  const [limit,setLimit]=useState(false);
  const canCompare=!!(data.total.a&&data.total.b);
  const sorted=trend.filter(r=>!limit||r.total>=10).sort((a,b)=>!canCompare||order==="篇数优先"?byCount(a,b):
    order==="降幅优先"?a.delta-b.delta:b.delta-a.delta);
  const max=Math.max(0.01,...sorted.map(r=>Math.abs(r.delta)));
  return <><div className="at-tools">
    <div className="at-pair">{["专题","主方向"].map((s,i)=><button key={s} aria-pressed={area===!!i} onClick={()=>setArea(!!i)}>{s}</button>)}</div>
    <label><input type="checkbox" checked={limit} onChange={e=>setLimit(e.target.checked)}/> 合计至少 10 篇</label>
    {canCompare&&<select aria-label="变化排序" value={order} onChange={e=>setOrder(e.target.value)}>{["升幅优先","降幅优先","篇数优先"].map(s=><option key={s}>{s}</option>)}</select>}
  </div>
  <p className="at-note">{canCompare?"每年占比按当前筛选结果计算。变化为 2026 年占比减去 2025 年占比，单位为百分点。":"当前筛选未覆盖两个年份，暂不比较增减。"} 少量论文也可能造成较大波动。</p>
  <div className="at-scroll"><table className="at-trend"><thead><tr><th>{area?"主方向":"专题"}</th><th>2025 / {count(data.total.a)} 篇</th><th>2026 / {count(data.total.b)} 篇</th><th>合计</th><th>变化（百分点）</th><th>减少　│　增加</th></tr></thead>
  <tbody>{sorted.slice(0,more?sorted.length:8).map(r=><tr key={r.name}>
    <th><button onClick={()=>pick(area?{subject:r.name}:{tag:r.name})}>{r.name}</button></th>
    <td>{r.a}<small>{r.share2025}</small></td><td>{r.b}<small>{r.share2026}</small></td><td>{r.total}</td>
    <td style={{color:r.delta<0?"var(--ink3)":"var(--ink1)"}}>{r.delta===null?"—":(r.delta>0?"+":"")+r.delta.toFixed(2)}</td>
    <td><div className="at-diverge">{canCompare&&<i style={{[r.delta<0?"right":"left"]:"50%",background:r.delta<0?"var(--ink3)":"var(--ink1)",width:Math.abs(r.delta)/max*50+"%"}}/>}</div></td>
  </tr>)}</tbody></table></div>
  {!sorted.length&&<p>当前范围没有符合条件的记录。</p>}
  {sorted.length>8&&<button className="at-link" onClick={()=>setMore(!more)}>{more?"收起":"展开全部 "+sorted.length+" 项 ↓"}</button>}</>;
}
function Library({rows,reset}){
  const [page,setPage]=useState(1);
  const [order,setOrder]=useState("年份从新到旧");
  const size=15;
  const pages=Math.max(1,Math.ceil(rows.length/size));
  const sorted=[...rows].sort((a,b)=>order==="标题 A–Z"?a.title.localeCompare(b.title,"en"):order==="官网顺序"?0:+b.year- +a.year);
  function pager(){return <div className="at-tools">
    <button className="at-btn" disabled={page<=1} onClick={()=>setPage(page-1)}>上一页</button>
    <select aria-label="页码" value={page} onChange={e=>setPage(+e.target.value)}>
    {Array.from({length:pages},(_,i)=><option key={i} value={i+1}>{i+1} / {pages} 页</option>)}</select>
    <button className="at-btn" disabled={page>=pages} onClick={()=>setPage(page+1)}>下一页</button></div>}
  return <><div className="at-tools"><strong>匹配 {count(rows.length)} 篇</strong>
    <select aria-label="论文排序" value={order} onChange={e=>{setOrder(e.target.value);setPage(1)}}>{["年份从新到旧","标题 A–Z","官网顺序"].map(s=><option key={s}>{s}</option>)}</select>
    <button className="at-btn" onClick={reset}>清除筛选</button>
    <button className="at-export" disabled={!rows.length} onClick={()=>download(sorted)}>导出全部匹配结果 ↓ CSV</button>
    {pager()}</div>
    <p className="at-note">点击标题展开作者与相关方向。标为“官网清单”的链接可能需要选择对应轮次，再用标题查找。</p>
    {sorted.slice((page-1)*size,page*size).map(r=><div className="at-record" key={r.id}>
      <div><b>{short(r.conference)} {r.year}</b><small>{r.primary}</small></div>
      <details><summary>{r.title}</summary>
        <p>{r.authors}</p>
        <p>编号 {r.id}　{r.cycle_or_session}　{r.related&&"其他匹配方向　"+r.related}</p>
        <p>专题　{r.keywords||"未命中预设词表"}</p></details>
      <a href={r.link} target="_blank" rel="noreferrer">{r.link_type} ↗</a>
    </div>)}
    {!rows.length?<p>没有匹配的论文，请清除筛选或缩短搜索词。</p>:pager()}</>;
}
function Methods({catalog,all}){
  return <><div className="at-sources">{catalog.map(c=><a key={c.source} href={c.source} target="_blank" rel="noreferrer">{short(c.conference)} {c.year}　<b>{c.count} 篇 ↗</b></a>)}</div>
  <div className="at-note">
    <p>按会议届次统计。CCS、NDSS 和 IEEE S&amp;P 采用官方录用名单，S&amp;P 2026 包括页面另列的上一年第一轮论文 1 篇。USENIX Security 从技术日程中排除 Enigma 与获奖讨论，逐题核对
    <a href="https://www.usenix.org/sites/default/files/sec25_contents.pdf" target="_blank" rel="noreferrer"> 2025 目录</a> 和
    <a href="https://www.usenix.org/sites/default/files/sec26_contents.pdf" target="_blank" rel="noreferrer"> 2026 目录</a>。</p>
    <p>主方向按英文标题规则首次命中归类，其他命中方向保存在论文详情中。全库有 {all.filter(r=>r.primary==="其他或待判断").length} 篇未命中主方向规则。专题独立计数，Agent 等词可能有多种含义。数据适合初筛，选题前请复核原文。</p>
    <p>采集日期 {catalog[0]?.accessed_utc.slice(0,10)} UTC　·　离线快照，来源链接需联网。</p>
  </div></>;
}
export function DashboardContent(){
  const {reviewedRows}=useDataApp();
  const all=reviewedRows("papers");
  const catalog=reviewedRows("catalog");
  const [f,set]=useState(defaults);
  const [area,setArea]=useState(false);
  const [raw,setRaw]=useState(false);
  const focus=useRef(null);
  const go=()=>requestAnimationFrame(()=>focus.current?.scrollIntoView({block:"start"}));
  const pick=patch=>{set({...f,...patch});go()};
  const reset=()=>set(defaults);
  const {venues,areas,topics,rows,data}=useMemo(()=>{
    const venues=[...new Set(catalog.map(c=>c.conference))];
    const areas=[...new Set(all.map(r=>r.primary))].sort();
    const topics=[...new Set(all.flatMap(r=>list(r.keywords)))].sort();
    const q=f.query.trim().toLowerCase().split(/\s+/);
    const rows=all.filter(r=>(!f.year||r.year===f.year)&&(!f.venue||r.conference===f.venue)&&(!f.subject||r.primary===f.subject)
      &&(!f.tag||list(r.keywords).includes(f.tag))&&(!f.word||tokens(r.title).has(f.word))&&q.every(s=>[r.title,r.authors,r.id,r.cycle_or_session,r.primary,r.related,r.keywords].join(" ").toLowerCase().includes(s)));
    return {venues,areas,topics,rows,data:analyze(rows,venues,topics,areas)};
  },[all,catalog,f]);
  const trend=area?data.areaTrend:data.tagTrend;
  const cloud=raw?data.words:data.tags;
  const controls=[["year","全部年份",years],["venue","全部会议",venues],["subject","全部主方向",areas],["tag","全部专题",topics]];
  const blocks=[
    ["scope","会议与年份",12,data.conf,<Coverage data={data} all={all.length} pick={pick}/>],
    ["matrix","研究方向 × 会议",7,data.grid,<Matrix data={data} pick={pick}/>],
    ["cloud","标题中的研究主题",5,cloud,<Cloud tags={cloud} rows={rows} pick={pick} raw={raw} setRaw={setRaw}/>],
    ["growth","哪些方向的占比在变？",12,trend,<Growth data={data} trend={trend} area={area} setArea={setArea} pick={pick}/>],
    ["library","逐篇检索",12,rows,<div ref={focus} className="at-target">
      {Object.values(f).some(Boolean)&&<div className="at-chips">{Object.entries(f).map(([k,v])=>v&&<button key={k} onClick={()=>set({...f,[k]:""})}>{v} ×</button>)}</div>}
      <Library key={JSON.stringify(f)} rows={rows} reset={reset}/></div>],
    ["sources","全库来源与统计口径",12,catalog,<Methods catalog={catalog} all={all}/>]
  ];
  return <article className="atlas">
    <div className="at-filters">
      <input type="search" aria-label="检索" placeholder="搜标题、作者、编号或关键词" value={f.query} onChange={e=>set({...f,query:e.target.value})} onKeyDown={e=>{if(e.key==="Enter"&&!e.nativeEvent.isComposing)go()}}/>
      {controls.map(([k,name,values])=><Select key={k} name={name} values={values} value={f[k]} onPick={v=>set({...f,[k]:v})}/>)}
      <button className="at-btn" onClick={reset}>重置</button>
      {f.word&&<button className="at-btn" onClick={()=>set({...f,word:""})}>标题含 {f.word} ×</button>}
      <button className="at-export" onClick={go}>查看 {count(rows.length)} 篇 ↓</button>
    </div>
    <SortableRegion id="dashboard:atlas:canvas" variant="canvas" spacing="standard" columns={12} rows={layout} label="研究地图">
    {blocks.map(([id,title,span,display,body])=><SortableItem key={id} id={id} label={title} kind="table" span={span}>
      <DataComponent variant="card" kind="table" id={id} title={title} queryId={id==="sources"?"catalog":"papers"}
        displayRows={display} sourceRows={id==="sources"?catalog:rows}>
        <div className="at-body" data-reviewed-rows="true">{body}</div>
      </DataComponent>
    </SortableItem>)}
    </SortableRegion>
    <button className="at-btn at-top" onClick={()=>window.scrollTo({top:0,behavior:"smooth"})}>↑ 返回筛选</button>
  </article>;
}

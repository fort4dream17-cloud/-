import {finite,price} from './engine.js';
// Legacy source JSON remains KRW_100M; every displayed/exported money value is KRW_1B.
export const billions=value=>finite(value)?value/10:null;
export function flowRegime(actor){let long=actor?.[60]?.amount,short=actor?.[5]?.amount;if(!finite(long)||!finite(short))return '기간 비교 미확인';if(long>0&&short>0)return '장·단기 순매수';if(long>0&&short<0)return '누적 매수 속 단기 매도';if(long<0&&short>0)return '누적 매도 속 단기 매수';if(long<0&&short<0)return '장·단기 순매도';return '최근 5일 중립';}
export function longFlowRanking(items,actor,side,metric='cap'){
 if(!['foreign','pension'].includes(actor)||!['buy','sell'].includes(side)||!['amount','cap','turnover'].includes(metric))throw Error('60일 랭킹 기준 오류');
 return items.filter(m=>{let w=m.actors[actor][60];return (!Number.isInteger(m.flow60Sessions)||m.flow60Sessions>=60)&&finite(w.amount)&&finite(w[metric])&&(side==='buy'?w.amount>0:w.amount<0)}).sort((a,b)=>{let d=(a.actors[actor][60][metric]-b.actors[actor][60][metric])*(side==='buy'?-1:1);return d||a.last.code.localeCompare(b.last.code)});
}
export function verifiedDisclosure(records,code,cutoff){
 return records.filter(r=>r.code===code&&r.verification==='opendart_api'&&r.ratio_type==='stock_etc_reported'&&/^\d{8}$/.test(r.corp_code||'')&&['국민연금공단','국민연금관리공단'].includes(r.reporter)&&finite(r.ownership_pct)&&r.ownership_pct>=0&&r.ownership_pct<=100&&/^\d{4}-\d{2}-\d{2}$/.test(r.published_at||'')&&r.published_at<=cutoff&&(Date.parse(cutoff)-Date.parse(r.published_at))/86400000<=365&&/^\d{14}$/.test(r.rcept_no||'')&&r.rcept_no.slice(0,8)===r.published_at.replaceAll('-','')&&r.source_url==='https://dart.fss.or.kr/dsaf001/main.do?rcpNo='+r.rcept_no).sort((a,b)=>b.published_at.localeCompare(a.published_at)||b.rcept_no.localeCompare(a.rcept_no))[0]||null;
}
export function priceHistoryRows(m,history){
 const priced=m.rows.some(r=>!finite(r.close)||r.close<=0)?m.rows.filter(r=>finite(r.close)&&r.close>0):m.rows;
 if(!(typeof history?.meta?.as_of==='string'&&history.meta.as_of>=(priced.at(-1)?.date||''))||history.meta.price_basis!=='raw'||!Array.isArray(history.stocks?.[m.last.code])||!Array.isArray(history.benchmarks))return priced;
 const tuples=history.stocks[m.last.code],bench=new Map(history.benchmarks),observed=new Map(priced.map(r=>[r.date,r]));
 let seen=new Set(),lastDate='';
 for(const q of tuples){if(!Array.isArray(q)||q.length!==3||typeof q[0]!=='string'||q[0]<=lastDate||q[0]>history.meta.as_of||(q[1]!==null&&(!finite(q[1])||q[1]<=0))||(q[2]!==null&&(!finite(q[2])||q[2]<0)))return priced;lastDate=q[0];seen.add(q[0]);}
 if(!tuples.length||tuples.at(-1)[0]!==history.meta.as_of)return priced;
 // Provider disagreement in the overlapping window invalidates the extra history.
 if(priced.some(r=>!seen.has(r.date)||tuples.find(q=>q[0]===r.date)?.[1]!==r.close))return priced;
 let first=tuples.findIndex(q=>finite(q[1]));if(first<0)return priced;
 return tuples.slice(first).map(([date,close,volume])=>({date,close,volume,benchmark:bench.get(date)??null,...observed.get(date)}));
}


// Period labels follow observed investor-flow dates, never stale imported summaries.
export function observedFlowWindow(dataset,n=60){
 const dates=[...new Set((dataset.rows||[]).map(r=>r.date).filter(d=>d<=dataset.meta.as_of))].sort().slice(-n);
 return dates.length?{from:dates[0],to:dates.at(-1),sessions:dates.length,complete:dates.length===n}:null;
}

// Display the latest verified cap, with its own date; never use it as today's denominator.
export function latestCapitalization(m,quotes){
 let candidates=m.rows.filter(r=>finite(r.marketcap)&&r.marketcap>0&&r.date<=m.last.date).map(r=>({amount:r.marketcap,date:r.date,source:'수급 원자료'}));
 const q=quotes?.meta?.unit==='KRW'&&quotes.meta.web_login===false?quotes.stocks?.[m.last.code]:null;
 if(q&&q.code===m.last.code&&q.date<=m.last.date&&finite(q.marketcap)&&q.marketcap>0)candidates.push({amount:q.marketcap/1e8,date:q.date,source:quotes.meta.source||'KRX OpenAPI'});
 return candidates.sort((a,b)=>b.date.localeCompare(a.date))[0]||null;
}
export function restoreSameDateCaps(data,quotes){
 if(data.meta.data_kind!=='real'||quotes?.meta?.unit!=='KRW'||quotes.meta.web_login!==false)return data;
 for(const r of data.rows){const q=quotes.stocks?.[r.code];if(r.marketcap===null&&q?.code===r.code&&q.date===r.date&&finite(q.marketcap)&&q.marketcap>0){r.marketcap=q.marketcap/1e8;r.marketcap_source=quotes.meta.source;r.marketcap_date=q.date;}}
 return data;
}
export function availableRankingMetric(items,metric){return metric==='cap'&&items.length&&items.every(m=>!finite(m.actors.foreign[60].cap)&&!finite(m.actors.pension[60].cap))?'amount':metric;}

export function rollingFlowIntensity(rows,key,n=5){return rows.map((_,i)=>{if(i<n-1)return null;const a=rows.slice(i-n+1,i+1);if(a.some(r=>!finite(r[key])||!finite(r.turnover)))return null;const t=a.reduce((s,r)=>s+r.turnover,0);return t>0?a.reduce((s,r)=>s+r[key],0)/t*100:null;});}
export function snapshotFor(snapshots,code){const r=snapshots?.stocks?.[code];return r?.code===code?r:null;}

// Screen-only normalization by the explicitly dated latest available cap.
// Never mutate signal/backtest metrics or relabel a snapshot as historical data.
export function rankingCapitalization(item,reference){
 if(!finite(reference?.amount)||reference.amount<=0)return item;
 const actors={...item.actors};
 for(const actor of ['foreign','pension']){const a=actors[actor],w=a?.[60];if(!w)continue;actors[actor]={...a,60:{...w,cap:finite(w.amount)?w.amount/reference.amount*100:null,capDate:reference.date}};}
 return {...item,actors};
}

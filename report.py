from pathlib import Path
import pandas as pd

def render(r,s):
    gain=100*(1-s.loc['boost','MAE_MW']/s.loc['weekly','MAE_MW'])
    labels=['Same weekday last week','Gradient boosting','Published · later access']
    rows=''.join(f'<tr><td>{label}</td><td>{m:.2f}</td><td>{h:.2f}</td><td>{int(hit)}</td><td>{int(big)}</td></tr>' for label,(_,m,h,hit,big) in zip(labels,s.values))
    monthly=(r[['weekly','boost']].sub(r.actual,axis=0).abs().groupby(r.index.month).mean())
    bars=''.join(f'<div><b>{day.strftime("%b")}</b><section><i style="width:{a/10}%"></i><i style="width:{b/10}%"></i></section><span>{a:.0f} / {b:.0f}</span></div>' for day,(a,b) in zip(pd.date_range('2025-01-01',periods=12,freq='MS'),monthly.values))
    data=pd.read_csv('profiles.csv')
    profiles={day:g.iloc[:,2:].values.tolist() for day,g in data.groupby('day')}
    Path('index.html').write_text(f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>GridSense | AZPS replay</title>
<style>
*{{box-sizing:border-box}}body{{margin:auto;max-width:1030px;padding:4vw;background:#f4f3eb;color:#132c34;font:16px/1.5 system-ui}}header,div{{display:flex;align-items:center;justify-content:space-between;gap:12px}}header,b,span,select{{font: bold 13px monospace}}header{{letter-spacing:1px;border-bottom:1px solid;padding-bottom:18px}}h1{{font:normal clamp(40px,6vw,72px)/1.03 Georgia;letter-spacing:-2px;margin-bottom:12px}}article,aside{{padding:clamp(14px,3vw,32px);border-radius:16px;margin:20px 0;background:white;overflow:auto}}aside{{background:#102e38;color:white}}h2{{margin:0 0 12px;line-height:1.2}}table{{width:100%;font-variant-numeric:tabular-nums;border-collapse:collapse;text-align:right}}td,th{{padding:12px 6px;border-bottom:1px solid #ddd}}td:first-child,th:first-child{{text-align:left}}tr:nth-child(2){{background:#def5ea}}main{{display:grid;grid-template-columns:1fr 1fr;gap:0 36px}}div{{margin:12px 0}}section{{flex:1}}i{{display:block;height:7px;background:#dc8651;margin:3px 0}}i+i{{background:#13796c}}select{{padding:10px;border-radius:6px}}svg{{width:100%}}small{{display:block;margin-top:14px}}@media(max-width:720px){{main{{display:block}}table{{font-size:12px}}td,th{{padding:8px 2px}}header{{font-size:11px}}}}
</style>
<header>▥ GRIDSENSE / AZPS <span>2025 &nbsp;•&nbsp; 365 DAYS</span></header>
<h1>When will demand peak<br>in Arizona?</h1>
<p>Arizona Public Service territory · Historical replay at 18:00 MST the night before · Hourly average MW</p>
<article><h2>{gain:.2f}% lower peak error than last week’s profile</h2>
<table><thead><tr><th>Method</th><th>MAE<br>MW</th><th>MAE<br>hours</th><th>Days<br>±1 h</th><th>Days off<br>≥500 MW</th></tr></thead><tbody>{rows}</tbody></table>
<small>Lower MAE is better. EIA releases the published reference on the target morning. It had the lowest MW error and was never an input.</small></article>
<aside><h2>Replay a day</h2><label>Operating date &nbsp; <select id=date aria-label="Operating date"></select></label>
<p id=legend></p><svg viewBox="0 0 660 270" role="img" aria-label="Hourly demand curves"></svg>
<small>Hour ending in MST · HE 24 ends at midnight. Values above show each curve’s peak MW and hour.</small>
<p>Inspect February 13. Demand reached 10,529 MW then fell to 4,210 MW in one hour. Removing only that score drops model MAE to 431.42 MW. The headline keeps it.</p></aside>
<article><h2>June and July drove the gains</h2>Monthly peak MAE in MW &nbsp; <b style="color:#a44c20">Weekly</b> / <b style="color:#13796c">Boosting</b>
<main>{bars}</main>Boosting lost in five months. A calendar and past load alone cannot anticipate every change in demand.</article>
<footer>Yojak Choubisa · AI-assisted portfolio study · Source: U.S. EIA, Form EIA-930, 2023–25. Revised archive, no live dispatch use.</footer>
<script>const data={profiles};</script>"""+"""
<script>
const menu=document.querySelector('select'),plot=document.querySelector('svg');
for(const d of Object.keys(data))menu.add(new Option(d,d));
menu.value='2025-07-09';
function draw(){
 const rows=data[menu.value],top=Math.ceil(Math.max(...rows.flat())/2000)*2000;
 let svg='',key='';
 const x=i=>60+25*i,y=v=>235-215*v/top;
 for(let v=0;v<=top;v+=2000)svg+='<path stroke="#38515a" d="M60 '+y(v)+'h575"/><text fill="white" y="'+(y(v)+5)+'">'+v+'</text>';
 for(let h of [1,4,8,12,16,20,24])svg+='<text fill="white" y="260" x="'+(x(h-1)-5)+'">'+h+'</text>';
 ['Actual','Weekly','Boost','Published'].forEach((name,j)=>{
 const a=rows.map(row=>row[j]),peak=Math.max(...a),i=a.indexOf(peak),c=['white','#ffa868','#59e2bb','#c6acff'][j];
 key+='<span style="display:inline-block;color:'+c+'">'+name+' '+Math.round(peak)+' · HE '+(i+1)+'</span> &nbsp; ';
 svg+='<polyline stroke="'+c+'" stroke-width="3" fill="none" points="'+a.map((v,i)=>x(i)+','+y(v)).join(' ')+'"/><circle r="5" fill="'+c+'" cx="'+x(i)+'" cy="'+y(peak)+'"/>';
 });
 plot.innerHTML=svg;document.querySelector('#legend').innerHTML=key;
}
menu.onchange=draw;draw();
</script></html>""",encoding='utf8')

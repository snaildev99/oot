(() => {
  "use strict";
  const D=window.backfillData, tracks=window.finishTracks;
  const byId=id=>document.getElementById(id);
  const ink="#1f2935", blue="#305599", red="#b34428", paper="#fdfcf9";
  const clamp=(v,a,b)=>Math.max(a,Math.min(v,b));
  const scale=(a,b,x,y)=>v=>x+(v-a)/(b-a)*(y-x);
  const tick=(x,y,s,anchor="middle",cls="")=>`<text class="${cls}" x="${x}" y="${y}" text-anchor="${anchor}">${s}</text>`;
  const line=(x,y,a,b,cls="guide",extra="")=>`<line x1="${x}" y1="${y}" x2="${a}" y2="${b}" class="${cls}" ${extra}/>`;
  const path=(points,col,w=2.5,extra="")=>`<path d="M${points.join(' L')}" fill="none" stroke="${col}" stroke-linecap="round" stroke-linejoin="round" stroke-width="${w}" ${extra}/>`;
  const dot=(x,y,col,r=5)=>`<circle cx="${x}" cy="${y}" fill="${col}" r="${r}" stroke="${paper}" stroke-width="1.7"/>`;
  const rect=(x,y,w,h,fill)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}"/>`;
  const svg=(el,w,h,s)=>el.innerHTML=`<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" aria-hidden="true">${s}</svg>`;
  function pressed(name,v) {
    document.querySelectorAll(`[data-${name}]`).forEach(b=>b.setAttribute("aria-pressed",Number(b.dataset[name])===v));
  }
  function presets(name,cb){
    document.querySelectorAll(`[data-${name}]`).forEach(b=>b.addEventListener("click",()=>cb(Number(b.dataset[name]))));
  }
  function drag(el,cb){
    const move=e=>{
      const box=el.getBoundingClientRect();
      cb(e.clientX-box.left,e.clientY-box.top);
    };
    el.addEventListener("pointerdown",e=>{
      if(e.button!==0)return;
      el.setPointerCapture(e.pointerId);
      move(e);
    });
    el.addEventListener("pointermove",e=>{if(el.hasPointerCapture(e.pointerId)) move(e)});
  }

  // Both trajectories use the original full-game samples. A completed run freezes.
  const flight=byId("trajectory"), play=byId("play"), time=byId("time");
  let timer=null;
  function stop(){
    clearInterval(timer);timer=null;
    play.textContent="Play";play.setAttribute("aria-label","Play the final hop");
  }
  function drawFlight(){
    const t=Number(time.value), w=flight.clientWidth, small=w<535;
    const left=small?32:43, right=w-12, base=small?155:187, top=36;
    const x=scale(23.75,29,left,right), y=scale(0,.62,base,top);
    let s=rect(x(27.8),top-9,right-x(27.8),base-top+9,"#f7eee2");
    for(const v of [0,.2,.4,.6]){
      s+=line(left,y(v),right,y(v),v?"guide":"axis");
      s+=tick(left-8,y(v)+4,v.toFixed(1),"end");
    }
    s+=tick(left,16,"Height (m)","start","label");
    for(let a=24;a<=29;a++)s+=tick(x(a),base+20,a);
    s+=tick((right+left)/2,base+42,"Distance (m)");
    s+=line(x(27.8),21,x(27.8),base,"",`stroke="${ink}" stroke-dasharray="4,4"`);
    s+=tick(small?right:x(27.8),16,"Plate · 27.80 m",small?"end":"middle","label");
    let dots="";
    for(const [key,col] of [["cruise",blue],["backfill",red]]){
      const track=tracks[key], row=track[Math.min(track.length-1,t-track[0][0])];
      const point=([,a,b])=>[x(a),y(b)];
      s+=path(track.map(point),col,1.8,'opacity=".42" stroke-dasharray="3,4"');
      s+=path(track.filter(a=>a[0]<=t).map(point),col,2.6);
      dots+=dot(...point(row),col,5.4);
      const state=row[0]<t?"Finished · "+row[0]:(row[3]?"Grounded":"Airborne");
      byId(key+"-read").textContent=`${row[1].toFixed(3)} m · ${state}`;
    }
    svg(flight,w,base+49,s+dots);
    byId("frame").textContent=t;
    pressed("time",t);
  }
  function setFrame(t){stop();time.value=t;drawFlight()}
  presets("time",setFrame);
  time.addEventListener("input",()=>setFrame(time.value));
  drag(flight,(a,b)=>{
    // Snap to the nearest actual observation on either arc.
    const w=flight.clientWidth,small=w<535;
    const x=scale(23.75,29,small?32:43,w-12), y=scale(0,.62,small?155:187,36);
    let best=Infinity, t=244;
    for(const [f,d,h] of [...tracks.cruise,...tracks.backfill]){
      const distance=Math.hypot(a-x(d),b-y(h));
      if(distance<best){best=distance;t=f}
    }
    setFrame(t);
  });
  play.addEventListener("click",()=>{
    if(timer!==null){stop();return}
    if(+time.value>=282)time.value=244;
    play.textContent="Pause";play.setAttribute("aria-label","Pause the final hop");
    drawFlight();
    timer=setInterval(()=>{
      time.value=+time.value+1;drawFlight();
      if(+time.value>=289)stop();
    },100);
  });
  document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});

  // An interval's right edge counts as a hit. Never interpolate across a landing.
  function lookup(rows,d){
    let a=0,b=rows.length-1;
    while(a<b){const m=(a+b)>>1;if(rows[m].end>=d)b=m;else a=m+1}
    return rows[a];
  }
  const chart=byId("steps"), distance=byId("distance-slider"), metres=byId("metres");
  let view=[D.min,D.max];
  function plan(p){
    if(!p.n)return "Opening hop, then roll out";
    return p.rolls.join(" / ")+" f";
  }
  function drawSavings(){
    const d=Number(distance.value)/1000, w=chart.clientWidth, small=w<535;
    const l=small?23:34,r=w-18,top=33,h=small?78:96,offset=h+46;
    const [low,high]=view, x=scale(low,high,l,r);
    let s="", rows="", info="";
    for(const [key,label,color,n,ceiling] of [["plane","Vertical plane",blue,0,2],["plate","Grounded plate",red,1,6]]){
      const u=top+n*offset,y=scale(0,ceiling,u+h,u);
      const series=D[key], chosen=lookup(series,d), fixed=chosen.fixed, best=chosen.best;
      const saved=fixed.frame-best.frame;
      s+=tick(l,u-14,label,"start","label");
      s+=tick(r,u-14,saved+" frame"+(saved===1?"":"s")+" saved","end",n?"backfill":"cruise");
      for(const v of [0,ceiling/2,ceiling]){
        s+=line(l,y(v),r,y(v));s+=tick(l-9,y(v)+4,v,"end");
      }
      let start=low, pts=[];
      for(const bin of series){
        if(bin.end<low)continue;
        const value=bin.fixed.frame-bin.best.frame, end=Math.min(high,bin.end);
        pts.push([x(start),y(value)],[x(end),y(value)]);
        if(end>=high)break;
        start=end;
      }
      s+=path(pts,color,1.25);
      s+=line(x(d),u-5,x(d),u+h+3,"",`stroke="${ink}" stroke-width="1.2" stroke-dasharray="3,3"`);
      s+=dot(x(d),y(saved),color,5.2);
      rows+=`<tr><th scope="row">${label}</th><td>${fixed.frame}</td><td>${best.frame}</td><td class="${n?"red":"blue"}"><b>${saved} f</b></td></tr>`;
      info+=`<div><b>${n?"Plate":"Plane"} plan</b> &nbsp; ${plan(best)} · ${best.ground?"grounded":"airborne"} at ${best.x.toFixed(4)} m</div>`;
    }
    const bottom=top+offset+h;
    const ticks=low===D.min&&high===D.max?(small?[3,9,15,21,29.2]:[3,6,9,12,15,18,21,24,27,29.2]):[low,low+.5,low+1,low+1.5,high];
    for(const a of ticks)s+=tick(x(a),bottom+20,Number(a.toFixed(2)));
    s+=tick((r+l)/2,bottom+43,"Distance to finish (m)");
    svg(chart,w,bottom+49,s);
    byId("totals").innerHTML=rows;
    byId("plans").innerHTML=info;
    const chosen=lookup(D.plate,d).best;
    byId("use-plate").hidden=chosen.n===0;
    byId("use-plate").textContent="Inspect the "+d.toFixed(3)+" m plate split ↓";
    pressed("mm",+distance.value);
    distance.setAttribute("aria-valuetext",d.toFixed(3)+" metres");
  }
  function setDistance(mm,update=true){
    distance.value=clamp(Math.round(mm),D.min*1000,D.max*1000);
    const d=+distance.value/1000;
    if(update)metres.value=d.toFixed(3);
    if(d<view[0]-1e-9||d>view[1]+1e-9)zoom(true);
    drawSavings();
  }
  function zoom(on){
    const d=Number(distance.value)/1000;
    const lo=clamp(Math.round((d-1)*100)/100,D.min,D.max-2);
    view=on?[lo,lo+2]:[D.min,D.max];
    byId("zoom").textContent=on?"Full range":"Zoom to 2 m";
    byId("zoom").setAttribute("aria-pressed",on);
  }
  byId("zoom").addEventListener("click",()=>{zoom(view[1]-view[0]>2.01);drawSavings()});
  drag(chart,x=>setDistance(1000*scale(chart.clientWidth<535?23:34,chart.clientWidth-18,...view)(clamp(x,chart.clientWidth<535?23:34,chart.clientWidth-18))));
  presets("mm",mm=>setDistance(mm));
  distance.addEventListener("input",()=>setDistance(+distance.value));
  metres.addEventListener("input",()=>{if(metres.value&&metres.validity.valid)setDistance(1000*metres.valueAsNumber,false)});
  metres.addEventListener("change",()=>setDistance(metres.value?metres.valueAsNumber*1000:+distance.value));
  metres.addEventListener("keydown",e=>{if(e.key==="Enter")metres.blur()});

  const speed=byId("velocity"), sample=byId("sample");
  const gain=j=>D.speed[13+j]*1000/60;
  const v=i=>D.speed[i-1];
  function drawSpeed(){
    const selected=Number(sample.value), w=speed.clientWidth, small=w<560;
    const l=small?44:54, r=small?w-15:w*.53, top=44, h=small?122:158;
    const x=scale(3,29,l,r), y=scale(5.6143,5.61808,top+h,top);
    let s=tick(l,18,"Roll speed (m/s)","start","label")+rect(x(14.5),top,x(17.5)-x(14.5),h,"#f7eee2");
    for(const a of [5.615,5.616,5.617,5.618])s+=line(l,y(a),r,y(a))+tick(l-7,y(a)+4,a.toFixed(3),"end");
    for(const i of [3,8,12,16,20,24,29])s+=tick(x(i),top+h+18,i);
    s+=tick((r+l)/2,top+h+40,"Speed sample");
    const ticks=Array.from({length:27},(_,i)=>i+3);
    s+=path(ticks.map(i=>[x(i),y(v(i))]),blue,2.1);
    for(const i of ticks)s+=dot(x(i),y(v(i)),i>=15&&i<=17?red:blue,3);
    s+=line(x(selected),y(v(selected)),x(selected),top+h,"",'stroke="#555" stroke-dasharray="3,4"')+dot(x(selected),y(v(selected)),red,5.4);
    const xl=small?l:w*.62,xr=w-12, yt=small?top+h+98:top, cx=scale(.5,3.5,xl,xr);
    s+=tick(xl,yt-26,"Gain relative to a (µm)","start","label");
    s+=line(xl,yt+h,xr,yt+h,"axis");
    for(let j=1;j<=3;j++){
      const d=(gain(j)-gain(1))*1000, a=cx(j), b=yt+h*(1-d/.439), label="abc"[j-1];
      s+=line(a,yt+h,a,b,"",`stroke="${red}" stroke-width="${selected===14+j?4:2}"`)+dot(a,b,red,selected===14+j?6:4);
      s+=tick(a,b-12,d.toFixed(3),"middle","backfill")+tick(a,yt+h+21,`${label} · ${j+14}`,"middle","label");
    }
    svg(speed,w,yt+h+46,s);
    byId("sample-no").textContent=selected;
    byId("velocity-read").innerHTML=`<b>${v(selected).toFixed(8)} m/s</b> · ${selected>=15?"Extension "+(selected-14)+" adds "+gain(selected-14).toFixed(8)+" mm":selected===14?"Transition out of the 13-frame roll":"Inside the minimum roll"}`;
    pressed("sample",selected);
  }
  presets("sample",i=>{sample.value=i;drawSpeed()});
  sample.addEventListener("input",drawSpeed);
  drag(speed,(a,b)=>{
    const w=speed.clientWidth, small=w<560;
    if((!small&&a>w*.58)||(small&&b>216)){
      sample.value=Math.round(clamp(scale(small?44:w*.62,w-12,14.5,17.5)(a),15,17));
    }else sample.value=Math.round(scale(small?44:54,small?w-15:w*.53,3,29)(a));
    drawSpeed();
  });

  // The tie convention only orders equal profiles. Recompute for every new budget.
  function split(n,e){
    const q=Math.floor(e/n), pairs=Math.floor(e/2), odd=e%2;
    return Array.from({length:n},(_,i)=>e<2*n?
      13+(i>=n-pairs?2:0)+(i===n-1?odd:0):
      13+q+(i>=n-e%n?1:0));
  }
  const count=byId("count"), extra=byId("extra");
  function drawSplit(){
    const n=+count.value;
    extra.max=n*15;
    const e=+extra.value, rolls=split(n,e);
    const mm=rolls.reduce((sum,r)=>{
      for(let j=1;j<=r-13;j++)sum+=gain(j);
      return sum;
    },0);
    const slats=rolls.map((r,i)=>`<div class="one"><div class="slat"><div class="base"></div><div class="delay" style="width:${(r-13)*100/28}%"></div></div><b>${r}</b><small>Roll ${i+1}</small></div>`).join("");
    byId("extra-no").textContent=e;
    byId("rolls").innerHTML=`<div class="slats" style="grid-template-columns:repeat(${n},1fr)">${slats}</div>Planned landing <b>${31+43*n+e} f</b> &nbsp; · &nbsp; Modelled gain <b>${(mm/1000).toFixed(4)} m</b>`;
    for(const btn of document.querySelectorAll("[data-extra]"))btn.disabled=+btn.dataset.extra>n*15;
    pressed("extra",e);
  }
  presets("extra",e=>{extra.value=e;drawSplit()});
  byId("use-plate").addEventListener("click",()=>{
    const plan=lookup(D.plate,+distance.value/1000).best;
    if(!plan.n)return;
    count.value=plan.n;extra.max=15*plan.n;extra.value=plan.extra;
    drawSplit();
  });
  count.addEventListener("change",drawSplit);
  extra.addEventListener("input",drawSplit);
  function draw(){drawFlight();drawSavings();drawSpeed();drawSplit()}
  draw();
  let resize;
  window.addEventListener("resize",()=>{cancelAnimationFrame(resize);resize=requestAnimationFrame(draw)});
})();

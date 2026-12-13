"use strict";
const el = id => document.getElementById(id);
const video = document.querySelector("video"), audio = document.querySelector("audio");
const say = text => el("status").textContent = text;
let versions = [], selected = 0, wave = [], assets = [];
const value = id => el(id).value;
const number = id => Number(value(id));
async function api(path, body, method = body === undefined ? "GET" : "POST") {
  const response = await fetch(path, {method, body, headers: {"X-Studio":"1"}});
  if (!response.ok) {
    if (response.status === 401) session(false);
    const messages = {401:"Enter the current terminal code.",409:"Revision or upload conflict. Refresh before continuing.",
      422:"Checksum mismatch. Select the original file again.",507:"Not enough disk space."};
    throw Error(messages[response.status] || "Check the file, permission, font and timing. Both tracks must cover the edit.");
  }
  return response.json();
}
function session(active) {
  document.querySelector("main").hidden = !active;
  el("login").hidden = active;
  el("logout").hidden = !active;
  if (!active) {audio.pause(); video.pause();}
}
function handle(fn) {
  return async event => {
    event?.preventDefault();
    const button = event?.submitter;
    if (button) button.disabled = true;
    try {await fn();} catch (e) {say(e.message);}
    finally {if (button) button.disabled = false;}
  };
}
const form = (id,fn) => el(id).onsubmit = handle(fn);
form("login", async () => {
  await api("/login",value("pin")); el("pin").value = "";
  await load();
});
el("logout").onclick = handle(async () => {await api("/logout","");location.reload();});
async function load() {
  assets = await api("/library");
  session(true);
  for (const field of ["music","footage"]) {
    el(field).replaceChildren(...assets.filter(a => a.role === field)
      .map(a => new Option((a.label || field)+" · "+a.id.slice(0,6)+" · "+(a.duration/1000).toFixed(2)+" s",a.id)));
  }
  await historyForTrack();
  say(assets.length ? "Private library ready." : "Import approved music and footage to begin.");
}
form("upload", async () => {
  const f = el("file").files[0];
  if (f.size > 512*1024*1024) throw Error("Choose a file up to 512 MiB.");
  say("Verifying original…");
  const hash = await crypto.subtle.digest("SHA-256",await f.arrayBuffer());
  const sha256 = Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,"0")).join("");
  const metadata = {sha256,size:f.size,role:value("role"),attribution:value("credit"),
    evidence:value("evidence"),approved:el("approved").checked};
  let state = await api("/uploads",JSON.stringify(metadata));
  const url = "/uploads/"+state.id;
  while (state.offset < f.size) {
    say("Uploading "+Math.round(state.offset*100/f.size)+"%");
    state = await api(url+"?offset="+state.offset,f.slice(state.offset,state.offset+1048576),"PUT");
  }
  say("Checking streams…");
  await api(url,""); el("upload").reset(); await load();
  say(metadata.approved ? "Verified and added to the library." : "Saved without edit clearance.");
});
function paint() {
  const canvas = document.querySelector("canvas"), ctx = canvas.getContext("2d");
  ctx.clearRect(0,0,canvas.width,canvas.height);
  const peak = Math.max(.001,...wave);
  const bins = wave.length ? wave : Array(180).fill(0);
  bins.forEach((energy,i)=>{
    const x = i/bins.length, ms = x*el("right").max, h = 3+100*energy/peak;
    ctx.fillStyle = ms>=number("start") && ms<number("end") ? "#efbc88" : "#526467";
    ctx.fillRect(x*920,55-h/2,Math.max(1,920/bins.length-1),h);
  });
}
function trim(a,b) {
  el("start").value=el("left").value=a;
  el("end").value=el("right").value=b;
  paint();
}
el("mode").onchange=()=>el("duration").disabled=value("mode")!=="exact";
for (const id of ["left","right","start","end"]) el(id).oninput=()=>{
  el("mode").value="trim";el("mode").onchange();
  trim(number(id==="left"?"left":"start"),number(id==="right"?"right":"end"));
};
form("audition",async ()=>{
  const music=value("music"), options={music};
  if(value("mode")==="exact")options.duration=Math.round(number("duration")*1000);
  if(value("mode")==="trim")Object.assign(options,{start:number("start"),end:number("end")});
  say("Analyzing music…");
  const response=await api("/auditions",JSON.stringify(options));
  if(value("music")!==music)return;
  wave=response.wave;
  function choose(row) {
    trim(row.start,row.end);audio.src="/listen/"+row.audition;audio.hidden=false;
    say((response.weak?"Weak onset evidence. ":"")+row.entrance+" · peak at "+row.peak_ms+" ms · "+row.ending);
  }
  el("choices").replaceChildren(...response.candidates.map(row=>{
    const b=document.createElement("button"); b.type="button";
    b.textContent=(row.start/1000).toFixed(2)+" – "+(row.end/1000).toFixed(2)+" s";
    b.onclick=()=>choose(row);return b;
  }));
  choose(response.candidates[0]);
});
async function historyForTrack() {
  wave=[];audio.pause();audio.hidden=true;el("choices").replaceChildren();
  const id=value("music"), length=assets.find(a=>a.id===id)?.duration || 1000;
  el("left").max=el("right").max=length;
  trim(0,Math.min(18000,length));
  const rows=id?await api("/drafts/"+id):[];
  if(value("music")!==id)return;
  versions=rows;
  el("versions").replaceChildren(...rows.map((r,i)=>new Option("Draft "+(rows.length-i)+" · "+r.revision.slice(0,8),i)));
  el("count").textContent=rows.length+" SAVED";
  show(0,false);
}
el("music").onchange=handle(historyForTrack);
function show(i,compare) {
  const row=versions[i];
  el("empty").hidden=!!row;video.hidden=el("download").hidden=!row;
  el("feedback").textContent=row?.note || "";
  el("compare").disabled=versions.length<2;
  if(!row){video.removeAttribute("src");video.load();el("edit").reset();return;}
  const cue=compare ? versions[selected].start/1000 + video.currentTime : row.start/1000;
  if(compare && (cue*1000<row.start || cue*1000>=row.end))throw Error("No shared cue at this position.");
  const playing=compare && !video.paused;
  selected=i;el("versions").value=i;
  const path="/watch/"+row.music+"/"+row.revision;
  video.onloadedmetadata=()=>{video.currentTime=cue-row.start/1000;if(playing)video.play();};
  video.src=path;el("download").href=path+"?download";
  for(const key of ["footage","source","font","size","note"])el(key).value=row[key];
  el("y").value=row.y*100;
  el("lines").value=row.lines.map(l=>[l.start,l.end,l.text].join(" | ")).join("\n");
  trim(row.start,row.end);
}
el("versions").onchange=()=>show(number("versions"),false);
el("compare").onclick=handle(()=>show(selected===0?1:0,true));
form("edit",async ()=>{
  const lines=value("lines").split("\n").filter(l=>l.trim()).map(l=>{
    const [a,b,...words]=l.split("|");
    if(!words.length)throw Error("Each line needs start | end | text.");
    return {start:Number(a),end:Number(b),text:words.join("|").trim()};
  });
  const data={parent:versions[0]?.revision || null,music:value("music"),footage:value("footage"),
    start:number("start"),end:number("end"),source:number("source"),lines,font:value("font"),
    size:number("size"),y:number("y")/100,note:value("note")};
  if(!data.music || !data.footage)throw Error("Select approved music and a shot.");
  say("Rendering and checking the draft…");
  await api("/drafts",JSON.stringify(data)); await historyForTrack();say("Draft saved privately.");
});
form("reference",async ()=>{
  const rows=await api("/references/"+encodeURIComponent(value("song")));
  el("links").replaceChildren(...rows.map(row=>{
    const a=document.createElement("a");a.href=row.url;a.textContent=row.note || row.url;
    a.target="_blank";a.rel="noreferrer";return a;
  }));
  say(rows.length+" saved references. Reference only.");
});
load().catch(()=>session(false));

const selectedAudio=()=>JSON.stringify({music:value("music"),start:number("start"),end:number("end")});
let suggestedAudio;
el("suggest").onclick=handle(async()=>{
  const selected=selectedAudio();
  el("accept").hidden=true;
  el("proposal").textContent="";
  say("Estimating word timing locally…");
  try {
    const result=await api("/suggest",selected);
    suggestedAudio=selected;
    el("proposal").textContent=result.lines.map(l=>[l.start,l.end,l.text.replaceAll("\n"," ")].join(" | ")).join("\n");
    el("accept").hidden=false;
    say("Unverified "+result.language+" draft. Check words and timing before rendering.");
  } catch {
    say("No timing proposal. Check the local speech model and a selection up to 90 s, or enter lyrics manually.");
  }
});
el("accept").onclick=handle(()=>{
  if(selectedAudio()!==suggestedAudio)throw Error("The selection changed. Generate suggestions again.");
  if(value("lines").trim())throw Error("Existing lyrics kept. Copy individual changes manually.");
  el("lines").value=el("proposal").textContent;
  el("lines").focus();
});

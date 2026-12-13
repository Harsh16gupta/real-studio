"use strict";
const el = id => document.getElementById(id);
const video = document.querySelector("video"), audio = document.querySelector("audio");
const say = text => el("status").textContent = text;
let versions = [], selected = 0, wave = [], assets = [];
const value = id => el(id).value;
const number = id => Number(value(id));
async function api(path, body, method = body === undefined ? "GET" : "POST", invalid) {
  const response = await fetch(path, {method, body, headers: {"X-Studio":"1"}});
  if (!response.ok) {
    if (response.status === 401) session(false);
    const messages = {400:invalid,401:"Enter the current terminal code.",409:"Revision or upload conflict. Refresh before continuing.",
      422:"Checksum mismatch. Select the original file again.",507:"Not enough disk space."};
    throw Error(messages[response.status] || "Check the file, font and timing. Both tracks must cover the edit.");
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
    finally {if (button) button.disabled = false; updateControls();}
  };
}
const form = (id,fn) => el(id).onsubmit = handle(fn);
form("login", async () => {
  await api("/login",value("pin")); el("pin").value = "";
  await load();
});
el("logout").onclick = handle(async () => {await api("/logout","");location.reload();});
const durationOf = field => assets.find(a=>a.id===value(field))?.duration || 0;
const seconds = ms => Number((ms/1000).toFixed(3))+" s";
const renderButton = document.querySelector("#edit .primary");
let rendering = false;
function updateControls() {
  const song = value("music"), clip = value("footage");
  el("generate").hidden = el("audition").hidden = el("edit").hidden = !song;
  el("guide").textContent = !song ? "Add a song to choose a section and listen to it."
    : !clip ? "Generate from the song alone. Add a video for manual editing." : "";
  el("guide").hidden = !!(song && clip);
  const remaining = durationOf("footage") - number("source");
  const length = number("end") - number("start");
  let issue = "";
  if (song && (length <= 0 || number("start") < 0 || number("end") > durationOf("music")))
    issue = "Choose a section inside the song with the end after the start.";
  else if (clip && remaining <= 0) issue = "Move the video start inside the clip.";
  else if (clip && length > remaining)
    issue = "Trim the song selection to "+seconds(remaining)+" or choose a longer video.";
  el("window").textContent = seconds(number("start"))+" – "+seconds(number("end"));
  el("timing").textContent = issue;
  el("timing").hidden = !issue;
  renderButton.disabled = rendering || !song || !clip || !!issue;
}
function automaticLength() {
  const remaining = durationOf("footage") - number("source");
  return Math.min(18000, durationOf("music"), remaining > 0 ? remaining : Infinity);
}
function changeClip() {
  el("source").value = 0;
  if (value("music") && !versions.length && audio.hidden && value("mode")==="auto")
    trim(0,automaticLength());
  updateControls();
}
el("footage").onchange = changeClip;
el("source").oninput = updateControls;

async function load(added) {
  assets = await api("/library");
  const song = value("music");
  for (const field of ["music","footage"]) {
    const list = assets.filter(a => a.role === field);
    const chosen = list.find(a => a.id === added) || list.find(a => a.id === value(field));
    const kind = field==="music" ? "Song" : "Clip";
    el(field).replaceChildren(...list.map((a,i) =>
      new Option((a.label || kind+" "+(list.length-i))+" · "+seconds(a.duration),a.id)));
    if (chosen) el(field).value = chosen.id;
    el(field).parentElement.hidden = !list.length;
  }
  if (added && !assets.some(a=>a.id===added)) throw Error("Upload saved. Restart the studio to refresh your library.");
  if (!added || song !== value("music")) await historyForTrack();
  else if (added === value("footage")) changeClip();
  updateControls();
  session(true);
  say("");
}
const addButtons = document.querySelectorAll(".add");
for (const button of addButtons) button.onclick = () => {
  const file = el("file");
  file.dataset.role = button.dataset.role;
  file.accept = {music:"audio/*,video/*",footage:"video/*",reference:"audio/*,video/*"}[button.dataset.role];
  file.value = "";
  file.click();
};
el("file").onchange = handle(async () => {
  const file = el("file"), f = file.files[0];
  if (!f) return;
  for (const button of addButtons) button.disabled = true;
  try {await upload(f,file.dataset.role);}
  finally {for (const button of addButtons) button.disabled = false;}
});
async function upload(f,role) {
  if (!f.size || f.size > 512*1024*1024) throw Error("Choose a nonempty file up to 512 MiB.");
  say("Verifying original…");
  const hash = await crypto.subtle.digest("SHA-256",await f.arrayBuffer());
  const sha256 = Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,"0")).join("");
  const label = Array.from(f.name.replace(/\.[^.]+$/, "").replace(/[\\/\x00-\x1f]/g," ").trim()).slice(0,200).join("");
  const metadata = {sha256,size:f.size,role,label};
  let state = await api("/uploads",JSON.stringify(metadata));
  const url = "/uploads/"+state.id;
  while (state.offset < f.size) {
    say("Uploading "+Math.round(state.offset*100/f.size)+"%");
    state = await api(url+"?offset="+state.offset,f.slice(state.offset,state.offset+1048576),"PUT");
  }
  say("Checking streams…");
  const expected = {music:"a song with an audio track",footage:"a playable video clip",reference:"playable audio or video"};
  const receipt = await api(url,"","POST","Couldn’t open this file. Choose "+expected[role]+".");
  if (role==="reference") {say("Reference saved separately.");return;}
  await load(receipt.asset);
  say(role==="music" ? "Song selected." : "Video selected.");
}
function paint() {
  const canvas = document.querySelector("canvas"), ctx = canvas.getContext("2d");
  canvas.hidden = !wave.length;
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
  paint();updateControls();
}
el("mode").onchange=()=>{
  el("hookMode").value=value("mode")==="auto"?"auto":"trim";
  const exact = value("mode")==="exact";
  el("duration").disabled = el("duration").parentElement.hidden = !exact;
  el("window").hidden = exact;
  el("timeline").hidden = value("mode")!=="trim";
  if(exact) {
    el("duration").value = automaticLength()/1000;
    el("duration").oninput();
  }
};
el("duration").oninput=()=>{
  audio.pause();audio.hidden=true;el("choices").replaceChildren();
  const length=Math.round(number("duration")*1000);
  const start=Math.max(0,Math.min(number("start"),durationOf("music")-length));
  trim(start,start+length);
};
for (const id of ["left","right","start","end"]) el(id).oninput=()=>{
  el("mode").value="trim";el("mode").onchange();
  audio.pause();audio.hidden=true;el("choices").replaceChildren();
  trim(number(id==="left"?"left":"start"),number(id==="right"?"right":"end"));
};
form("audition",async ()=>{
  const music=value("music"), options={music};
  if(value("mode")==="auto")options.duration=automaticLength();
  if(value("mode")==="exact") {
    options.duration=Math.round(number("duration")*1000);
    if(!options.duration || options.duration>durationOf("music"))
      throw Error("Choose a duration up to "+seconds(durationOf("music"))+".");
  }
  if(value("mode")==="trim")Object.assign(options,{start:number("start"),end:number("end")});
  say("Analyzing music…");
  const response=await api("/auditions",JSON.stringify(options));
  if(value("music")!==music)return;
  wave=response.wave;
  function choose(row) {
    trim(row.start,row.end);audio.src="/listen/"+row.audition;audio.hidden=false;
    say("Selected "+seconds(row.start)+" – "+seconds(row.end)+".");
    audio.play().catch(()=>say("Press play to hear your selection."));
  }
  el("choices").replaceChildren(...(response.candidates.length>1 ? response.candidates : []).map(row=>{
    const b=document.createElement("button"); b.type="button";
    b.textContent=(row.start/1000).toFixed(2)+" – "+(row.end/1000).toFixed(2)+" s";
    b.onclick=()=>{el("hookMode").value="trim";choose(row);};return b;
  }));
  choose(response.candidates[0]);
});
async function historyForTrack() {
  el("takes").hidden=true; activeTake=null;
  wave=[];audio.pause();audio.hidden=true;el("choices").replaceChildren();
  const id=value("music"), length=assets.find(a=>a.id===id)?.duration || 1000;
  el("left").max=el("right").max=length;
  el("proposal").textContent="";el("accept").hidden=true;
  el("mode").value="auto";el("mode").onchange();
  const rows=id?await api("/drafts/"+id):[];
  if(value("music")!==id)return;
  versions=rows;
  el("versions").replaceChildren(...rows.map((r,i)=>new Option("Draft "+(rows.length-i),i)));
  el("count").textContent=rows.length+" SAVED";
  show(0,false);
  if(id) await loadTakes(id);
}
el("music").onchange=handle(historyForTrack);
function show(i,compare) {
  activeTake=null; el("manual").hidden=true;
  const row=versions[i];
  el("review").hidden=!row;el("empty").hidden=!!row;video.hidden=el("download").hidden=!row;
  el("feedback").textContent=row?.note || "";
  el("compare").disabled=versions.length<2;
  if(!row){video.removeAttribute("src");video.load();el("edit").reset();trim(0,automaticLength());return;}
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
  if(rendering || !data.music || !data.footage || !el("timing").hidden)return;
  say("Rendering and checking the draft…");
  rendering=true;
  try {
    await api("/drafts",JSON.stringify(data));
    if (value("music")===data.music) await historyForTrack();
    say("Draft saved privately.");
  } finally {rendering=false;}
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

let takeList=[], activeTake=null;
async function loadTakes(music) {
  const saved=await api("/collections/"+music);
  if (music!==value("music")) return;
  takeList=saved.flatMap(row=>row.variations.map(name=>({
    ...row,name,path:"/collections/"+music+"/"+row.collection+"/"+name
  })));
  el("takes").hidden=!takeList.length;
  el("take").replaceChildren(...takeList.map(t=>new Option(
    (t.name==="eclipse"?"Typography":"Landscape")+" · "+t.start.toFixed(2)+"–"+t.end.toFixed(2)+" s · "+t.collection.slice(0,5)
  )));
  if (takeList.length) selectTake();
}
function selectTake() {
  const take=takeList[el("take").selectedIndex];
  el("getTake").href=take.path+"?download";
  el("takeNote").textContent=take.variations.length===1 ?
    "Type only. No matching approved take. Review sound and text." :
    "Two interpretations share one hook. Check sound and legibility.";
}
function playTake() {
  const take=takeList[el("take").selectedIndex];
  const cue=activeTake ? video.currentTime+activeTake.start-take.start : 0;
  const playing=activeTake && !video.paused;
  activeTake=take;
  audio.pause();
  el("manual").hidden=!versions.length;
  el("review").hidden=el("empty").hidden=true;
  video.hidden=false;
  video.onloadedmetadata=()=>{
    if (activeTake!==take) return;
    video.currentTime=cue>=0 && cue<video.duration ? cue : 0;
    if (playing) video.play();
  };
  video.src=take.path;
}
el("playTake").onclick=playTake;
el("take").onchange=()=>{selectTake();playTake();};
el("manual").onclick=()=>show(selected,false);
form("generate",async ()=>{
  const music=value("music"), data={music,token:crypto.randomUUID()};
  if (value("hookMode")==="trim") Object.assign(data,{start:number("start"),end:number("end")});
  say("Finding the phrase and checking private drafts…");
  await api("/collections",JSON.stringify(data),"POST",
    "No usable phrase. Choose Manual trim, then lock a range of 1–60 seconds.");
  await loadTakes(music);
  if (value("music")!==music) return;
  activeTake=null;
  playTake();
  say("Private drafts ready. Sample copy is not a transcription.");
});

import { useEffect, useState } from "react";
import { MemoryComparison, mib, type Memory } from "./BuildMemory";
import { feature } from "../api";
import { DocSchema, type Doc } from "../items";
import { t, type StringKey } from "../i18n";
import type { Lang } from "../types";

type Revision={id:string;time:string;nodes:number;seed:number;size:number;output:StringKey;items:number};
type Report={memory?:Memory;id:string;time:string;seconds:number;stage:string;status:string;file?:string;error?:string;
  profile?:{elapsed_ms:number;retained_bytes:number;evaluated:number};mesh?:{max_error_m:number}};
type Job={memory?:Memory;id:string;size:number;output:StringKey;time:string};
type HistoryData={queue:Job[];versions:Revision[];builds:Report[]};

export function History({lang,file,doc,restore,epoch,enqueue}:{
  lang:Lang;file?:string;doc:Doc;enqueue:()=>Promise<void>;restore:(snapshot:Doc)=>void;epoch:number;
}){
  const T=(k:StringKey)=>t(lang,k);
  const [data,setData]=useState<HistoryData>();
  const [snapshot,setSnapshot]=useState<Doc>();
  const [id,select]=useState("");
  const [error,fail]=useState("");
  const [running,setRunning]=useState("");
  const [reports,toggle]=useState(false);
  const [refresh,bump]=useState(0);
  useEffect(()=>{
    if(!file)return;
    let alive=true;
    fail("");
    feature<HistoryData>("project_history",{project:file}).then(result=>{if(alive)setData(result);})
      .catch(e=>{if(alive)fail(e.message);});
    return ()=>{alive=false;};
  },[file,epoch,refresh]);
  useEffect(()=>{
    setSnapshot(undefined);
    if(!id||!file)return;
    let alive=true;
    fail("");
    feature<{document:Doc}>("read_revision",{project:file,revision:id}).then(result=>{
      if(alive)setSnapshot(DocSchema.parse(result.document));
    }).catch(e=>{if(alive)fail(e.message);});
    return ()=>{alive=false;};
  },[id,file]);
  async function process(action:"cancel"|"run"|"add",jobs:Job[]=[]){
    fail("");setRunning(action);
    try {
      if(action==="add")await enqueue();
      for(const job of jobs){
        setRunning(job.id);
        await feature("process_build",{project:file,job:job.id,action});
        bump(v=>v+1);
      }
    }catch(e){fail((e as Error).message);}
    finally{setRunning("");bump(v=>v+1);}
  }
  const date=(v:string)=>new Date(v).toLocaleString(lang==="pt"?"pt-BR":"en-US");
  const before=doc.graph?.nodes??[],after=snapshot?.graph?.nodes??[];
  const changed=Array.from({length:Math.max(before.length,after.length)},(_,i)=>i)
    .filter(i=>JSON.stringify(before[i])!==JSON.stringify(after[i]));
  if(!file)return <div className="yl-history">{T("saveHistoryYL")}</div>;
  return <div className="yl-history">
    <div className="yl-tabs">
      <button data-versions aria-pressed={!reports} onClick={()=>toggle(false)}>{T("versionsYL")}</button>
      <button data-reports aria-pressed={reports} onClick={()=>toggle(true)}>{T("reportsYL")}</button>
      <button title={T("refreshHistoryYL")} onClick={()=>bump(v=>v+1)}>↻</button>
    </div>
    {reports&&data&&<section className="yl-queue">
      <b>{T("queueYL")} · {data.queue.length}</b>
      <button data-enqueue disabled={!!running} onClick={()=>void process("add")}>{T("enqueueYL")}</button>
      {data.queue.map((job,i)=><div key={job.id} data-job={job.id}>
        <span>{running===job.id?"…":i+1} · {T(job.output)} · {job.size}²{job.memory&&<small> · ≈ {mib(job.memory.estimated_peak_bytes)}</small>}</span>
        <button data-cancel-job disabled={!!running} title={T("cancel")} onClick={()=>void process("cancel",[job])}>×</button>
      </div>)}
      {!!data.queue.length&&<button data-run-jobs className="primary" disabled={!!running} onClick={()=>void process("run",data.queue)}>
        {T("runJobsYL")}</button>}
    </section>}
    {error&&<div role="alert">{error}</div>}
    {!data&&!error&&"…"}
    {data && !(reports?data.builds:data.versions).length && <p>{T(reports?"noBuildsYL":"noVersionsYL")}</p>}
    {reports?data?.builds.map(r=><section data-build={r.status} key={r.id}>
      <b>{r.status==="ok"?T("exported"):T("buildFailedYL")}</b>
      <small>{date(r.time)} · {r.seconds.toFixed(3)} s</small>
      {r.error&&<div role="alert">{r.stage} · {r.error}</div>}
      {r.memory&&<MemoryComparison memory={r.memory} lang={lang}/>}
      {r.profile&&<small>{T("retainedYL")} · {mib(r.profile.retained_bytes)} · {r.profile.evaluated} nodes</small>}
      {r.mesh&&<span>Δ {r.mesh.max_error_m.toFixed(3)} m</span>}
      <a download={r.id+".json"} href={"data:application/json;charset=utf-8,"+encodeURIComponent(JSON.stringify(r,null,2))}>
        {T("reportYL")} · JSON</a>
    </section>):data?.versions.map(r=><section key={r.id}>
      <button data-revision={r.id} aria-pressed={id===r.id} onClick={()=>select(r.id)}>{date(r.time)}</button>
      <small>{T(r.output)} · {r.nodes} nodes · {r.size}²</small>
      <span>{T("seed")} {doc.terrain?.seed??42} → {r.seed}</span>
      {snapshot&&id===r.id&&<>
        <b>{T("diffYL")} · {changed.length}</b>
        {changed.map(i=><small key={i}>#{i+1} {before[i]?T(before[i].op):"—"} → {after[i]?T(after[i].op):"—"}</small>)}
        <small>{T("restoreHintYL")}</small>
        <button data-restore className="primary" onClick={()=>restore(snapshot)}>{T("restoreVersionYL")}</button>
      </>}
    </section>)}
  </div>;
}

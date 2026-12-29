import { useEffect, useState } from "react";
import { feature } from "../api";
import { defaults, type TerrainGraph } from "../items";
import { t } from "../i18n";
import type { Lang } from "../types";
import { clock } from "./Checklist";
import type { View } from "./TerrainPanels";

export type Memory = {
  estimated_peak_bytes:number;
  measured_peak_bytes?:number | null;
  active_nodes:number;
  retained_bytes:number;
  tile_resolution:number;
  size:number;
  side:number;
  zip_bytes?:number;
  unity_bytes?:number;
  unity_seconds?:number;
};

export const mib=(value:number)=> (value/1048576).toFixed(1)+" MiB";

const disk=(value:number)=>value>=1e9?(value/1e9).toFixed(1)+" GB":Math.round(value/1e6)+" MB";

export function MemoryComparison({memory,lang}:{memory:Memory;lang:Lang}){
  const estimate=memory.estimated_peak_bytes;
  const measured=memory.measured_peak_bytes;
  const largest=Math.max(1,estimate,measured??0);
  return <div className="yl-memory" data-memory={measured?"measured":"estimate"}>
    <div>{t(lang,"costHintYL")}<b>{mib(estimate)}</b></div>
    {measured ? <>
      <i><em style={{width:100*estimate/largest+"%"}}/></i>
      <div>{t(lang,"measuredYL")}<b>{mib(measured)}</b></div>
      <i><em style={{width:100*measured/largest+"%"}}/></i>
    </> : <>
      {!!memory.zip_bytes&&<div data-disk-zip>{t(lang,"diskZip")} <b>{disk(memory.zip_bytes)}</b></div>}
      {!!memory.unity_bytes&&<div data-disk-unity>{t(lang,"diskUnity")} <b>{disk(memory.unity_bytes)}</b></div>}
      {!!memory.unity_seconds&&<div data-time-unity>{t(lang,"timeUnity")} <b>≈ {clock(memory.unity_seconds)}</b></div>}
      <small>{memory.size}² → {memory.side}² · {memory.active_nodes} nodes{memory.tile_resolution>0&&<> · {memory.tile_resolution}² / tile</>}</small></>}
  </div>;
}

export function BuildMemory({graph,settings,view,lang}:{
  graph:TerrainGraph;settings:typeof defaults;view:View;lang:Lang;
}){
  const [memory,setMemory]=useState<Memory>();
  const [error,setError]=useState("");
  const {seed,size,roughness,relief,erosion}=settings;
  const request=JSON.stringify({graph,seed,size,roughness,relief,erosion,
    tile_resolution:view.tiles?view.tileResolution??0:0,tiles:view.tiles??0,target:view.target??"generic",profile:view.draft?"draft":"full",
    extent:[view.left/100,view.top/100,view.side/100],tolerance:view.tolerance??0,formats:view.formats??[]});
  useEffect(()=>{
    let live=true;
    setMemory(undefined);setError("");
    const timer=setTimeout(()=>{
      feature<Memory>("estimate_build",JSON.parse(request)).then(v=>{if(live)setMemory(v);})
        .catch(e=>{if(live)setError(e.message);});
    },240);
    return ()=>{live=false;clearTimeout(timer);};
  },[request]);
  return <div className="yl-estimate">
    {memory?<MemoryComparison memory={memory} lang={lang}/>:<small>{error||"…"}</small>}
  </div>;
}

import { useEffect, useRef, useState } from "react";
import { Blocks, Download, Trash2, Plus, Upload } from "lucide-react";
import { feature } from "../api";
import { t, type StringKey } from "../i18n";
import { catalog, type Op, type TerrainGraph } from "../items";
import { channel, color } from "../terrainGraph";
import type { GraphProps } from "./Graph";
import sample from "../fjord.extension.json";

type Control={label:string;min:number;max:number;default:number};
type Panel={id:string;name:string;inputs:Record<string,string>;controls:Record<string,Control>;count:number;kind:string};
type Installed={manifest:unknown;enabled:boolean;panel:Panel};
const storage="ymirland.extensions.v1";
const inspect=(manifest:unknown)=>feature<Panel>("expand_extension",{manifest});

function Controls({item,graph,change,lang}:{item:Installed}&GraphProps){
  const {panel,manifest}=item;
  const T=(key:StringKey)=>t(lang,key);
  const [values,setValues]=useState<Record<string,number>>({});
  const [inputs,setInputs]=useState<Record<string,number>>({});
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState("");
  const current=useRef(graph);
  current.current=graph;
  const alive=useRef(false);
  useEffect(()=>{alive.current=true;return ()=>{alive.current=false;};},[]);
  const bindings:Record<string,number>={};
  const room=graph.nodes.length+panel.count<=64;
  const selectors=Object.entries(panel.inputs).map(([key,kind])=>{
    const choices=graph.nodes.flatMap((node,i)=>catalog[node.op].out===kind?[i]:[]);
    const index=choices.includes(inputs[key])?inputs[key]:choices.includes(graph.output)?graph.output:choices.at(-1)??-1;
    bindings[key]=index;
    return <label key={key}><b style={{color:color(kind)}}>{key} · {T(channel(kind))}</b>
      <select data-binding={key} value={index} onChange={e=>setInputs({...inputs,[key]:+e.target.value})}>
        {!choices.length&&<option value={-1}>—</option>}
        {choices.map(i=><option key={i} value={i}>#{i+1} {graph.nodes[i].label||T(graph.nodes[i].op)}</option>)}
      </select></label>;
  });
  async function apply(){
    setBusy(true);setError("");
    try {
      const result=await feature<{graph:TerrainGraph}>("expand_extension",{manifest,graph,bindings,values});
      if(!alive.current)return;
      if(current.current!==graph && JSON.stringify(current.current)!==JSON.stringify(graph))throw Error(T("changedGraphYL"));
      change(result.graph);
    }catch(e){if(alive.current)setError((e as Error).message);}
    finally{if(alive.current)setBusy(false);}
  }
  return <>
    {selectors}
    {Object.entries(panel.controls).map(([key,c])=>{
      const value=values[key]??c.default;
      const [number,op]=c.label.split(" ");
      const generated=/^\d+ [a-zA-Z0-9]+$/.test(c.label)&&Object.hasOwn(catalog,op);
      const label=panel.id==="fjord-strata"?
        ({terraces:T("terraces"),altitude:T("altitudeYL"),color:T("swatchYL")} as Record<string,string>)[key]??c.label:
        generated?"#"+number+" · "+T(op as Op):c.label;
      return <label key={key}><b>{label}<output>{value}</output></b>
        <input data-control={key} type="range" min={c.min} max={c.max} value={value}
          onChange={e=>setValues({...values,[key]:+e.target.value})}/></label>;
    })}
    {!room&&<small role="alert">{T("limitExtensionYL")}</small>}
    {error&&<small role="alert">{error}</small>}
    <button data-expand className="yl-insert" disabled={busy||!room||Object.values(bindings).includes(-1)}
      onClick={()=>void apply()}><Plus size={14}/>{T("insertExtensionYL")} · {panel.count}</button>
  </>;
}

export function Extensions(props:GraphProps){
  const T=(key:StringKey)=>t(props.lang,key);
  const [items,setItems]=useState<Installed[]>([]);
  const [busy,setBusy]=useState(true);
  const [error,setError]=useState("");
  const [name,setName]=useState("");
  const input=useRef<HTMLInputElement>(null);
  useEffect(()=>{
    let live=true;
    async function load(){
      const list=JSON.parse(localStorage.getItem(storage)??"[]");
      if(!Array.isArray(list)||list.length>16)throw Error(T("invalidExtensionYL"));
      const valid:Installed[]=[];
      for(const item of list){
        try{
          const panel=await inspect(item.manifest);
          if(!live)return;
          valid.push({manifest:item.manifest,panel,enabled:item.enabled===true});
        }catch(e){if(live)setError((e as Error).message);}
      }
      if(live)setItems(valid);
    }
    load().catch(e=>{if(live)setError(e.message);}).finally(()=>{if(live)setBusy(false);});
    return ()=>{live=false;};
  },[]);
  function save(next:Installed[]){
    try{
      localStorage.setItem(storage,JSON.stringify(next.map(({enabled,manifest})=>({enabled,manifest}))));
      setItems(next);setError("");
    }catch{setError(T("storageExtensionYL"));}
  }
  async function install(file?:File,create=false){
    setBusy(true);setError("");
    try{
      if(file&&file.size>65536)throw Error(T("invalidExtensionYL"));
      const manifest=create?(await feature<{manifest:unknown}>("create_extension",{graph:props.graph,name:name.trim()})).manifest:
        file?JSON.parse(await file.text()):sample;
      const panel=await inspect(manifest);
      if(items.some(item=>item.panel.id===panel.id))throw Error(T("duplicateExtensionYL"));
      save([...items,{manifest,panel,enabled:true}]);
    }catch(e){setError((e as Error).message);}
    finally{setBusy(false);}
  }
  const full=busy||items.length>=16;
  return <details className="yl-extensions">
    <summary data-extensions><Blocks size={14}/>{T("extensionsYL")}<span>{items.length} / 16</span></summary>
    <input hidden type="file" ref={input} accept=".json" data-extension-file onChange={e=>{
      const f=e.target.files?.[0];e.target.value="";if(f)void install(f);
    }}/>
    <div className="yl-presets">
      <button disabled={full} onClick={()=>input.current?.click()}><Upload size={13}/>{T("loadExtensionYL")}</button>
      {!items.some(i=>i.panel.id===sample.id)&&<button disabled={full} data-example onClick={()=>void install()}>{T("sampleExtensionYL")}</button>}
    </div>
    <details className="yl-create">
      <summary data-author>{T("authorExtensionYL")}</summary>
      <small>{T("authorHintYL")} · #{props.graph.output+1}</small>
      <input data-author-name type="text" maxLength={48} placeholder={T("extensionNameYL")}
        value={name} onChange={e=>setName(e.target.value)}/>
      <button data-capture disabled={!name.trim()||full} onClick={()=>void install(undefined,true)}>
        <Plus size={13}/>{T("captureExtensionYL")}</button>
    </details>
    {error&&<small role="alert">{error}</small>}
    {items.map(item=><section key={item.panel.id}>
      <div><strong>{item.panel.name}</strong>
        <a title={T("downloadExtensionYL")} download={item.panel.id+".extension.json"}
          href={"data:application/json;charset=utf-8,"+encodeURIComponent(JSON.stringify(item.manifest))}>
          <Download size={14}/></a>
        <button disabled={busy} data-unload title={T("removeExtensionYL")} onClick={()=>save(items.filter(i=>i!==item))}>
          <Trash2 size={14}/></button>
      </div>
      <label className="yl-enable"><input type="checkbox" data-enable checked={item.enabled} disabled={busy}
        onChange={()=>save(items.map(i=>i===item?{...i,enabled:!i.enabled}:i))}/>
        {T("panelExtensionYL")} · {T(channel(item.panel.kind))}</label>
      {item.enabled&&<Controls {...props} item={item}/>}
    </section>)}
    <small>{T("extensionHintYL")}</small>
  </details>;
}

import {useRef,useState} from "react";
import {Download,Layers,Trash2} from "lucide-react";
import {feature} from "../api";
import {DocSchema,defaults,type TerrainGraph} from "../items";
import {t,type StringKey} from "../i18n";
import type {GraphProps} from "./Graph";

export type TerrainPreset={graph:TerrainGraph;terrain:typeof defaults;name:string};
export type PresetProps={terrain:typeof defaults;applyPreset:(preset:TerrainPreset)=>void};
type Collection={format:string;revision:string;presets:TerrainPreset[]};

export function Presets({graph,terrain,lang,applyPreset}:GraphProps & PresetProps){
  const T=(key:StringKey)=>t(lang,key);
  const [lib,setLibrary]=useState<Collection>();
  const [name,rename]=useState("");
  const [query,search]=useState("");
  const [busy,lock]=useState(false);
  const [error,report]=useState("");
  const [remove,ask]=useState("");
  const input=useRef<HTMLInputElement>(null);
  async function run(action:string,args:Record<string,unknown>={},file?:File){
    lock(true);report("");ask("");
    try{
      if(file){
        if(file.size>24*1024*1024)throw Error(T("librarySizeYL"));
        args.collection=JSON.parse(await file.text());
      }
      const collection=args.collection as Collection|undefined;
      if(collection){
        for(const preset of collection.presets){
          if(!DocSchema.safeParse({...preset,items:[]}).success)throw Error(T("badLibraryYL"));
        }
      }
      const data=await feature<Collection>(action,args);
      setLibrary(data);
      if(action==="import_presets"&&!file)rename("");
      if(action==="import_presets")search("");
    }catch(e){report(e instanceof SyntaxError?T("badLibraryYL"):String(e));}
    finally{lock(false);}
  }
  const load=()=>run("terrain_library");
  function download(){
    const link=document.createElement("a");
    link.download="YmirLand.library.json";
    link.href=URL.createObjectURL(new Blob([JSON.stringify(lib)],{type:"application/json"}));
    link.click();setTimeout(()=>URL.revokeObjectURL(link.href),10000);
  }
  return <details className="yl-extensions" onToggle={e=>{if(e.currentTarget.open&&!lib&&!busy)void load();}}>
    <summary data-presets><Layers size={14}/>{T("collectionsYL")}<span>{lib?.presets.length??"…"}/32</span></summary>
    <input data-library-file hidden ref={input} type="file" accept=".json" onChange={e=>{
      const file=e.target.files?.[0];e.target.value="";
      if(file)void run("import_presets",{revision:lib?.revision},file);
    }}/>
    <section className="yl-create">
      <input data-preset-name value={name} placeholder={T("presetNameYL")} maxLength={64} onChange={e=>rename(e.target.value)}/>
      <button data-store-preset disabled={!name.trim()||busy||!lib||lib.presets.length>=32} onClick={()=>
        run("import_presets",{revision:lib?.revision,collection:{format:lib?.format,presets:[{name:name.trim(),graph,terrain}]}})}>
        {T("storePresetYL")}</button>
      <div><button data-import-presets disabled={busy||!lib} onClick={()=>input.current?.click()}>{T("importPresetsYL")}</button>
        <button data-export-presets disabled={busy||!lib?.presets.length} onClick={download}><Download size={14}/> JSON</button>
        <button disabled={busy} onClick={load}>{T("reloadPresetsYL")}</button></div>
      {!!lib?.presets.length&&<input placeholder={T("searchPresetsYL")} value={query} onChange={e=>search(e.target.value)}/>}
    </section>
    {error&&<small role="alert">{error}</small>}
    {lib?.presets.filter(p=>p.name.toLowerCase().includes(query.toLowerCase())).map(p=>
      <section key={p.name} data-stored={p.name}>
        <div><strong>{p.name}</strong><button data-remove-preset disabled={busy} title={T("delete")} onClick={()=>ask(p.name)}><Trash2 size={14}/></button></div>
        <small>{p.terrain.size}² · {p.graph.nodes.length} nodes · {T("seed")} {p.terrain.seed}</small>
        {remove===p.name?<div><button data-confirm-remove disabled={busy} onClick={()=>run("remove_preset",{name:p.name,revision:lib.revision})}>{T("delete")}</button>
          <button onClick={()=>ask("")}>{T("cancel")}</button></div>:
          <button data-apply-preset className="yl-insert" disabled={busy} onClick={()=>applyPreset(structuredClone(p))}>{T("applyPresetYL")}</button>}
      </section>)}
    <small>{T("libraryHintYL")}</small>
  </details>;
}

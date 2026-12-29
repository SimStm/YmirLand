import { Presets,type PresetProps } from "./Presets";
import { Extensions } from "./Extensions";
import { BuildMemory } from "./BuildMemory";
import { feature } from "../api";
import { useRef, useState } from "react";
import { Search, ChevronDown, SlidersHorizontal, Mountain, Cable } from "lucide-react";
import { catalog, defaults, groundWidth, stackFilters, type Op, type TerrainGraph } from "../items";
import { setPrefs, usePrefs } from "../prefs";
import { Segmented } from "../ui";
import { Slider } from "./fields";
import { NodeSettings, Taps } from "./NodeSettings";
import { append, accepts, channel, color, keys, operations, type Block } from "../terrainGraph";
import { Glyph, HEIGHT_FILES, heightFile, loadHeights, loadImage, loadModel, type GraphProps } from "./Graph";
import { t, type StringKey } from "../i18n";
import templates from "../templates.json";

const polarOps:string[]=["glacierYL","floesYL","polarYL"];
const simulations: string[]=[...polarOps,"hydroYL", "floodYL", "depthYL", "sedimentYL", "pigmentYL", "talusYL", "iceYL", "snowDepthYL", "forestYL", "ecologyYL", "runoffYL", "streamYL"];
/** Shown among the simulations; their settings come from the core's list. */
const settled:string[]=["erodeYL","snowfieldYL","iceCutYL","rockfallYL","windSandYL","meanderYL","plantsYL"];
const amounts:Partial<Record<Op,StringKey>>={windSandYL:"amountSand",meanderYL:"amountWander",plantsYL:"amountPlants",rampYL:"amountRamp",layerYL:"amountLayer",rangeYL:"amountRange",landYL:"amountSpecks",landMaskYL:"amountFeather",tapYL:"amountTap",snowfieldYL:"amountSnow",cellsYL:"amountHeight",gradientYL:"amountHeight",jointsYL:"amountDepth",rockfallYL:"amountDebris",levelsYL:"amountLayer",mergeYL:"amountLayer"};
/** Display and export settings of this computer. The first line is how the 3D view looks (Display card). */
export const initialView={style:"real",bounce:100,valleyFog:0,fogTop:30,fogRays:70,eyeHeight:2,sky:"studio",exposure:100,sunPower:100,ambient:100,block:true,contour:0,fov:38,palette:"natural",maskColour:"grey",drape:true,flatHeight:"colour",
  cameraLod:false,lodPixels:3,fullLighting:true,skyOcclusion:75,tileResolution:0,detail:0,tiles:0,target:"generic",verticalRange:2048,tolerance:0,formats:[] as string[],shadows:true,left:0,top:0,side:100,width:2000,draft:false,samples:513,light:315,angle:42,vertical:100,wire:false,mist:0};
export type View=typeof initialView;

function Groups({graph,change,lang}:GraphProps){
  type Folder={children:Map<string,Folder>;ids:number[]};
  const folder=():Folder=>({children:new Map(),ids:[]});
  const root=folder();
  graph.nodes.forEach((node,id)=>{
    let branch=root;
    for(const name of node.group?.split("/").map(v=>v.trim()).filter(Boolean)??[]){
      if(!branch.children.has(name))branch.children.set(name,folder());
      branch=branch.children.get(name)!;
    }
    if(branch!==root)branch.ids.push(id);
  });
  function tree(branch:Folder):React.ReactNode{
    return <>{Array.from(branch.children,([name,child])=><details key={name} open>
      <summary>{name}</summary>{tree(child)}</details>)}
      {branch.ids.map(id=><button key={id} data-member={id} aria-pressed={id===graph.output}
        onClick={()=>change({...graph,output:id})}>{id+1} · {graph.nodes[id].label||t(lang,graph.nodes[id].op)}</button>)}</>;
  }
  return root.children.size?<details open className="yl-groups"><summary>{t(lang,"foldersYL")}</summary>{tree(root)}</details>:null;
}

/** Starting terrains: each one replaces the graph. Also shown on the welcome window. */
export const TEMPLATES=templates as {id:string;label:StringKey;terrain?:Partial<typeof defaults>;graph:TerrainGraph}[];

export function Library({graph,change,lang,documentGraph,...collection}:GraphProps & PresetProps & {documentGraph:TerrainGraph}){
  const [filter,setFilter]=useState("");
  const T=(k:StringKey)=>t(lang,k);
  return <div className="yl-library">
    <label className="yl-search"><Search size={15}/><input value={filter} onChange={e=>setFilter(e.target.value)} placeholder={T("searchNode")}/></label>
    {filter && <details open><summary>{T("matchesYL")}</summary>{graph.nodes.map((n,i)=>
      (n.label||T(n.op)).toLowerCase().includes(filter.toLowerCase()) &&
      <button key={i} data-match={i} onClick={()=>change({...graph,output:i})}><Glyph op={n.op}/>{i+1} · {n.label||T(n.op)}</button>)}</details>}
    <div className="yl-presets yl-templates">{TEMPLATES.map(({id,label,graph,terrain})=>
      <button key={id} data-preset={id} onClick={()=>change(structuredClone(graph),{replace:true,terrain})}>{T(label)}</button>)}</div>
    <small>{T("graphHint")}</small>
    {!filter&&<Presets {...collection} graph={documentGraph} change={change} lang={lang}/>}
    {!filter&&<Extensions graph={graph} change={change} lang={lang}/>}
    {!filter && <Groups graph={graph} change={change} lang={lang}/>}
    {(["sourcesYL","filterYL","masksYL","texturesYL","simGroupYL"] as const).map((k,i)=>{
      const ops=operations.filter(op=>{
        const spec=catalog[op];
        const group=simulations.includes(op)||settled.includes(op)?4:spec.out==="m"?2:spec.out==="t"||op==="surfaceYL"?3:spec.ports?1:0;
        return group===i && (op+" "+T(op)).toLowerCase().includes(filter.toLowerCase());
      });
      return ops.length>0 && <details open key={k}><summary><ChevronDown size={13}/>{T(k)}<span>{ops.length}</span></summary>
        {ops.map(op=><button type="button" key={op} data-op={op} draggable disabled={graph.nodes.length>=64}
          onDragStart={e=>e.dataTransfer.setData("application/ymirland",op)} onClick={()=>change(append(graph,op))}>
          <Glyph op={op}/>{T(op)}<span style={{color:color(catalog[op].out)}}>●</span></button>)}
      </details>;
    })}
  </div>;
}

/** The selected node, the terrain and the export, one tab each. How the views look is on their own Display card. */
export function Properties({graph,change,lang,settings,configure,view,setView,documentGraph,onFinal,extra}:GraphProps & {
  /** the graph with its final output, which is what the export writes */
  documentGraph:TerrainGraph;onFinal:(node:number)=>void;extra?:React.ReactNode;settings:typeof defaults;configure:(s:typeof defaults)=>void;view:View;setView:(v:View)=>void;
}){
  const T=(k:StringKey)=>t(lang,k);
  const {propsTab:tab}=usePrefs();
  const [slot,chooseSlot]=useState("A");
  const [saved,setSaved]=useState(()=>["A","B","C"].filter(key=>localStorage.getItem("ymirland.profile."+key)));
  const {nodes,output}=graph;
  const n=nodes[output],spec=catalog[n.op];
  const world=graph.world;
  const realWidth=world?0:groundWidth(graph,0);
  const continuous=["ridges","noise"].includes(n.op);
  function moveCell(x:number,z:number){
    if(world&&Math.abs(x)<=1000000&&Math.abs(z)<=1000000)change({...graph,world:{...world,x,z}});
  }
  const patch=(update:Partial<Block>)=>change({...graph,nodes:nodes.map((v,i)=>i===output?{...v,...update}:v)});
  const [saving,setSaving]=useState(false);
  const [failure,setFailure]=useState("");
  const current=useRef({graph,settings});
  current.current={graph,settings};
  const steps=(node:Block)=>node.phases?.reduce((total,p)=>total+p.iterations,0)??0;
  const count=steps(n), next=n.iterations??12;
  const limit=(n.phases?.length??0)>=12 || count+next>240 || nodes.reduce((sum,v)=>sum+steps(v),0)+next>480;
  async function checkpoint(){
    setSaving(true);setFailure("");
    const request=JSON.stringify({graph,settings});
    try {
      const result=await feature<{phases:Block["phases"]}>("checkpoint_erosion",{...settings,graph});
      if(JSON.stringify(current.current)===request)patch({phases:result.phases,hold:true});
    } catch(err){setFailure(String(err));}
    finally{setSaving(false);}
  }
  const palettes=[["#102f48","#327465","#a99c66","#e9f4ff"],["#401d25","#bd563a","#efab63","#ffe9b9"],
    ["#101f33","#38527b","#8cc3cf","#f6f9ff"],["#20231c","#64743e","#a7af6d","#efe3bf"]];
  const colors=n.colors??palettes[0];
  const layers=n.layers??[];
  const move=(i:number,offset:number)=>{
    const next=[...layers];next.splice(i+offset,0,...next.splice(i,1));patch({layers:next});
  };
  const hydraulicSibling=(v:Block)=>v!==n && n.a!==undefined && ["hydroYL","sedimentYL"].includes(v.op)
    && v.a===n.a && v.mask===n.mask && !v.phases?.length && !n.phases?.length;
  const sibling=(v:Block)=>v!==n && n.a!==undefined && polarOps.includes(v.op) && v.a===n.a && v.mask===n.mask;
  const simulated=simulations.includes(n.op);
  const intervals=Math.round(((view.draft?257:settings.size)-1)*view.side/100);
  const grid=view.tiles*((view.tileResolution??0)-1);
  const refinement=grid>=2*intervals && intervals>0;
  const vegetation=n.op==="forestYL"||n.op==="ecologyYL";
  const file=["textureFile","heightfile","maskFile"].includes(n.op);
  return <div className="yl-props">
    <Segmented name="props" value={tab} onChange={propsTab=>setPrefs({propsTab})}
      options={(["node","terrain","output"] as const).map(value=>({value,label:T(`props_${value}`)}))}/>
    {tab==="node"&&<>
    <header><Glyph op={n.op}/><strong>{T(n.op)}</strong><span>#{output+1}</span></header>
    <input aria-label={T("terrainName")} maxLength={64} placeholder={T(n.op)} value={n.label??""} onChange={e=>patch({label:e.target.value})}/>
    <input data-group-path aria-label={T("groupPathYL")} placeholder={T("groupPathYL")} maxLength={120}
      value={n.group??""} onChange={e=>patch({group:e.target.value.split("/").slice(0,8).join("/")})}/>
    {n.op==="portalYL" && <button data-receiver disabled={nodes.length>=64}
      onClick={()=>change(append(graph,"receiveYL",{a:output,group:n.group}))}>{T("createReceiverYL")}</button>}
    {n.op==="receiveYL" && n.a!==undefined && <button data-jump onClick={()=>change({...graph,output:n.a!})}>
      {T("jumpYL")} · {nodes[n.a].label||T("portalYL")} #{n.a+1}</button>}
    {n.op==="surfaceYL"&&<div className="yl-pass" data-displacement>
      <strong>{T("displacementYL")}</strong>
      <Slider label={T("overhangYL")} max={25} value={n.overhang??0} onChange={overhang=>patch({overhang})}/>
      {!!n.overhang&&<>
        <Slider label={T("headingYL")} max={360} value={n.bearing??90} onChange={bearing=>patch({bearing})}/>
        <Slider label={T("ledgeYL")} value={n.ledge??55} onChange={ledge=>patch({ledge})}/>
        <Slider label={T("transitionYL")} min={1} value={n.transition??25} onChange={transition=>patch({transition})}/>
        <small>{T("displacementHintYL")}</small>
      </>}
    </div>}
    {n.op==="stackYL" && <>
      <Slider label={T("loopsYL")} value={n.loops??1} max={12} onChange={loops=>patch({loops})}/>
      {layers.map((layer,i)=><div key={i} className="yl-layer" data-layer={i}>
        <div><input aria-label={T("bypassYL")} type="checkbox" checked={!layer.disabled}
          onChange={e=>patch({layers:layers.map((l,j)=>i===j?{...l,disabled:!e.target.checked}:l)})}/>
          <b>{T(layer.op)}</b>
          <button title={T("raiseYL")} disabled={!i} onClick={()=>move(i,-1)}>↑</button>
          <button title={T("lowerYL")} disabled={i===layers.length-1} onClick={()=>move(i,1)}>↓</button>
          <button title={T("delete")} onClick={()=>patch({layers:layers.filter((_,j)=>j!==i)})}>×</button></div>
        {!["mirrorYL","invert"].includes(layer.op)&&<Slider label={T("strengthYL")} value={layer.amount}
          max={layer.op==="thermal"?30:100} onChange={amount=>patch({layers:layers.map((l,j)=>i===j?{...l,amount}:l)})}/>}
      </div>)}
      <select data-add-layer disabled={layers.length>=12} value="" onChange={e=>{
        const op=e.target.value as typeof stackFilters[number];patch({layers:[...layers,{op,amount:catalog[op].amount}]});
      }}><option disabled value="">{T("addLayerYL")}</option>{stackFilters.map(op=><option key={op} value={op}>{T(op)}</option>)}</select>
    </>}
    <h4><SlidersHorizontal size={14}/>{T("panel_inspector")}</h4>
    {n.op==="transferYL" && <>
      {([["sourceX","sourceXYL",50],["sourceY","sourceYYL",50],["destX","destXYL",68],["destY","destYYL",50],
        ["radius","radiusYL",24],["feather","featherYL",45]] as const).map(([key,label,init])=>
          <Slider key={key} label={T(label)} min={key==="radius"?1:0} value={n[key]??init} onChange={v=>patch({[key]:v})}/>)}
    </>}
    {n.op==="swatchYL" && <>
      <small>{T("lowHighYL")}</small>
      <div className="yl-palettes">{palettes.map((p,i)=><button key={i} title={p.join(" · ")} onClick={()=>patch({colors:p})}
        style={{background:"linear-gradient(90deg,"+p.join(",")+")"}}/>)}</div>
      <div className="yl-swatches">{colors.map((hex,i)=><div key={i}>
        <input type="color" aria-label={hex} value={hex} onChange={e=>patch({colors:colors.map((c,j)=>i===j?e.target.value:c)})}/>
        <button title={T("delete")} disabled={colors.length<=2} onClick={()=>patch({colors:colors.filter((_,j)=>i!==j)})}>×</button>
      </div>)}</div>
      <div className="yl-presets"><button disabled={colors.length>=12} onClick={()=>patch({colors:[...colors,colors.at(-1)!]})}>
        {T("addColorYL")}</button><button onClick={()=>patch({colors:[...colors].reverse()})}>{T("reverseColorsYL")}</button></div>
    </>}
    {n.op==="modelYL" && <>
      <label className="yl-file">{T("objFileYL")}<input type="file" accept=".obj" onChange={e=>{
        const f=e.target.files?.[0];if(f)void loadModel(f,model=>patch({model}),lang);
      }}/></label>
      <label>{T("verticalAxisYL")}<select value={n.up??"Y"} onChange={e=>patch({up:e.target.value==="Y"?"Y":"Z"})}>
        <option>Y</option><option>Z</option></select></label>
      <label>{T("unitsYL")}<select value={n.metres??1} onChange={e=>patch({metres:+e.target.value})}>
        <option value="1">m</option><option value="0.01">cm</option><option value="0.001">mm</option>
        <option value="0.3048">ft</option></select></label>
    </>}
    {file && <label className="yl-file">{T("importYL")}<input type="file" data-height-file={n.op==="heightfile"||undefined}
      accept={n.op==="heightfile"?"image/png,image/jpeg,"+HEIGHT_FILES:"image/png,image/jpeg"}
      onChange={e=>{const f=e.target.files?.[0];
        if(f&&n.op==="heightfile"&&heightFile(f))void loadHeights(f,fields=>patch({low:undefined,high:undefined,width_m:undefined,credits:undefined,...fields}),lang);
        else if(f)void loadImage(f,image=>patch({image,low:undefined,high:undefined,credits:undefined}),lang);}}/></label>}
    {n.op==="brushYL" && <Slider label={T("brushWidth")} min={1} value={n.brushWidth??40} onChange={brushWidth=>patch({brushWidth})}/>}
    {n.points && <button onClick={()=>patch({points:undefined})}>{T("clearYL")}</button>}
    {n.op==="sedimentYL" && <label>{T("sedimentYL")}
      <select data-erosion-map value={n.channel??"suspended"} onChange={e=>patch({channel:e.target.value as typeof n.channel})}>
        {(["suspended","flow","wear","deposits"] as const).map(key=><option key={key} value={key}>{T(key)}</option>)}
      </select></label>}
    {n.image&&<img className="yl-thumb" src={"data:image/png;base64,"+n.image} alt={T(n.op)}/>}
    {["hydroYL","sedimentYL","depthYL","floodYL","streamYL","runoffYL","pigmentYL"].includes(n.op) &&
      <div className="yl-pass" data-pass>
        <strong>{T(n.hold?"heldYL":"activePassYL")} · {count}{!n.hold && " + "+next} {T("iterationsYL").toLowerCase()}</strong>
        <div className="yl-presets">
          {n.hold?<button data-resume onClick={()=>patch({hold:false})}>{T("resumeYL")}</button>:
          <button data-checkpoint disabled={saving||limit||n.bypass} onClick={checkpoint}>{saving?"…":T("freezePassYL")}</button>}
          {!!count&&<button data-reset-pass disabled={saving} onClick={()=>{setFailure("");patch({phases:undefined,hold:undefined});}}>{T("resetPassYL")}</button>}
        </div>
        {n.hold?<small>{T("holdHintYL")}</small>:!!count&&
          <button data-revert-pass disabled={saving} onClick={()=>patch({hold:true})}>{T("revertPassYL")}</button>}
        {limit&&!n.hold&&<small>{T("passLimitYL")}</small>}
        {failure&&<small role="alert">{failure}</small>}
      </div>}
    {!file && n.op!=="modelYL" && !n.expression?.trim() && !["invert","mirrorYL","reverseYL","portalYL","receiveYL"].includes(n.op) && <Slider label={T(amounts[n.op]??(n.op==="thermal"?"erosion":n.op==="ridges"?"seedOffset":n.op==="terraces"?"stepsYL":n.op==="mix"?"weightB":vegetation?"moistureYL":simulated&&n.op!=="snowDepthYL"?"strengthYL":spec.out==="m"?"thresholdYL":"strengthYL"))}
      value={n.amount} max={n.op==="thermal"?30:100} initial={spec.amount} resetLabel={T("resetValue")} onChange={amount=>patch({amount})}/>}
    {settled.includes(n.op)&&<Slider label={T("iterationsYL")} min={1} max={48} value={n.iterations??12} initial={12} resetLabel={T("resetValue")} onChange={iterations=>patch({iterations})}/>}
    <NodeSettings node={n} lang={lang} patch={patch}/>
    <Taps graph={graph} change={change} lang={lang}/>
    {simulated && n.op!=="snowDepthYL" && <>
      <Slider label={T("iterationsYL")} min={1} max={48} value={n.iterations??12} onChange={iterations=>patch({iterations})}/>
      {polarOps.includes(n.op)?<>
        <Slider label={T("coastYL")} value={n.sea??30} onChange={sea=>patch({sea})}/>
        <Slider label={T("snowLineYL")} value={n.snowline??45} onChange={snowline=>patch({snowline})}/>
        <Slider label={T("freezeYL")} value={n.freeze??38} onChange={freeze=>patch({freeze})}/>
        <Slider label={T("fragmentYL")} value={n.fragment??45} onChange={fragment=>patch({fragment})}/>
        <Slider label={T("driftYL")} value={n.drift??50} onChange={drift=>patch({drift})}/>
        <Slider label={T("bearingYL")} value={n.bearing??0} max={360} onChange={bearing=>patch({bearing})}/>
        <small>{T("polarHintYL")}</small>
        {nodes.some(sibling)&&<div className="yl-presets"><button data-sync-polar onClick={()=>{
          const {amount,sea,snowline,freeze,fragment,drift,bearing,iterations}=n;
          change({...graph,nodes:nodes.map(v=>sibling(v)?
            {...v,amount,sea,snowline,freeze,fragment,drift,bearing,iterations}:v)});
        }}>{T("syncPolarYL")} ({nodes.filter(sibling).length})</button></div>}
      </>:vegetation?<Slider label={T("coastYL")} value={n.sea??18} onChange={sea=>patch({sea})}/>:
        n.op==="iceYL"?<Slider label={T("snowLineYL")} value={n.snowline??55} onChange={snowline=>patch({snowline})}/>:
        n.op!=="talusYL" && <>
          {["hydroYL","sedimentYL"].includes(n.op) && <Slider label={T("broadYL")} value={n.broad??0} onChange={broad=>patch({broad})}/>}
          {["hydroYL","sedimentYL"].includes(n.op) && nodes.some(hydraulicSibling) &&
            <div className="yl-presets"><button data-sync-hydro onClick={()=>{
              const {amount,iterations,rain,evaporation,broad,resolution,expression}=n;
              change({...graph,nodes:nodes.map(v=>hydraulicSibling(v)?
                {...v,amount,iterations,rain,evaporation,broad,resolution,expression}:v)});
            }}>{T("syncHydroYL")} ({nodes.filter(hydraulicSibling).length})</button></div>}
          <Slider label={T("sourceYL")} value={n.rain??50} onChange={rain=>patch({rain})}/>
          <Slider label={T("evapYL")} value={n.evaporation??4} onChange={evaporation=>patch({evaporation})}/>
          {n.op==="streamYL" && <Slider label={T("thresholdYL")} value={n.threshold??20} onChange={threshold=>patch({threshold})}/>}
        </>}
    </>}
    <details className="yl-params"><summary>{T("paramsYL")}</summary>
      <label>{T("varsYL")}<textarea data-vars maxLength={2048} rows={3} placeholder="base = roughness / 2"
        value={graph.variables??""} onChange={e=>change({...graph,variables:e.target.value})}/></label>
    {!file && n.op!=="modelYL" && !["invert","reverseYL","mirrorYL","portalYL","receiveYL","cacheYL"].includes(n.op) &&
        <label>{T("exprYL")}<input data-formula maxLength={160} placeholder="base + 5"
          value={n.expression??""} onChange={e=>patch({expression:e.target.value})}/></label>}
      {!["surfaceYL","switchYL","cacheYL"].includes(n.op) &&
        <label>{T("resolutionYL")}<select data-override value={n.resolution??0} onChange={e=>patch({resolution:+e.target.value})}>
          <option value={0}>{T("inheritYL")}</option>
          {[65,129,257,513,1025,2049,4097].map(s=><option key={s} value={s}>{s} × {s}</option>)}</select></label>}
    </details>
    {spec.ports[0]===spec.out && <label>{T("bypassYL")}<input type="checkbox" checked={!!n.bypass} onChange={e=>patch({bypass:e.target.checked})}/></label>}
    {spec.ports && <h4><Cable size={14}/>{T("inputsYL")}</h4>}
    {keys.map((k,i)=>{
      const kind=spec.ports[i];
      if(!kind||kind==="-")return null;
      return <label key={k}><span style={{color:color(kind)}}>{n.op==="mineralYL"&&k==="b"?T("flow"):n.op==="mineralYL"&&k==="mask"?T("deposits"):k==="mask"?T("maskYL"):k.toUpperCase()+" · "+T(channel(kind))}</span>
        <select data-port={k} value={n[k]??""} onChange={e=>patch({[k]:e.target.value===""?undefined:+e.target.value})}>
          <option value="">{T("noneYL")}</option>
          {nodes.map((src,j)=>accepts(nodes,j,output,k)&&<option key={j} value={j}>{j+1} · {src.label||T(src.op)}</option>)}
        </select></label>;
    })}
    {extra}
    {output!==documentGraph.output&&<button data-set-final className="yl-wide" onClick={()=>onFinal(output)}>{T("setFinal")}</button>}
    </>}
    {tab==="terrain"&&<>
    <h4><Mountain size={14}/>{T("mountYL")}</h4>
    <label>{T("worldYL")}<input type="checkbox" data-world checked={!!world}
      onChange={e=>change({...graph,world:e.target.checked?{x:0,z:0,width:view.width}:undefined})}/></label>
    {world&&<div className="yl-pass yl-world" data-world-panel>
      <strong>{T("worldYL")} · {world.x}, {world.z}</strong>
      {(["x","z","width"] as const).map(k=><label key={k}>{k==="width"?T("terrainWidth")+" (m)":T(k==="x"?"eastCellYL":"southCellYL")}
        <input key={world[k]} type="number" data-world-field={k} min={k==="width"?1:-1000000} max={1000000}
          defaultValue={world[k]} onKeyDown={e=>{if(e.key==="Enter")e.currentTarget.blur();}}
          onBlur={e=>{const el=e.currentTarget;
            if(!el.value||!el.validity.valid)el.value=String(world[k]);
            else if(+el.value!==world[k])change({...graph,world:{...world,[k]:+el.value}});
          }}/></label>)}
      <div className="yl-presets">{([[-1,0,"←"],[0,-1,"↑"],[0,1,"↓"],[1,0,"→"]] as const).map(([dx,dz,s])=>
        <button key={s} data-step={s} disabled={Math.max(Math.abs(world.x+dx),Math.abs(world.z+dz))>1000000}
          title={(world.x+dx)+", "+(world.z+dz)} onClick={()=>moveCell(world.x+dx,world.z+dz)}>{s}</button>)}
        <button onClick={()=>moveCell(0,0)}>{T("worldCenterYL")}</button></div>
      <small>E {world.x*world.width} m · S {world.z*world.width} m</small>
      <small>{T(continuous?"worldHintYL":"localWorldYL")}</small>
    </div>}
    <Slider label={T("seed")} max={999999} value={settings.seed} onChange={seed=>configure({...settings,seed})}/>
    <Slider label={T("heightScale")} min={1} max={9000} value={settings.relief} onChange={relief=>configure({...settings,relief})}/>
    <Slider label={T("roughness")} value={settings.roughness} onChange={roughness=>configure({...settings,roughness})}/>
    <label>{T("resolutionYL")}<select value={settings.size} onChange={e=>configure({...settings,size:+e.target.value})}>
      {[257,513,1025,2049,4097,8193].map(s=><option key={s} value={s}>{s} × {s}</option>)}</select></label>
    {settings.size>2049&&<small data-large-size>{T("largeSizeHint")}</small>}
    {world?<small>{T("worldYL")} · {world.width} m</small>:realWidth?<small>{T("terrainWidth")} · {realWidth.toFixed(1)} m</small>:
      <Slider label={T("terrainWidth")} unit="m" min={1} max={20000} value={view.width} onChange={width=>setView({...view,width})}/>}
    </>}
    {tab==="output"&&<>
    <small data-final-node>{T("finalOutput")} · #{documentGraph.output+1} {documentGraph.nodes[documentGraph.output].label||T(documentGraph.nodes[documentGraph.output].op)}</small>
    <div className="yl-also" data-export-marks><small>{T("alsoExport")}</small>
      {documentGraph.nodes.map((v,i)=>v.export&&i!==documentGraph.output&&<label key={i}>{i+1} · {v.label||T(v.op)}
        <button title={T("markExportOff")} aria-label={T("markExportOff")} onClick={()=>change({...graph,nodes:nodes.map((m,j)=>i===j?{...m,export:undefined}:m)})}>×</button></label>)}
    </div>
    <h4>{T("outputYL")} · ZIP</h4>
    <label>{T("profileYL")}<select value={slot} onChange={e=>chooseSlot(e.target.value)}>{["A","B","C"].map(k=><option key={k}>{k}</option>)}</select></label>
    <div className="yl-presets">
      <button data-save-profile onClick={()=>{
        localStorage.setItem("ymirland.profile."+slot,JSON.stringify({view,size:settings.size}));
        setSaved([...new Set([...saved,slot])]);
      }}>{T("saveProfileYL")}</button>
      <button disabled={!saved.includes(slot)} data-load-profile onClick={()=>{
        const v=JSON.parse(localStorage.getItem("ymirland.profile."+slot)!);
        configure({...settings,size:v.size});setView({...initialView,...v.view});
      }}>{T("applyProfileYL")}</button>
    </div>
    <BuildMemory graph={documentGraph} settings={settings} view={view} lang={lang}/>
    <label>{T("unityTilesYL")}<select data-tiles value={view.tiles??0} onChange={e=>setView({...view,tiles:+e.target.value,
      tileResolution:((view.tileResolution??0)-1)*+e.target.value>65536?0:view.tileResolution})}>
      <option value={0}>{T("offTilesYL")}</option>
      {[1,2,4,8,16].map(count=><option key={count} value={count}>{count} × {count}</option>)}
    </select></label>
    {view.tiles>0&&<>
      <label>{T("tileSizeYL")}<select data-tile-resolution value={view.tileResolution??0}
        onChange={e=>setView({...view,tileResolution:+e.target.value})}>
        <option value={0}>Auto</option>
        {[33,65,129,257,513,1025,2049,4097].filter(n=>(n-1)*view.tiles<=65536).map(n=><option key={n} value={n}>{n} × {n}</option>)}
      </select></label>
      <small>{view.tiles**2} Terrains · {((world?.width??view.width)*intervals/((view.draft?257:settings.size)-1)/view.tiles).toFixed(2)} m · {T("packageYL")}</small>
      {grid>0&&<div className="yl-grid-summary">
        <strong>{grid+1} × {grid+1}</strong>
        <small>{T("tilePayloadYL")} · {((grid+view.tiles)**2*5/1048576).toFixed(1)} MiB</small>
        {refinement?<><Slider label={T("tileDetailYL")} value={view.detail??0} onChange={detail=>setView({...view,detail})}/>
          <small>{T("tileDetailHintYL")}</small></>:<small>{T("tileBaseYL")}</small>}
      </div>}
    </>}
    <label>{T("engineYL")}<select data-engine value={view.target??"generic"} onChange={e=>setView({...view,target:e.target.value})}>
      <option value="generic">{T("standardYL")}</option><option value="unreal">Unreal Landscape</option>
      <option value="houdini">Houdini</option><option value="both">Unreal + Houdini</option>
    </select></label>
    {(view.target==="unreal"||view.target==="both")&&<>
      <Slider label={T("verticalRangeYL")} min={1} max={20000} value={view.verticalRange??2048}
        onChange={verticalRange=>setView({...view,verticalRange})}/>
      <small>{T("scaleHintYL")} · Z = {((view.verticalRange??2048)*100/256).toFixed(3)}</small>
    </>}
    <div className="yl-formats" data-formats><small>{T("moreFormats")}</small>
      {(["exr","tiff","glb"] as const).map(f=><label key={f}>{T(("format_"+f) as StringKey)}<input type="checkbox" data-format={f} checked={(view.formats??[]).includes(f)}
        onChange={e=>setView({...view,formats:e.target.checked?[...(view.formats??[]),f]:(view.formats??[]).filter(v=>v!==f)})}/></label>)}
    </div>
    <label>{T("toleranceYL")}<select data-tolerance value={view.tolerance??0} onChange={e=>setView({...view,tolerance:+e.target.value})}>
      <option value={0}>{T("fixedYL")}</option>{[.01,.1,.5,1,2,5,10,25,50].map(m=><option key={m} value={m}>{m} m</option>)}
    </select></label>
    <label>{T("draftYL")}<input type="checkbox" checked={view.draft} onChange={e=>setView({...view,draft:e.target.checked})}/></label>
    <Slider label={T("sideYL")} min={2} value={view.side} onChange={side=>setView({...view,side,left:Math.min(view.left,100-side),top:Math.min(view.top,100-side)})}/>
    <Slider label={T("leftYL")} max={100-view.side} value={view.left} onChange={left=>setView({...view,left})}/>
    <Slider label={T("upYL")} max={100-view.side} value={view.top} onChange={top=>setView({...view,top})}/>
    </>}
  </div>;
}

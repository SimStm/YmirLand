import { toast } from "../ui";
import { useEffect, useState, useRef, useCallback } from "react";
import { Background, Controls, MiniMap, Handle, Position, ReactFlow, ReactFlowProvider, SelectionMode,
  useReactFlow, useNodesInitialized, type Connection, type Edge, type Node, type NodeProps } from "@xyflow/react";
import { Layers, Mountain, Image as Picture, Scan, Copy, Trash2, Unplug, LayoutGrid, Map as MapIcon, Magnet, Flag, Pin, PackagePlus, Plus } from "lucide-react";
import { catalog, type TerrainGraph, type Op } from "../items";
import { accepts, append, color, channel, keys, layout, removeNodes, search, type Block } from "../terrainGraph";
import type { ChangeGraph } from "../focus";
import type { Lang } from "../types";
import { t, type StringKey } from "../i18n";
import { feature } from "../api";

/** Panels get the graph with `output` set to the selected node (focus.ts); `final` is the document's own output. */
export type GraphProps = {graph:TerrainGraph;change:ChangeGraph;lang:Lang};
type Marks = {final:boolean;pinned:boolean;ms?:number;error?:string};
type FlowNode = Node<{block:Block;sender?:string;active:boolean;lang:Lang;marks:Marks},"terrain">;

export function Glyph({op}:{op:Op}){
  const spec=catalog[op];
  const Icon = spec.out==="m"? Scan:spec.out==="t"?Picture:spec.ports?Layers:Mountain;
  return <Icon size={15} style={{color:color(spec.out)}}/>;
}

function Card({id,data}:NodeProps<FlowNode>){
  const n=data.block, spec=catalog[n.op], T=(k:StringKey)=>t(data.lang,k), {final,pinned,ms,error}=data.marks;
  return <div data-node={id} className={"yl-card"+(data.active?" active":"")+(n.bypass?" bypass":"")+(error?" failed":"")} data-final={final||undefined}
    style={{borderTopColor:color(spec.out)}}>
    <header><Glyph op={n.op}/><b>{n.label||T(n.op)}</b><small>{+id+1}</small></header>
    {(final||pinned||n.export||ms!==undefined||error) && <div className="yl-marks">
      {final && <span className="fin"><Flag size={10}/>{T("finalShort")}</span>}
      {n.export && !final && <span className="exp"><PackagePlus size={10}/>{T("exportShort")}</span>}
      {pinned && <span className="pin"><Pin size={10}/>{T("pinnedShort")}</span>}
      {error && <span className="err" title={error}>{T("nodeFailed")}</span>}
      {ms!==undefined && <span className="ms" data-ms>{ms<10?ms.toFixed(1):Math.round(ms)} ms</span>}
    </div>}
    {n.group && <div className="yl-tag">{n.group}</div>}
    {n.op==="stackYL" && <div className="yl-tag">{n.loops??1} × {n.layers?.filter(l=>!l.disabled).map(l=>T(l.op)).join(" → ")}</div>}
    {n.op==="receiveYL" && <div className="yl-tag">↳ {data.sender??T("noneYL")}</div>}
    <div className="yl-ports">
      {keys.map((k,i)=>{
        const kind=spec.ports[i];
        if(n.op==="receiveYL"||!kind||kind==="-") return null;
        return <div key={k}><Handle type="target" id={k} position={Position.Left} style={{background:color(kind)}}/>
          {k==="mask"?T("maskYL"):k.toUpperCase()+" · "+T(channel(kind))}</div>;
      })}
      <div className="yl-source">{T(channel(spec.out))}<Handle type="source" id={spec.out} position={Position.Right} style={{background:color(spec.out)}}/></div>
    </div>
    {n.image && <img src={"data:image/png;base64,"+n.image} alt=""/>}
    {!n.image && <div className="yl-meter"><div style={{width:n.amount+"%",background:color(spec.out)}}/></div>}
  </div>;
}
const nodeTypes={terrain:Card};
/** Room for the bars over the canvas. */
const FIT={padding:{top:"46px",bottom:"54px",left:"24px",right:"24px"},maxZoom:1.1} as const;

export interface CanvasProps extends GraphProps {
  final:number;
  pinned:number[];
  costs?:Map<number,number>;
  errors?:Map<number,string>;
  onFinal:(node:number)=>void;
  onPin:(node:number)=>void;
}
function Canvas({graph,change,lang,final,pinned,costs,errors,onFinal,onPin}:CanvasProps){
  const T=(k:StringKey)=>t(lang,k);
  const [snap,setSnap]=useState(true), [mini,setMini]=useState(false);
  const [menu,setMenu]=useState<{x:number;y:number;id:number}|null>(null);
  const [nodes,setNodes]=useState<FlowNode[]>([]);
  const [edges,setEdges]=useState<Edge[]>([]);
  const flow=useReactFlow<FlowNode>();
  const live=useRef(graph);
  live.current=graph;
  // The graph follows the panel's size until the person moves the canvas; "auto layout" makes it follow again.
  const box=useRef<HTMLDivElement>(null), moved=useRef(false);
  const fit=useCallback(()=>{moved.current=false;setTimeout(()=>void flow.fitView(FIT),90);},[flow]);
  useEffect(fit,[graph.nodes.length,fit]);
  const measured=useNodesInitialized();
  // Another graph (a template, a project) starts framed again; new nodes stay in the frame until the user moves it.
  const before=useRef(graph.nodes);
  useEffect(()=>{
    const old=new Set(before.current);
    before.current=graph.nodes;
    if(!graph.nodes.some(n=>old.has(n))) moved.current=false;
  },[graph.nodes]);
  useEffect(()=>{
    if(!measured||moved.current) return;
    const id=setTimeout(()=>void flow.fitView(FIT),60);
    return()=>clearTimeout(id);
  },[measured,graph.nodes.length,flow]);
  useEffect(()=>{
    const watch=new ResizeObserver(()=>{if(!moved.current) requestAnimationFrame(()=>void flow.fitView(FIT));});
    watch.observe(box.current!);
    return ()=>watch.disconnect();
  },[flow]);
  useEffect(()=>{
    const places=layout(graph.nodes);
    setNodes(prev=>graph.nodes.map((block,i)=>({
      ...prev[i],id:String(i),type:"terrain",position:places[i],data:{block,lang,active:i===graph.output,marks:{final:i===final,pinned:pinned.includes(i),ms:costs?.get(i),error:errors?.get(i)},sender:block.op==="receiveYL"&&block.a!==undefined?(graph.nodes[block.a].label||T("portalYL"))+" #"+(block.a+1):undefined},
    })));
    setEdges(graph.nodes.flatMap((n,i)=>keys.flatMap(k=>{
      const from=n[k];
      if(from===undefined||n.op==="receiveYL") return [];
      const kind=catalog[graph.nodes[from].op].out;
      return [{type:Math.abs(places[i].x-places[from].x)>260?"smoothstep":"default",id:i+"-"+k,source:String(from),sourceHandle:kind,target:String(i),targetHandle:k,
        label:undefined,reconnectable:true,style:{stroke:color(kind),strokeWidth:2.4}}];
    })));
  },[graph,lang,final,pinned.join(),costs,errors]);
  function update(c:Connection,old?:Edge) {
    const list=graph.nodes.map(n=>({...n}));
    if(old) delete list[+old.target][old.targetHandle as typeof keys[number]];
    const key=c.targetHandle as typeof keys[number];
    if(accepts(list,+c.source,+c.target,key)){
      list[+c.target][key]=+c.source;
      change({...graph,nodes:list,output:+c.target});
    }
  }
  function action(id:number,op:string){
    setMenu(null);
    if(op==="delete") return change(removeNodes(graph,[id]),{removed:[id]});
    if(op==="setFinal") return onFinal(id);
    if(op==="pinView") return onPin(id);
    if(op==="markExport") return change({...graph,nodes:graph.nodes.map((n,i)=>i===id?{...n,export:n.export?undefined:true}:n)});
    const block={...graph.nodes[id]};
    if(op==="duplicate"){
      const pos=layout(graph.nodes)[id];
      return change(append(graph,block.op,{...block,x:pos.x+24,y:pos.y+150}));
    }
    for(const key of keys) delete block[key];
    change({...graph,nodes:graph.nodes.map((n,i)=>i===id?block:n)});
  }
  // Quick insert: Tab over the graph, or the + button. The new node lands where the mouse was and connects itself.
  const [quick,setQuick]=useState<{x:number;y:number}|null>(null);
  const mouse=useRef<{x:number;y:number}|null>(null);
  const openQuick=()=>{
    const r=box.current!.getBoundingClientRect();
    setQuick(mouse.current??{x:r.left+r.width/2,y:r.top+r.height/2});
  };
  const insert=(op:Op,amount?:number)=>{
    const pos=mouse.current&&flow.screenToFlowPosition(mouse.current);
    setQuick(null);
    const limit=op==="thermal"?30:100;
    change(append(graph,op,{...(amount===undefined?{}:{amount:Math.min(limit,amount)}),...(pos?{x:Math.round(pos.x),y:Math.round(pos.y)}:{})}));
    box.current?.focus();
  };
  const actions=[["setFinal",Flag],["pinView",Pin],["markExport",PackagePlus],["duplicate",Copy],["unlinkYL",Unplug],["delete",Trash2]] as const;
  return <div className="yl-flow" ref={box} tabIndex={-1} onMouseMove={e=>{mouse.current={x:e.clientX,y:e.clientY};}} onMouseLeave={()=>{if(!quick) mouse.current=null;}}
    onKeyDown={e=>{
      if(e.key!=="Tab"||e.shiftKey||e.ctrlKey||e.altKey||!mouse.current||quick||(e.target as HTMLElement).closest("input,select,textarea")) return;
      e.preventDefault();openQuick();
    }} onDragOver={e=>e.preventDefault()} onDrop={e=>{
    e.preventDefault();
    const op=e.dataTransfer.getData("application/ymirland") as Op;
    const pos=flow.screenToFlowPosition({x:e.clientX,y:e.clientY});
    if (Object.hasOwn(catalog,op)) change(append(graph,op,pos));
    const file=e.dataTransfer.files[0];
    if(file?.name.toLowerCase().endsWith(".obj")){
      void loadModel(file,model=>change(append(graph,"modelYL",{model,...pos})),lang);
    }else if(file&&heightFile(file)&&file.type!=="image/png")
      void loadHeights(file,fields=>change(append(graph,"heightfile",{...fields,...pos})),lang);
    else if(file) void loadImage(file,image=>change(append(graph,"textureFile",{image,...pos})),lang);
  }}>
    <ReactFlow<FlowNode,Edge> nodes={nodes} edges={edges} nodeTypes={nodeTypes}
      onNodesChange={changes=>setNodes(old=>changes.applyTo(old))}
      onEdgesChange={changes=>setEdges(old=>changes.applyTo(old))}
      onNodeDragStop={(_,node,moved)=>{
        const positions=new Map((moved?.length?moved:[node]).map(n=>[n.id,n.position]));
        change({...graph,nodes:graph.nodes.map((n,i)=>({...n,...positions.get(String(i))}))});
      }}
      onNodeClick={(_,node)=>{setMenu(null);change({...graph,output:+node.id});}}
      onNodeContextMenu={(e,node)=>{e.preventDefault();setMenu({x:e.clientX,y:e.clientY,id:+node.id});}}
      onPaneClick={()=>setMenu(null)}
      onEdgeDoubleClick={(_,edge)=>{
        if(graph.nodes.length>=64 || edge.sourceHandle!=="h")return;
        const list=graph.nodes.map(n=>({...n}));
        list[+edge.target][edge.targetHandle as typeof keys[number]]=list.length;
        list.push({op:"thermal",amount:4,a:+edge.source});
        change({...graph,nodes:list,output:list.length-1});
      }}
      onConnect={c=>update(c)} onReconnect={(old,c)=>update(c,old)}
      onDelete={({nodes:removed,edges:cut})=>{
        const current=live.current;
        const list=current.nodes.map(n=>({...n}));
        for(const edge of cut) if(list[+edge.target]) delete list[+edge.target][edge.targetHandle as typeof keys[number]];
        const gone=removed.map(n=>+n.id);
        change(removeNodes({...current,nodes:list},gone),{removed:gone});
      }}
      isValidConnection={c=>accepts(graph.nodes,+c.source,+c.target,c.targetHandle as typeof keys[number])}
      minZoom={.12} maxZoom={2.5} selectionMode={SelectionMode.Partial} multiSelectionKeyCode={["Control","Shift","Meta"]}
      snapToGrid={snap} snapGrid={[16,16]} edgesReconnectable connectionRadius={25} deleteKeyCode={["Delete","Backspace"]}
      panOnDrag={[0,1]} fitView fitViewOptions={FIT} onMoveStart={e=>{if(e) moved.current=true;}}>
      <Background gap={18} size={1.2}/><Controls showInteractive={false}/>
      {mini && <MiniMap pannable zoomable style={{width:125,height:75}}/>}
    </ReactFlow>
    {quick && <QuickAdd at={quick} lang={lang} full={graph.nodes.length>=64} onPick={insert} onClose={()=>{setQuick(null);box.current?.focus();}}/>}
    <div className="yl-flowbar">
      <button data-quick-add title={T("quickAdd")+" (Tab)"} aria-label={T("quickAdd")} onClick={()=>{mouse.current=null;openQuick();}}><Plus size={14}/></button>
      <button title={T("autoYL")} onClick={()=>{change({...graph,nodes:graph.nodes.map(n=>({...n,x:undefined,y:undefined}))});fit();}}><LayoutGrid size={14}/></button>
      <button aria-pressed={snap} title={T("snapYL")} onClick={()=>setSnap(!snap)}><Magnet size={14}/></button>
      <button aria-pressed={mini} title={T("mapYL")} onClick={()=>setMini(!mini)}><MapIcon size={14}/></button>
      {actions.map(([key,Icon])=><button key={key} title={T(key)} data-flow-action={key} onClick={()=>action(graph.output,key)}><Icon size={14}/></button>)}
    </div>
    {menu && <div className="yl-menu" style={{left:Math.min(menu.x,window.innerWidth-230),top:Math.min(menu.y,window.innerHeight-200)}}>
      {actions.map(([key,Icon])=><button key={key} data-node-action={key} onClick={()=>action(menu.id,key)}><Icon size={14}/>{T(key)}</button>)}
    </div>}
  </div>;
}
function QuickAdd({at,lang,full,onPick,onClose}:{at:{x:number;y:number};lang:Lang;full:boolean;onPick:(op:Op,amount?:number)=>void;onClose:()=>void}){
  const [text,setText]=useState(""), [index,setIndex]=useState(0);
  const {ops,amount}=search(text,op=>t(lang,op));
  const list=ops.slice(0,9), pick=list[Math.min(index,list.length-1)];
  return <div className="yl-quick" role="dialog" aria-label={t(lang,"quickAdd")} data-quick
    style={{left:Math.max(8,Math.min(at.x-20,window.innerWidth-280)),top:Math.max(8,Math.min(at.y-18,window.innerHeight-340))}}
    onBlur={e=>{if(!e.currentTarget.contains(e.relatedTarget)) onClose();}}>
    <input autoFocus role="combobox" aria-expanded aria-controls="yl-quick-list" aria-activedescendant={pick&&"yl-quick-"+pick}
      placeholder={t(lang,"quickAddHint")} value={text} onChange={e=>{setText(e.target.value);setIndex(0);}}
      onKeyDown={e=>{
        e.stopPropagation();
        if(e.key==="Escape") onClose();
        else if(e.key==="Enter"&&pick&&!full) onPick(pick,amount);
        else if(e.key==="ArrowDown"||e.key==="ArrowUp") setIndex(i=>(Math.min(i,list.length-1)+(e.key==="ArrowDown"?1:-1)+list.length)%list.length);
        else return;
        e.preventDefault();
      }}/>
    <div role="listbox" id="yl-quick-list">{list.map(op=><button type="button" role="option" id={"yl-quick-"+op} aria-selected={op===pick} key={op} tabIndex={-1} data-quick-op={op}
      disabled={full} onMouseDown={e=>e.preventDefault()} onClick={()=>onPick(op,amount)}><Glyph op={op}/>{t(lang,op)}{amount!==undefined&&<small>{amount}</small>}</button>)}
      {!list.length&&<small>{t(lang,"quickAddNone")}</small>}</div>
  </div>;
}
export async function loadModel(file:File,done:(model:string)=>void,lang:Lang){
  if(file.size>5000000 || !file.name.toLowerCase().endsWith(".obj")){
    toast(t(lang,"objErrorYL"),"error");return;
  }
  try {done(await file.text());} catch {toast(t(lang,"objErrorYL"),"error");}
}
/** Height files of other terrain tools, read by the core (read_height_file). */
export const HEIGHT_FILES=".ter,.asc,.hgt,.tif,.tiff,.exr,.r16,.raw,.r32,.png";
export const heightFile=(file:File)=>HEIGHT_FILES.split(",").includes("."+file.name.toLowerCase().split(".").pop());
export type HeightFields={image:string;low?:number;high?:number;width_m?:number};
export async function loadHeights(file:File,done:(fields:HeightFields)=>void,lang:Lang){
  if(file.size>40*1024*1024){toast(t(lang,"heightTooBig"),"error");return;}
  try{
    const url=await new Promise<string>((resolve,reject)=>{
      const reader=new FileReader();
      reader.onload=()=>resolve(String(reader.result));reader.onerror=()=>reject(reader.error);
      reader.readAsDataURL(file);
    });
    const made=await feature<{node:HeightFields;size:number;source:[number,number];cropped:boolean}>("read_height_file",{name:file.name,data:url.split(",")[1]});
    done(made.node);
    if(made.cropped) toast(t(lang,"heightCropped"),"warn",{detail:`${made.source[0]} × ${made.source[1]}`});
  }catch(e){toast((e as Error).message,"error");}
}
export async function loadImage(file:File, done:(image:string)=>void,lang:Lang){
  if(file.size>4*1024*1024 || !["image/png","image/jpeg"].includes(file.type)) {
    toast(t(lang,"tooBigYL"),"error");
    return;
  }
  const reader=new FileReader();
  reader.onload=()=>done(String(reader.result).split(",")[1]);
  reader.readAsDataURL(file);
}
export default function Graph(p:CanvasProps){return <ReactFlowProvider><Canvas {...p}/></ReactFlowProvider>;}

import { catalog, optionalPorts, starting, taps, type Op, type TerrainGraph } from "./items.ts";
export type Block = TerrainGraph["nodes"][number];
export const keys = ["a","b","mask","c"] as const;
export const operations = Object.keys(catalog) as Op[];
export const color = (kind:string) => kind==="m"?"var(--c-amber)":kind==="t"?"var(--c-green)":"var(--accent)";
export const channel = (kind:string) => kind==="m"?"maskYL":kind==="t"?"textureYL":"heightYL";

export function starter(erosion:number):TerrainGraph {
  return {nodes:[{op:"ridges",amount:0},{op:"thermal",amount:erosion,a:0}],output:1};
}

export function accepts(nodes:Block[], from:number, to:number, key:typeof keys[number]) {
  if (!nodes[from] || !nodes[to] || catalog[nodes[from].op].out!==catalog[nodes[to].op].ports[keys.indexOf(key)]) return false;
  if(nodes[to].op==="tapYL" && !taps[nodes[from].op]) return false;
  if(nodes[to].op==="receiveYL" && nodes[from].op!=="portalYL") return false;
  const seen = new Set<number>();
  function reaches(i:number):boolean {
    if (i===to) return true;
    if (seen.has(i)) return false;
    seen.add(i);
    return keys.some(k=>nodes[i][k]!==undefined && reaches(nodes[i][k]!));
  }
  return !reaches(from);
}

/** The required ports of a node with nothing connected. */
export function missing(nodes:Block[], i:number) {
  const {op}=nodes[i], ports=catalog[op].ports;
  return keys.filter((k,j)=>k!=="mask" && ports[j] && ports[j]!=="-" && !optionalPorts[op]?.includes(k) && nodes[i][k]===undefined);
}

/** Connects every missing port of `i` and of the nodes it depends on: the nearest earlier node of the right kind that
 * the node does not use yet. A port without a candidate stays empty. */
export function connectMissing(g:TerrainGraph, i:number):TerrainGraph {
  const nodes=g.nodes.map(n=>({...n}));
  const seen=new Set<number>();
  const visit=(at:number)=>{
    if(seen.has(at)) return;
    seen.add(at);
    for(const k of missing(nodes,at)) {
      const free=nodes.map((_,j)=>j).filter(j=>accepts(nodes,j,at,k)).sort((p,q)=>Math.abs(p-at)-Math.abs(q-at));
      const pick=free.find(j=>!keys.some(o=>nodes[at][o]===j)) ?? free[0];
      if(pick!==undefined) nodes[at][k]=pick;
    }
    for(const k of keys) if(nodes[at][k]!==undefined) visit(nodes[at][k]!);
  };
  visit(i);
  return {...g,nodes};
}

/** Nodes for a typed text: a short code (the initials, "er") first, then names that start with it or hold it. A number
 * at the end is the amount: "er 70". */
export function search(text:string, name:(op:Op)=>string) {
  const plain=(s:string)=>s.toLowerCase().normalize("NFD").replace(/[^a-z0-9 ]/g,"");
  const [,words="",digits]=plain(text).trim().match(/^(.*?)(?:\s+(\d+))?$/)??[];
  const score=(op:Op)=>{
    const full=plain(name(op)), parts=full.split(" ").filter((w,j)=>w.length>3||!j);
    if(!words) return 1;
    if(parts.map(w=>w[0]).join("")===words) return 0;
    return full.startsWith(words)?1:parts.some(w=>w.startsWith(words))?2:full.includes(words)||op.toLowerCase().includes(words)?3:9;
  };
  const found=operations.map((op,i)=>({op,i,at:score(op)})).filter(x=>x.at<9).sort((a,b)=>a.at-b.at||a.i-b.i).map(x=>x.op);
  return {ops:found,amount:digits===undefined?undefined:+digits};
}

export function removeNodes(g:TerrainGraph, ids:number[]):TerrainGraph {
  const keep = g.nodes.map((_,i)=>i).filter(i=>!ids.includes(i));
  if(!keep.length) return starter(4);
  return {...g,output:keep.includes(g.output)?keep.indexOf(g.output):keep.length-1,nodes:keep.map(i=>{
    const n={...g.nodes[i]};
    for(const k of keys) if(n[k]!==undefined) n[k]=keep.includes(n[k]!)?keep.indexOf(n[k]!):undefined;
    return n;
  })};
}

export function append(g:TerrainGraph,op:Op,extra:Partial<Block>={}):TerrainGraph {
  if(g.nodes.length>=64) return g;
  const spec = catalog[op];
  const n:Block={op,amount:spec.amount,...(starting[op]&&{set:{...starting[op]}}),...extra};
  if(op==="stackYL" && !n.layers)n.layers=[{op:"terraces",amount:8},{op:"smoothYL",amount:10}];
  const order=[g.output,...g.nodes.map((_,i)=>i).reverse().filter(i=>i!==g.output)];
  keys.forEach((k,i)=>{
    if(spec.ports[i] && spec.ports[i]!=="-" && k!=="mask" && !optionalPorts[op]?.includes(k) && n[k]===undefined)
      n[k]=order.find(id=>(op!=="receiveYL"||g.nodes[id].op==="portalYL") && (op!=="tapYL"||!!taps[g.nodes[id].op]) && catalog[g.nodes[id].op].out===spec.ports[i] && (k==="a" || (id!==n.a && id!==n.b)));
  });
  return {...g,nodes:[...g.nodes,n],output:g.nodes.length};
}

export function layout(nodes:Block[]) {
  const levels=new Map<number,number>();
  const rows:number[]=[];
  function level(i:number):number {
    if(levels.has(i)) return levels.get(i)!;
    const l=Math.max(0,...keys.map(k=>nodes[i][k]===undefined?0:1+level(nodes[i][k]!)));
    levels.set(i,l);
    return l;
  }
  return nodes.map((n,i)=>{
    const col=level(i),row=rows[col]??0;
    rows[col]=row+1;
    return {x:n.x??col*236,y:n.y??row*184 + (col%2)*44};
  });
}

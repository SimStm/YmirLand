/** Camera-dependent indices over an immutable, north-first preview grid.
 * Each patch retains every perimeter sample, even beside a full-resolution patch.
 * No skirts, displaced vertices or changes to the export heightfield.
 */
const SIDE=16;
const steps=[1,2,4,8,16];
type Buffer=Uint16Array|Uint32Array;
type Eye={x:number;y:number;z:number};

function template(n:number,step:number) {
  const indices:number[]=[];
  for(let y=0;y<SIDE;y+=step)for(let x=0;x<SIDE;x+=step){
    const a=y*n+x,b=a+step*n,c=b+step,d=a+step;
    if(step===1){
      indices.push(a,b,d,b,c,d);
      continue;
    }
    const center=(a+c)/2;
    // Walk clockwise as seen from below. Split only the four exterior edges.
    const edge=(start:number,delta:number,border:boolean)=>{
      const jump=border?1:step;
      for(let i=0;i<step;i+=jump)indices.push(center,start+i*delta,start+(i+jump)*delta);
    };
    edge(a,n,x===0);
    edge(b,1,y+step===SIDE);
    edge(c,-n,x+step===SIDE);
    edge(d,-1,y===0);
  }
  return new Uint32Array(indices);
}

// Sample the actual fan triangles at the original grid points. Errors are
// measured in scene units, before the user's vertical exaggeration.
function stencil(n:number,indices:Uint32Array){
  // All patches have the same topology. Compute each source sample's
  // barycentric weights once per level instead of once per patch.
  const seen=new Uint8Array((SIDE+1)**2);
  const samples:number[]=[];
  for(let i=0;i<indices.length;i+=3){
    const a=indices[i],b=indices[i+1],c=indices[i+2];
    const ax=a%n,ay=Math.floor(a/n),bx=b%n,by=Math.floor(b/n),cx=c%n,cy=Math.floor(c/n);
    const det=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);
    for(let y=Math.min(ay,by,cy);y<=Math.max(ay,by,cy);y++){
      for(let x=Math.min(ax,bx,cx);x<=Math.max(ax,bx,cx);x++){
        const local=y*(SIDE+1)+x;
        if(seen[local])continue;
        const u=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/det;
        const v=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/det;
        if(u<0||v<0||u+v>1)continue;
        seen[local]=1;
        if(u!==1&&v!==1&&u+v!==0)samples.push(3*(y*n+x),3*a,3*b,3*c,u,v);
      }
    }
  }
  return new Float64Array(samples);
}

function deviation(position:ArrayLike<number>,base:number,samples:Float64Array){
  const origin=base*3+1;
  let error=0;
  for(let i=0;i<samples.length;i+=6){
    const a=position[origin+samples[i+1]],b=position[origin+samples[i+2]],c=position[origin+samples[i+3]];
    const predicted=c+samples[i+4]*(a-c)+samples[i+5]*(b-c);
    error=Math.max(error,Math.abs(position[origin+samples[i]]-predicted));
  }
  return error;
}

export function terrainLod(n:number,position:ArrayLike<number>,target:Buffer){
  if(n<=SIDE||(n-1)%SIDE||position.length!==3*n*n||target.length!==6*(n-1)**2)
    throw new RangeError("Invalid terrain grid");
  const templates=steps.map(step=>template(n,step));
  const stencils=templates.map(t=>stencil(n,t));
  const patches:{base:number;low:number;high:number;errors:number[];level:number;x0:number;x1:number;z0:number;z1:number}[]=[];
  for(let y=0;y<n-1;y+=SIDE)for(let x=0;x<n-1;x+=SIDE){
    const base=y*n+x,end=base+SIDE*(n+1);
    let low=Infinity,high=-Infinity;
    for(let j=0;j<=SIDE;j++)for(let i=0;i<=SIDE;i++){
      const h=position[3*(base+j*n+i)+1];
      low=Math.min(low,h);high=Math.max(high,h);
    }
    const errors=stencils.map(t=>deviation(position,base,t));
    patches.push({base,low,high,errors,level:0,
      x0:position[base*3],x1:position[end*3],z0:position[base*3+2],z1:position[end*3+2]});
  }
  let count=target.length;
  return (eye:Eye,focalPixels:number,scale:number,tolerance:number)=>{
    let changed=false,finest=16,coarsest=1;
    for(const p of patches){
      const distance=Math.max(.01,Math.hypot(Math.max(0,p.x0-eye.x,eye.x-p.x1),
        Math.max(0,p.low*scale-eye.y,eye.y-p.high*scale),Math.max(0,p.z0-eye.z,eye.z-p.z1)));
      let level=0;
      if(tolerance>0){
        for(let k=steps.length-1;k>0;k--){
          // Hysteresis prevents rapid level changes at the same zoom boundary.
          const budget=tolerance*(k>p.level ? .85 : 1)*distance;
          if(p.errors[k]*scale*focalPixels<=budget){level=k;break;}
        }
      }
      finest=Math.min(finest,steps[level]);coarsest=Math.max(coarsest,steps[level]);
      if(level!==p.level){changed=true;p.level=level;}
    }
    if(changed){
      count=0;
      for(const p of patches){
        const indices=templates[p.level];
        for(let i=0;i<indices.length;i++)target[count++]=p.base+indices[i];
      }
    }
    return {count,changed,finest,coarsest};
  };
}

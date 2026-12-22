import assert from "node:assert/strict";
import { test } from "node:test";
import { terrainLod } from "../src/terrainLod.ts";

function grid(n:number){
  const position=new Float32Array(n*n*3);
  const indices=new Uint32Array((n-1)**2*6);
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){
    const offset=3*(y*n+x);
    position[offset]=2*x/(n-1)-1;
    position[offset+1]=x<=16?0:Math.sin(x*.7)*Math.sin(y*.63)*.08;
    position[offset+2]=2*y/(n-1)-1;
  }
  return {position,indices,select:terrainLod(n,position,indices)};
}

test("mixed detail has no interior open edges, inverted faces or missing area",()=>{
  const n=65,{position,indices,select}=grid(n);
  const before=position.slice();
  const result=select({x:.5,y:.2,z:0},500,1,3);
  assert.equal(result.finest,1);
  assert.equal(result.coarsest,16);
  const uses=new Map<number,number>();
  let area=0;
  for(let i=0;i<result.count;i+=3){
    const a=indices[i],b=indices[i+1],c=indices[i+2];
    const face=(b%n-a%n)*(Math.floor(c/n)-Math.floor(a/n))-(c%n-a%n)*(Math.floor(b/n)-Math.floor(a/n));
    assert.ok(face<0);
    area-=face/2;
    for(const [p,q] of [[a,b],[b,c],[c,a]]){
      const key=Math.min(p,q)*n*n+Math.max(p,q);
      uses.set(key,(uses.get(key)??0)+1);
    }
  }
  assert.equal(area,(n-1)**2);
  let boundary=0;
  for(const [key,count] of uses){
    if(count===2)continue;
    assert.equal(count,1);
    const a=Math.floor(key/(n*n)),b=key%(n*n);
    assert.ok((b-a===1&&(b<n||a>=n*(n-1)))||(b-a===n&&(a%n===0||a%n===n-1)));
    boundary++;
  }
  assert.equal(boundary,4*(n-1));
  assert.deepEqual(position,before);
});

test("zoom, vertical scale, viewport height and full-grid photo override",()=>{
  const n=65,{indices,select}=grid(n);
  const far={x:0,y:12,z:10},near={x:.7,y:.3,z:0};
  const coarse=select(far,200,1,3);
  assert.ok(coarse.count<indices.length/3);
  assert.equal(select(far,200,1,3).changed,false);
  assert.ok(select(near,200,1,3).count>coarse.count);
  select(far,200,1,3);
  assert.ok(select(far,200,10,3).count>coarse.count);
  assert.ok(select(far,2000,1,3).count>coarse.count);
  assert.equal(select(far,200,1,0).count,indices.length);
  assert.equal(select(far,200,1,3).count,coarse.count);
});

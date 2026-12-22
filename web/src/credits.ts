/** Source notices for the view, the photo and the exported picture, from the metadata the sources returned. The view
 *  has room for two lines, so the notices are balanced over them. Links stay in the metadata and the export. */
export function creditLines(metadata:(string|undefined)[]):string[] {
  const all=new Set<string>();
  for(const text of metadata){
    if(!text)continue;
    try {
      const credits:unknown=JSON.parse(text)?.credits;
      if(Array.isArray(credits))for(const c of credits)if(typeof c==="string"){
        const plain=c.replace(/\s*https?:\/\/\S+/g,"").trim();
        if(plain)all.add(plain);
      }
    } catch { all.add(text.trim()); }   // a hand-written credit
  }
  const list=[...all], total=list.join(" · ").length, first:string[]=[], second:string[]=[];
  let used=0;
  for(const c of list){
    if(!first.length||(!second.length&&used+c.length<=total*.6)){first.push(c);used+=c.length+3;}
    else second.push(c);
  }
  return [first,second].filter(l=>l.length).map(l=>l.join(" · "));
}

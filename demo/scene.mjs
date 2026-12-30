export function validateScene(s) {
  if(s.schema!==1 || s.units!=='m' || !s.camera || !Array.isArray(s.objects) || !s.materials) throw Error('Invalid scene');
  const ids=new Set();
  for(const o of s.objects){
    if(!o.id||ids.has(o.id)||!['box','sphere'].includes(o.type)||!s.materials[o.material]) throw Error('Invalid object ID/type/material');
    ids.add(o.id);
    for(const key of ['position','size']) if(!Array.isArray(o[key])||o[key].length!==3||!o[key].every(Number.isFinite)) throw Error('Invalid vector');
    if(o.size.some(n=>n<=0)) throw Error('Non-positive dimension');
  }
  return {objects:ids.size,structural:s.objects.filter(o=>o.structural).length,material_count:Object.keys(s.materials).length};
}
export function geometryBounds(s) {
  const mn=[Infinity,Infinity,Infinity],mx=[-Infinity,-Infinity,-Infinity];
  for(const o of s.objects) for(let j=0;j<3;j++){mn[j]=Math.min(mn[j],o.position[j]-o.size[j]/2);mx[j]=Math.max(mx[j],o.position[j]+o.size[j]/2);}
  return {min:mn,max:mx};
}
export function stageFlags(stage) {
  if(![1,2,3,4].includes(stage)) throw Error('Stage');
  return {reference:stage===1,plan:stage===1,clay:stage<=2,materials:stage>=3,editable:stage===4,orbit:stage>1};
}

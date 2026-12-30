import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {validateScene,geometryBounds,stageFlags} from '../demo/scene.mjs';
import * as THREE from '../demo/vendor/three.module.min.js';
const s=JSON.parse(readFileSync(new URL('../demo/scene.json',import.meta.url)));
assert.deepEqual(validateScene(s),{objects:12,structural:7,material_count:5});
assert.equal(geometryBounds(s).min[0],-4);assert.equal(geometryBounds(s).max[0],4);
for(let stage=1;stage<=4;stage++){const f=stageFlags(stage);assert.equal(f.reference,stage===1);assert.equal(f.clay,stage<=2);assert.equal(f.materials,stage>=3);assert.equal(f.editable,stage===4);}
let x=structuredClone(s);x.objects[0].size[0]=0;assert.throws(()=>validateScene(x));
x=structuredClone(s);x.objects[1].id=x.objects[0].id;assert.throws(()=>validateScene(x));
x=structuredClone(s);x.objects[0].material='absent';assert.throws(()=>validateScene(x));
const meshes=s.objects.map(o=>new THREE.Mesh(o.type==='box'?new THREE.BoxGeometry(1,1,1):new THREE.SphereGeometry(.5,24,16),new THREE.MeshStandardMaterial()));
assert.equal(meshes.length,12);assert.ok(meshes.every(m=>m.geometry.attributes.position.count>0));
console.log(JSON.stringify({scene_objects:12,structural:7,materials:5,stages:4,three_revision:THREE.REVISION,geometry_instances:meshes.length,status:'PASS',limitations:'Node scene/spec test, not WebGL browser render'}));

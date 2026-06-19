import base64
glb = open("body.glb","rb").read()
b64 = base64.b64encode(glb).decode()
print("glb b64 len", len(b64))

html = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Whole-body CT — bone & air</title>
<style>
  html,body{margin:0;height:100%;background:#0c0d10;color:#e6e6e6;font:13px/1.4 -apple-system,Segoe UI,Roboto,sans-serif;overflow:hidden}
  #c{position:fixed;inset:0;display:block}
  #panel{position:fixed;top:12px;left:12px;background:rgba(20,22,28,.82);backdrop-filter:blur(8px);
    border:1px solid #2a2e38;border-radius:10px;padding:12px 14px;min-width:200px;box-shadow:0 6px 24px rgba(0,0,0,.4)}
  #panel h1{font-size:13px;margin:0 0 8px;font-weight:600;letter-spacing:.2px}
  .row{display:flex;align-items:center;gap:8px;margin:7px 0}
  .row label{flex:1;cursor:pointer;user-select:none}
  .sw{width:11px;height:11px;border-radius:3px;display:inline-block;margin-right:6px;vertical-align:middle}
  input[type=range]{width:100%}
  .hint{color:#8a909c;font-size:11px;margin-top:10px;line-height:1.5}
  button{background:#222631;color:#e6e6e6;border:1px solid #333a47;border-radius:6px;padding:5px 9px;cursor:pointer;font-size:12px}
  button:hover{background:#2b3140}
  #loading{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;color:#9aa0ac}
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="loading">decoding volume…</div>
<div id="panel" style="display:none">
  <h1>Whole-body CT &mdash; bone &amp; air</h1>
  <div class="row"><input type="checkbox" id="boneOn" checked>
    <label for="boneOn"><span class="sw" style="background:#e6e1d2"></span>Bone (skeleton)</label></div>
  <div class="row"><input type="checkbox" id="airOn" checked>
    <label for="airOn"><span class="sw" style="background:#50a0ff"></span>Air (lungs, trachea, gut gas)</label></div>
  <div class="row"><label>Air opacity</label></div>
  <div class="row"><input type="range" id="airOp" min="0" max="100" value="38"></div>
  <div class="row"><label>Bone opacity</label></div>
  <div class="row"><input type="range" id="boneOp" min="10" max="100" value="100"></div>
  <div class="row" style="gap:6px">
    <button id="reset">Reset view</button>
    <button id="spin">Spin</button>
  </div>
  <div class="hint">Drag = rotate · scroll = zoom · right-drag = pan<br>
  TotalSegmentator s1397 labels · 3&nbsp;mm voxels · CC&nbsp;BY&nbsp;4.0</div>
</div>

<script type="importmap">
{ "imports": {
  "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
  "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
}}
</script>
<script type="module">
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const GLB_B64 = "__B64__";
function b64ToBuf(b64){const bin=atob(b64);const len=bin.length;const u=new Uint8Array(len);
  for(let i=0;i<len;i++)u[i]=bin.charCodeAt(i);return u.buffer;}

const renderer=new THREE.WebGLRenderer({canvas:document.getElementById('c'),antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight);
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x0c0d10);
const camera=new THREE.PerspectiveCamera(45,innerWidth/innerHeight,1,5000);
const controls=new OrbitControls(camera,renderer.domElement);
controls.enableDamping=true;controls.dampingFactor=.08;

scene.add(new THREE.HemisphereLight(0xffffff,0x404050,1.1));
const d1=new THREE.DirectionalLight(0xffffff,1.4);d1.position.set(1,2,1.5);scene.add(d1);
const d2=new THREE.DirectionalLight(0x88aaff,.6);d2.position.set(-1,-.5,-1);scene.add(d2);

let bone,air,spinning=false;
const loader=new GLTFLoader();
loader.parse(b64ToBuf(GLB_B64),'',(gltf)=>{
  const root=gltf.scene;
  root.traverse(o=>{
    if(!o.isMesh)return;
    const n=(o.name||'').toLowerCase();
    o.geometry.computeVertexNormals();
    if(n.includes('air')){
      air=o;
      o.material=new THREE.MeshStandardMaterial({color:0x50a0ff,transparent:true,opacity:.38,
        roughness:.5,metalness:0,depthWrite:false,side:THREE.DoubleSide});
    }else{
      bone=o;
      o.material=new THREE.MeshStandardMaterial({color:0xe6e1d2,roughness:.6,metalness:.02,side:THREE.DoubleSide});
    }
  });
  scene.add(root);

  // frame camera
  const box=new THREE.Box3().setFromObject(root);
  const size=box.getSize(new THREE.Vector3());
  const ctr=box.getCenter(new THREE.Vector3());
  controls.target.copy(ctr);
  const maxd=Math.max(size.x,size.y,size.z);
  home.set(ctr.x+maxd*0.15,ctr.y+size.y*0.1,ctr.z+maxd*1.5);
  camera.position.copy(home);
  homeTarget.copy(ctr);
  camera.near=maxd/200;camera.far=maxd*20;camera.updateProjectionMatrix();

  document.getElementById('loading').style.display='none';
  document.getElementById('panel').style.display='block';
});

const home=new THREE.Vector3(), homeTarget=new THREE.Vector3();
const $=id=>document.getElementById(id);
$('boneOn').onchange=e=>bone&&(bone.visible=e.target.checked);
$('airOn').onchange =e=>air &&(air.visible=e.target.checked);
$('airOp').oninput  =e=>air &&(air.material.opacity=e.target.value/100);
$('boneOp').oninput =e=>{if(!bone)return;const v=e.target.value/100;bone.material.opacity=v;bone.material.transparent=v<1;bone.material.depthWrite=v>=1;};
$('reset').onclick=()=>{camera.position.copy(home);controls.target.copy(homeTarget);};
$('spin').onclick=()=>spinning=!spinning;

addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);});
(function loop(){requestAnimationFrame(loop);
  if(spinning){const a=0.004;const p=camera.position.clone().sub(controls.target);
    p.applyAxisAngle(new THREE.Vector3(0,1,0),a);camera.position.copy(controls.target).add(p);}
  controls.update();renderer.render(scene,camera);})();
</script>
</body>
</html>'''
html = html.replace("__B64__", b64)
open("viewer.html","w").write(html)
print("wrote viewer.html", len(html), "bytes")

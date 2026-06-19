"use client";

import { useEffect, useRef } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

export default function Viewer({ src = "/body.glb", caption = "" }) {
  const mountRef = useRef(null);

  useEffect(() => {
    const mount = mountRef.current;
    if (!mount) return;

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(mount.clientWidth, mount.clientHeight);
    mount.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0c0d10);

    const camera = new THREE.PerspectiveCamera(
      45,
      mount.clientWidth / mount.clientHeight,
      1,
      5000
    );

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;

    scene.add(new THREE.HemisphereLight(0xffffff, 0x404050, 1.1));
    const d1 = new THREE.DirectionalLight(0xffffff, 1.4);
    d1.position.set(1, 2, 1.5);
    scene.add(d1);
    const d2 = new THREE.DirectionalLight(0x88aaff, 0.6);
    d2.position.set(-1, -0.5, -1);
    scene.add(d2);

    let raf = 0;
    let disposed = false;

    const loader = new GLTFLoader();
    loader.load(src, (gltf) => {
      if (disposed) return;
      const root = gltf.scene;
      root.traverse((o) => {
        if (!o.isMesh) return;
        o.geometry.computeVertexNormals();
        const name = (o.name || "").toLowerCase();
        if (name.includes("air")) {
          o.material = new THREE.MeshStandardMaterial({
            color: 0x50a0ff,
            roughness: 0.5,
            metalness: 0,
            side: THREE.DoubleSide,
          });
        } else {
          o.material = new THREE.MeshStandardMaterial({
            color: 0xe6e1d2,
            roughness: 0.6,
            metalness: 0.02,
            side: THREE.DoubleSide,
          });
        }
      });
      scene.add(root);

      const box = new THREE.Box3().setFromObject(root);
      const size = box.getSize(new THREE.Vector3());
      const ctr = box.getCenter(new THREE.Vector3());
      controls.target.copy(ctr);
      const maxd = Math.max(size.x, size.y, size.z);
      camera.position.set(ctr.x + maxd * 0.15, ctr.y + size.y * 0.1, ctr.z + maxd * 1.5);
      camera.near = maxd / 200;
      camera.far = maxd * 20;
      camera.updateProjectionMatrix();
    });

    const onResize = () => {
      if (!mount) return;
      camera.aspect = mount.clientWidth / mount.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(mount.clientWidth, mount.clientHeight);
    };
    window.addEventListener("resize", onResize);

    const loop = () => {
      raf = requestAnimationFrame(loop);
      controls.update();
      renderer.render(scene, camera);
    };
    loop();

    return () => {
      disposed = true;
      cancelAnimationFrame(raf);
      window.removeEventListener("resize", onResize);
      controls.dispose();
      renderer.dispose();
      if (renderer.domElement.parentNode === mount) {
        mount.removeChild(renderer.domElement);
      }
    };
  }, []);

  return (
    <div style={{ position: "fixed", inset: 0 }}>
      <div ref={mountRef} style={{ position: "absolute", inset: 0 }} />
      <div
        style={{
          position: "fixed",
          top: 16,
          left: 16,
          padding: "12px 14px",
          background: "rgba(20,22,28,0.82)",
          backdropFilter: "blur(8px)",
          border: "1px solid #2a2e38",
          borderRadius: 10,
          color: "#e6e6e6",
          font: "13px/1.4 -apple-system, Segoe UI, Roboto, sans-serif",
          boxShadow: "0 6px 24px rgba(0,0,0,0.4)",
          pointerEvents: "none",
          userSelect: "none",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 8, margin: "4px 0" }}>
          <span style={{ width: 12, height: 12, borderRadius: 3, background: "#e6e1d2", display: "inline-block" }} />
          <span>Bone</span>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 8, margin: "4px 0" }}>
          <span style={{ width: 12, height: 12, borderRadius: 3, background: "#50a0ff", display: "inline-block" }} />
          <span>Air</span>
        </div>
        {caption ? (
          <div style={{ marginTop: 8, color: "#8a909c", fontSize: 11 }}>{caption}</div>
        ) : null}
      </div>
    </div>
  );
}

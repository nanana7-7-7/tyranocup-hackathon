import { useRef, useEffect } from "react";
import * as THREE from "three";

export default function Gallary() {
    const containerRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        const container = containerRef.current;

        if (!container) return;

        // シーンの作成
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0xeeeeee);

        // カメラの作成
        const camera = new THREE.PerspectiveCamera(
            75,
            window.innerWidth / window.innerHeight,
            0.1,
            1000
        );

        camera.position.set(0, 0, 5);

        // レンダラの作成
        const renderer = new THREE.WebGLRenderer({
            antialias: true,
        });

        container.appendChild(renderer.domElement);

        // 立方体の作成
        const geometry = new THREE.BoxGeometry(1, 1, 1);

        const material = new THREE.MeshBasicMaterial({ 
            color: 0x3498db,
        });

        const cube = new THREE.Mesh(geometry, material);

        scene.add(cube);

        // アニメーション
        const animate = () => {
            cube.rotation.x += 0.01;
            cube.rotation.y += 0.01;

            renderer.render(scene, camera);
        };

        renderer.setAnimationLoop(animate);

        // 終了処理
        return () => {
            renderer.setAnimationLoop(null);

            geometry.dispose();
            material.dispose();
            renderer.dispose();

            container.removeChild(renderer.domElement);
        };
    }, []);

    return <div ref={containerRef} />;
}
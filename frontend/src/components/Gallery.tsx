import { useRef, useEffect } from "react";
import * as THREE from "three";

export default function Gallery() {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const container = containerRef.current;

    if (!container) return;

    // シーン
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xeeeeee);

    // カメラ
    const camera = new THREE.PerspectiveCamera(
      75,
      window.innerWidth / window.innerHeight,
      0.1,
      1000
    );

    camera.position.set(0, 1.7, 8);
    camera.lookAt(0, 1.7, 0);

    // レンダラ
    const renderer = new THREE.WebGLRenderer({
      antialias: true,
    });

    renderer.setSize(window.innerWidth, window.innerHeight);
    container.appendChild(renderer.domElement);

    // 美術館のサイズ
    const ROOM_WIDTH = 12;
    const ROOM_HEIGHT = 4;
    const ROOM_DEPTH = 20;
    const WALL_THICKNESS = 0.2;

    // 材質
    const floorMaterial = new THREE.MeshStandardMaterial({
      color: 0x8b7355,
      roughness: 0.8,
    });

    const wallMaterial = new THREE.MeshStandardMaterial({
      color: 0xf5f5f5,
      roughness: 0.9,
    });

    const ceilingMaterial = new THREE.MeshStandardMaterial({
      color: 0xffffff,
    });

    // 直方体を作成する関数
    const createBox = (
      width: number,
      height: number,
      depth: number,
      x: number,
      y: number,
      z: number,
      material: THREE.Material
    ) => {
      const geometry = new THREE.BoxGeometry(
        width,
        height,
        depth
      );

      const mesh = new THREE.Mesh(geometry, material);

      mesh.position.set(x, y, z);

      scene.add(mesh);

      return mesh;
    };

    // 床
    createBox(
      ROOM_WIDTH, 0.2, ROOM_DEPTH,
      0, -0.1, 0,
      floorMaterial
    );

    // 天井
    createBox(
      ROOM_WIDTH, 0.2, ROOM_DEPTH,
      0, ROOM_HEIGHT + 0.1, 0,
      ceilingMaterial
    );

    // 奥の壁
    createBox(
      ROOM_WIDTH, ROOM_HEIGHT, WALL_THICKNESS,
      0, ROOM_HEIGHT / 2, -ROOM_DEPTH / 2,
      wallMaterial
    );

    // 手前の壁
    createBox(
      ROOM_WIDTH, ROOM_HEIGHT, WALL_THICKNESS,
      0, ROOM_HEIGHT / 2, ROOM_DEPTH / 2,
      wallMaterial
    );

    // 左の壁
    createBox(
      WALL_THICKNESS, ROOM_HEIGHT, ROOM_DEPTH,
      -ROOM_WIDTH / 2, ROOM_HEIGHT / 2, 0,
      wallMaterial
    );

    // 右の壁
    createBox(
      WALL_THICKNESS, ROOM_HEIGHT, ROOM_DEPTH,
      ROOM_WIDTH / 2, ROOM_HEIGHT / 2, 0,
      wallMaterial
    );

    // 環境光
    const ambientLight = new THREE.AmbientLight(
      0xffffff,
      0.8
    );

    scene.add(ambientLight);

    // 天井の照明
    for (let z = -8; z <= 8; z += 4) {
      const light = new THREE.PointLight(
        0xffffff,
        30,
        12
      );

      light.position.set(0, 3.7, z);

      scene.add(light);
    }

    // ウィンドウサイズ変更への対応
    const handleResize = () => {
      camera.aspect =
        window.innerWidth / window.innerHeight;

      camera.updateProjectionMatrix();

      renderer.setSize(
        window.innerWidth,
        window.innerHeight
      );
    };

    window.addEventListener("resize", handleResize);

    // 描画処理
    const animate = () => {
      renderer.render(scene, camera);
    };

    renderer.setAnimationLoop(animate);

    // 終了処理
    return () => {
      renderer.setAnimationLoop(null);

      window.removeEventListener("resize", handleResize);

      scene.traverse((object) => {
        if (object instanceof THREE.Mesh) {
          object.geometry.dispose();
        }
      });

      floorMaterial.dispose();
      wallMaterial.dispose();
      ceilingMaterial.dispose();

      renderer.dispose();
      container.removeChild(renderer.domElement);
    };
  }, []);

  return <div className="gallery" ref={containerRef} />;
}
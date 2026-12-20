import { useRef, useEffect } from "react";
import * as THREE from "three";
import { PointerLockControls } from "three/addons/controls/PointerLockControls.js";
import { createArtwork } from "../utils/createArtwors";
import { fetchDrawings } from "../api/drawings";

import { getArtworkPositions } from "../utils/artworkPositions";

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

    const controls = new PointerLockControls(
      camera,
      renderer.domElement
    );

    const handleClick = () => {
      controls.lock();
    };

    renderer.domElement.addEventListener(
      "click",
      handleClick
    );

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

    // 通信の中断を管理
    const abortController = new AbortController();

    // 作品の配置座標
    const artworkPositions = getArtworkPositions();

    // 作品の取得・展示
    const loadArtworks = async () => {
      try {
        const drawings = await fetchDrawings(
          abortController.signal
        );

        if (abortController.signal.aborted) return;

        const count = Math.min(
          drawings.length,
          artworkPositions.length
        );

        for (let i = 0; i < count; i++) {
          const drawing = drawings[i];
          const position = artworkPositions[i];

          const artwork = createArtwork(
            drawing.image_url,
            position.x,
            position.y,
            position.z,
            position.rotationY
          );

          scene.add(artwork);
        }

        console.log(`${count}件の作品を展示しました`);
      } catch (error) {
        if (abortController.signal.aborted) return;

        console.error("作品の取得に失敗しました", error);
      }
    };

    loadArtworks();
    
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

    // キーボードの入力状態
    const keys = {
      forward: false,
      backward: false,
      left: false,
      right: false,
    };

    // キー入力開始
    const handleKeyDown = (event: KeyboardEvent) => {
      switch (event.code) {
        case "KeyW":
          keys.forward = true;
          break;

        case "KeyS":
          keys.backward = true;
          break;
        
        case "KeyA":
          keys.left = true;
          break;
        
        case "KeyD":
          keys.right = true;
          break;
      }
    };

    // キー入力終了
    const handleKeyUp = (event: KeyboardEvent) => {
      switch (event.code) {
        case "KeyW":
          keys.forward = false;
          break;

        case "KeyS":
          keys.backward = false;
          break;
        
        case "KeyA":
          keys.left = false;
          break;
        
        case "KeyD":
          keys.right = false;
          break;
      }
    };

    // 入力状態のリセット
    const resetKeys = () => {
      keys.forward = false;
      keys.backward = false;
      keys.left = false;
      keys.right = false;
    };

    window.addEventListener("keydown", handleKeyDown);
    window.addEventListener("keyup", handleKeyUp);
    window.addEventListener("blur", resetKeys);
    controls.addEventListener("unlock", resetKeys);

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

    // 移動速度(1秒当たりの移動距離)
    const MOVE_SPEED = 4;

    // 壁との最低距離
    const PLAYER_RADIUS = 0.3;

    // 前回の描画時刻
    let previousTime = performance.now();

    // 描画処理
    const animate = () => {
      const currentTime = performance.now();

      const delta = Math.min(
        (currentTime - previousTime) / 1000,
        0.05
      );

      previousTime = currentTime;

      if (controls.isLocked) {
        //移動方向の計算
        const forward = Number(keys.forward) - Number(keys.backward);

        const right = Number(keys.right) - Number(keys.left);

        // 斜め移動の速度補正
        const length = Math.hypot(forward, right);

        if (length > 0) {
          controls.moveForward(
            (forward / length) * MOVE_SPEED * delta
          );

          controls.moveRight(
            (right / length) * MOVE_SPEED * delta
          );
        }

        // 壁のすり抜け防止
        const limitX = ROOM_WIDTH / 2 - WALL_THICKNESS / 2 - PLAYER_RADIUS;

        const limitZ = ROOM_DEPTH / 2 - WALL_THICKNESS / 2 - PLAYER_RADIUS;

        camera.position.x = THREE.MathUtils.clamp(
          camera.position.x,
          -limitX,
          limitX
        );

        camera.position.z = THREE.MathUtils.clamp(
          camera.position.z,
          -limitZ,
          limitZ
        );

        // カメラの高さを固定
        camera.position.y = 1.7;
      }

      renderer.render(scene, camera);
    };

    renderer.setAnimationLoop(animate);
      
    // 終了処理
    return () => {
      abortController.abort();

      renderer.setAnimationLoop(null);

      window.removeEventListener("resize", handleResize);

      const materials = new Set<THREE.Material>();
      const textures = new Set<THREE.Texture>();

      scene.traverse((object) => {
        if (object instanceof THREE.Mesh) {
          object.geometry.dispose();

          const meshMaterials = Array.isArray(object.material)
            ? object.material
            : [object.material];

          for (const material of meshMaterials) {
            materials.add(material);

            if (
              material instanceof THREE.MeshBasicMaterial ||
              material instanceof THREE.MeshStandardMaterial
            ) {
              if (material.map) {
                textures.add(material.map);
              }
            }
          }
        }
      });

      textures.forEach((texture) => texture.dispose());
      materials.forEach((material) => material.dispose());
      
      window.removeEventListener("keydown", handleKeyDown);
      window.removeEventListener("keyup", handleKeyUp);
      window.removeEventListener("blur", resetKeys);

      renderer.domElement.removeEventListener(
        "click",
        handleClick
      );

      controls.removeEventListener("unlock", resetKeys);

      if (controls.isLocked) {
        controls.unlock();
      }

      controls.dispose();
      
      renderer.dispose();
      container.removeChild(renderer.domElement);
    };
  }, []);

  return <div className="gallery" ref={containerRef} />;
}
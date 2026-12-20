import * as THREE from "three";
import { createArtworkLabel } from "./createArtworkLabel";

export function createArtwork(
    imageUrl: string,
    x: number,
    y: number,
    z: number,
    rotationY: number = 0,
    title: string = "無題",
    predictedLabel: string | null = null
) {
    const ARTWORK_SIZE = 1.8;
    const FRAME_WIDTH = 0.08;
    const FRAME_DEPTH = 0.08;

    // 作品全体を管理するグループ
    const group = new THREE.Group();

    // 画像の読み込み
    const textureLoader = new THREE.TextureLoader();
    const texture = textureLoader.load(imageUrl);

    texture.colorSpace = THREE.SRGBColorSpace;

    // 作品画像
    const artworkGeometry = new THREE.PlaneGeometry(
        ARTWORK_SIZE,
        ARTWORK_SIZE
    );

    const artworkMaterial = new THREE.MeshBasicMaterial({
        map: texture,
    });

    const artwork = new THREE.Mesh(
        artworkGeometry,
        artworkMaterial
    );

    artwork.position.z = FRAME_DEPTH / 2 + 0.001;

    group.add(artwork);

    // 額縁
    const frameGeometry = new THREE.BoxGeometry(
        ARTWORK_SIZE + FRAME_WIDTH * 2,
        ARTWORK_SIZE + FRAME_WIDTH * 2,
        FRAME_DEPTH
    );

    const frameMaterial = new THREE.MeshStandardMaterial({
        color: 0x38271b,
        roughness: 0.7,
    });

    const frame = new THREE.Mesh(
        frameGeometry,
        frameMaterial
    );

    group.add(frame);

    // 説明プレート
    const label = createArtworkLabel(
        title,
        predictedLabel
    );

    // 説明プレートの位置
    label.position.set(
        0,
        -1.3,
        FRAME_DEPTH / 2 + 0.001
    );

    group.add(label);
    
    // 作品全体の位置と向き
    group.position.set(x, y, z);
    group.rotation.y = rotationY;

    return group;
}
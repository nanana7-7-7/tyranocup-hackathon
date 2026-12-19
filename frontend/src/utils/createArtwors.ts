import * as THREE from "three";

export function createArtwork(
    imageUrl: string,
    x: number,
    y: number,
    z: number,
    rotationY: number = 0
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

    // 作品全体の位置と向き
    group.position.set(x, y, z);
    group.rotation.y = rotationY;

    return group;
}
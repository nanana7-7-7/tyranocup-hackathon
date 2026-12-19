interface ArtworkPosition {
  x: number;
  y: number;
  z: number;
  rotationY: number;
}

export function getArtworkPositions(): ArtworkPosition[] {
  const positions: ArtworkPosition[] = [];

  // 奥の壁
  for (let x = -3; x <= 3; x += 3) {
    positions.push({
      x: x,
      y: 2,
      z: -9.8,
      rotationY: 0,
    });
  }

  // 左の壁
  for (let z = -7.5; z <= 7.5; z += 3) {
    positions.push({
      x: -5.8,
      y: 2,
      z: z,
      rotationY: Math.PI / 2,
    });
  }

  // 右の壁
  for (let z = -7.5; z <= 7.5; z += 3) {
    positions.push({
      x: 5.8,
      y: 2,
      z: z,
      rotationY: -Math.PI / 2,
    });
  }

  // 手前の壁
  for (let x = -3; x <= 3; x += 3) {
    positions.push({
      x: x,
      y: 2,
      z: 9.8,
      rotationY: Math.PI,
    });
  }

  return positions;
}
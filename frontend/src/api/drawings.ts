import type { Drawing } from "../types/Drawing";

// 作品一覧を取得
export async function fetchDrawings(
  signal?: AbortSignal
): Promise<Drawing[]> {
  const response = await fetch("/api/drawings/", {
    signal,
  });

  if (!response.ok) {
    throw new Error(
      `Failed to fetch drawings: ${response.status}`
    );
  }

  const drawings: Drawing[] = await response.json();

  return drawings;
}

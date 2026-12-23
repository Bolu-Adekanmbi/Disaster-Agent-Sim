export interface Bounds {
  west: number;
  south: number;
  east: number;
  north: number;
}

type Position = [longitude: number, latitude: number];

export interface Scene {
  type: 'Feature';
  bbox: [west: number, south: number, east: number, north: number];
  properties: { name: string };
  geometry: { type: 'Polygon'; coordinates: Position[][] };
}

export interface Place {
  label: string;
  lat: number;
  lon: number;
}

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch('/api' + path, options);
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const message = typeof body?.detail === 'string' ? body.detail : 'The request could not be completed.';
    throw new ApiError(response.status, message);
  }
  return response.json();
}

export const listScenes = () => request<Scene[]>('/scenes');
export const saveScene = (name: string, bounds: Bounds, replace: boolean) =>
  request<Scene>('/scenes', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, bounds, replace }),
  });
export const searchStatus = () => request<{ configured: boolean }>('/search/status');
export const findPlaces = (query: string, mode: 'search' | 'autocomplete', signal: AbortSignal) =>
  request<Place[]>('/search?' + new URLSearchParams({ q: query, mode }), { signal });

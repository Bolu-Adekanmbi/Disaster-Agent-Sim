import { useEffect, useRef } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import type { Bounds, Place } from './api';

const placeZoom = 30;
const worldLimits = L.latLngBounds([-85.05112878, -180], [85.05112878, 180]);
const rectangleStyle = { color: '#174a9a', fillColor: '#378afa', fillOpacity: 0.25, weight: 2, interactive: false };

export function leafletBounds(bounds: Bounds) {
  return L.latLngBounds([bounds.south, bounds.west], [bounds.north, bounds.east]);
}

export type MapView = { place: Place; } | { bounds: Bounds; };

export function SceneMap({ drawing, selection, view, onDraw }: {
  drawing: boolean;
  selection: Bounds | null;
  view: MapView | null;
  onDraw: (bounds: Bounds) => void;
}) {
  const container = useRef<HTMLDivElement>(null);
  const map = useRef<L.Map | null>(null);
  const label = drawing ? 'Draw scene on map' : 'Interactive map';

  useEffect(() => {
    const node = container.current!;
    const instance = L.map(node, {
      minZoom: 2, maxZoom: 19, maxBounds: worldLimits, maxBoundsViscosity: 1,
    }).setView([39.7596, -121.6219], 13);
    map.current = instance;
    L.tileLayer(import.meta.env.VITE_MAP_TILE_URL || 'https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      noWrap: true,
      bounds: worldLimits,
      referrerPolicy: 'strict-origin-when-cross-origin',
      attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    }).addTo(instance);
    const observer = new ResizeObserver(() => instance.invalidateSize({ pan: false }));
    observer.observe(node);
    return () => {
      observer.disconnect();
      instance.remove();
      map.current = null;
    };
  }, []);

  useEffect(() => {
    if (!selection || !map.current) return;
    const layer = L.rectangle(leafletBounds(selection), rectangleStyle).addTo(map.current);
    return () => { layer.remove(); };
  }, [selection]);

  useEffect(() => {
    if (!view || !map.current) return;
    if ('place' in view) map.current.setView([view.place.lat, view.place.lon], placeZoom, { animate: false });
    else map.current.fitBounds(leafletBounds(view.bounds), { padding: [32, 32], maxZoom: 19, animate: false });
  }, [view]);

  useEffect(() => {
    if (!drawing || !map.current || !container.current) return;
    const instance = map.current;
    const node = container.current;
    instance.dragging.disable();
    instance.touchZoom.disable();
    instance.doubleClickZoom.disable();
    instance.boxZoom.disable();
    let start: L.LatLng | undefined;
    let startPoint: L.Point | undefined;
    let pointer: number | undefined;
    let preview: L.Rectangle | undefined;

    function point(event: PointerEvent) {
      const raw = instance.mouseEventToContainerPoint(event);
      const size = instance.getSize();
      return L.point(Math.max(0, Math.min(size.x, raw.x)), Math.max(0, Math.min(size.y, raw.y)));
    }

    function coordinate(position: L.Point) {
      const current = instance.containerPointToLatLng(position);
      return L.latLng(Math.max(-85.05112878, Math.min(85.05112878, current.lat)),
        Math.max(-180, Math.min(180, current.lng)));
    }

    function begin(event: PointerEvent) {
      if (pointer !== undefined || event.button !== 0 || (event.target as Element).closest('.leaflet-control')) return;
      event.preventDefault();
      event.stopPropagation();
      pointer = event.pointerId;
      startPoint = point(event);
      start = coordinate(startPoint);
      node.setPointerCapture(pointer);
    }

    function move(event: PointerEvent) {
      if (!start || pointer !== event.pointerId) return;
      const bounds = L.latLngBounds(start, coordinate(point(event)));
      if (preview) preview.setBounds(bounds);
      else preview = L.rectangle(bounds, rectangleStyle).addTo(instance);
    }

    function reset() {
      if (pointer !== undefined && node.hasPointerCapture(pointer)) node.releasePointerCapture(pointer);
      pointer = undefined;
      start = undefined;
      startPoint = undefined;
      preview?.remove();
      preview = undefined;
    }

    function finish(event: PointerEvent) {
      if (pointer !== event.pointerId || !start || !startPoint) return;
      const end = point(event);
      const bounds = L.latLngBounds(start, coordinate(end));
      const moved = startPoint.distanceTo(end) >= 5;
      reset();
      if (moved && bounds.getWest() < bounds.getEast() && bounds.getSouth() < bounds.getNorth()) {
        onDraw({ west: bounds.getWest(), south: bounds.getSouth(), east: bounds.getEast(), north: bounds.getNorth() });
      }
    }

    node.addEventListener('pointerdown', begin, true);
    node.addEventListener('pointermove', move);
    node.addEventListener('pointerup', finish);
    node.addEventListener('pointercancel', reset);
    node.addEventListener('lostpointercapture', reset);
    return () => {
      node.removeEventListener('pointerdown', begin, true);
      node.removeEventListener('pointermove', move);
      node.removeEventListener('pointerup', finish);
      node.removeEventListener('pointercancel', reset);
      node.removeEventListener('lostpointercapture', reset);
      reset();
      instance.dragging.enable();
      instance.touchZoom.enable();
      instance.doubleClickZoom.enable();
      instance.boxZoom.enable();
    };
  }, [drawing, onDraw]);

  // Keep className stable so React preserves the classes Leaflet adds to this node.
  return <div ref={container} className="map" data-drawing={drawing} aria-label={label} role="region" />;
}

import { useCallback, useEffect, useState, type FormEvent } from 'react';
import { createRoot } from 'react-dom/client';
import { ApiError, listScenes, saveScene, type Bounds, type Scene } from './api';
import { PlaceSearch } from './PlaceSearch';
import { SceneMap, type MapView } from './SceneMap';
import './style.css';

const debounceSetting = Number(import.meta.env.VITE_SEARCH_DEBOUNCE_MS ?? 300);
const debounceMs = Number.isFinite(debounceSetting) && debounceSetting >= 0 ? debounceSetting : 300;

function App() {
  const [scenes, setScenes] = useState<Scene[]>([]);
  const [selection, setSelection] = useState<Bounds | null>(null);
  const [view, setView] = useState<MapView | null>(null);
  const [drawing, setDrawing] = useState(false);
  const [editing, setEditing] = useState(false);
  const [name, setName] = useState('');
  const [busy, setBusy] = useState(false);
  const [duplicate, setDuplicate] = useState(false);
  const [message, setMessage] = useState('');
  const [listError, setListError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    listScenes().then(setScenes).catch(() => {
      setListError('Saved scenes could not be loaded. Check that the local API is running.');
    }).finally(() => setLoading(false));
  }, []);

  const onDraw = useCallback((bounds: Bounds) => {
    setSelection(bounds);
    setDrawing(false);
    setEditing(true);
  }, []);

  function clear() {
    setSelection(null);
    setDrawing(false);
    setEditing(false);
    setName('');
    setDuplicate(false);
    setMessage('');
  }

  function reopen(scene: Scene) {
    clear();
    const [west, south, east, north] = scene.bbox;
    const bounds = { west, south, east, north };
    setSelection(bounds);
    setView({ bounds });
    setMessage(`Showing ${scene.properties.name}.`);
  }

  async function save(replace = false) {
    if (!selection || !name.trim() || busy) return;
    setBusy(true);
    setMessage('');
    try {
      await saveScene(name.trim(), selection, replace);
      setEditing(false);
      setDuplicate(false);
      setMessage(`Saved ${name.trim()}.`);
      try {
        setScenes(await listScenes());
        setListError('');
      } catch {
        setListError('Scene saved. Reload the page to refresh the saved scenes list.');
      }
    } catch (error) {
      if (error instanceof ApiError && error.status === 409) setDuplicate(true);
      else setMessage(error instanceof Error ? error.message : 'Could not save the scene.');
    } finally {
      setBusy(false);
    }
  }

  function submit(event: FormEvent) {
    event.preventDefault();
    void save();
  }

  return <main>
    <header><h1>Disaster Agent Sim</h1></header>
    <div className="layout">
      <section className="workspace" aria-label="Scene workspace">
        <PlaceSearch debounceMs={debounceMs} onPlace={place => setView({ place })} />
        <div className="toolbar">
          <button disabled={busy} aria-pressed={drawing} onClick={() => {
            if (drawing) setDrawing(false);
            else { clear(); setDrawing(true); }
          }}>{drawing ? 'Cancel drawing' : 'Draw rectangle'}</button>
          <button className="secondary" disabled={!selection || busy} onClick={clear}>Clear selection</button>
          {drawing && <span role="status">Drag between opposite corners.</span>}
        </div>
        <SceneMap drawing={drawing} selection={selection} view={view} onDraw={onDraw} />
        <div className="map-footer"><a href="https://www.openstreetmap.org/fixthemap">Report a map issue</a></div>
        {editing && <form className="save-panel" onSubmit={submit}>
          <label htmlFor="scene-name">Scene name</label>
          <div className="input-row">
            <input id="scene-name" value={name} maxLength={100} disabled={busy} onChange={event => {
              setName(event.target.value);
              setDuplicate(false);
              setMessage('');
            }} />
            <button disabled={busy || !name.trim() || duplicate}>Save</button>
          </div>
          {duplicate && <div className="conflict">
            <p role="alert">A scene with this name already exists. Enter a different name or replace the saved boundary.</p>
            <button type="button" className="secondary" disabled={busy} onClick={() => void save(true)}>Replace existing scene</button>
          </div>}
        </form>}
        {message && <p role="status">{message}</p>}
      </section>
      <aside aria-labelledby="saved-title">
        <h2 id="saved-title">Saved scenes</h2>
        {listError ? <p role="alert">{listError}</p> : loading ? <p>Loading scenes…</p> :
          scenes.length === 0 && <p>Draw and save a rectangle to add a scene.</p>}
        <ul className="scene-list">
          {scenes.map(scene => {
            const [west, south, east, north] = scene.bbox;
            return <li key={scene.properties.name}><button disabled={busy} onClick={() => reopen(scene)}>
              <strong>{scene.properties.name}</strong>
              <span>Lat {((south + north) / 2).toFixed(5)} · Lon {((west + east) / 2).toFixed(5)}</span>
            </button></li>;
          })}
        </ul>
      </aside>
    </div>
  </main>;
}

createRoot(document.getElementById('root')!).render(<App />);

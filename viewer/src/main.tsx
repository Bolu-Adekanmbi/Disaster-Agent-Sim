import { useCallback, useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { getState, step, type WorldState } from './api';
import './style.css';

function App() {
  const [world, setWorld] = useState<WorldState | null>(null);
  const [running, setRunning] = useState(false);
  const [busy, setBusy] = useState(false);
  const [interval, setIntervalValue] = useState('0.5');
  const [error, setError] = useState('');
  const inFlight = useRef(false);

  useEffect(() => { getState().then(setWorld).catch((e: Error) => setError(e.message)); }, []);
  const advance = useCallback(async () => {
    if (inFlight.current) return;
    inFlight.current = true;
    setBusy(true);
    try { const state = await step(); setWorld(state); if (state.complete) setRunning(false); setError(''); }
    catch (e) { setError(e instanceof Error ? e.message : 'Request failed'); setRunning(false); }
    finally { inFlight.current = false; setBusy(false); }
  }, []);
  const seconds = Number(interval);
  const validInterval = interval.trim() !== '' && Number.isFinite(seconds) && seconds > 0;
  useEffect(() => {
    if (!running || !validInterval || busy) return;
    const timer = window.setTimeout(advance, seconds * 1000);
    return () => window.clearTimeout(timer);
  }, [running, validInterval, seconds, busy, advance]);

  return <main>
    <header><h1>Wildfire viewer</h1></header>
    <section className="panel" aria-label="Simulation controls">
      <div className="status"><div><span>WORLD</span><strong>{world?.name ?? 'Loading…'}</strong></div><div><span>TURN</span><strong aria-live="polite">{world?.turn ?? '—'}</strong></div></div>
      <div className="controls"><button onClick={advance} disabled={!world || world.complete || running || busy}>Step</button><button onClick={() => setRunning(true)} disabled={!world || world.complete || running || busy || !validInterval}>Run</button><button className="secondary" onClick={() => setRunning(false)} disabled={!running}>Pause</button><label>Interval (seconds)<input type="number" min="0.01" step="0.1" value={interval} onChange={e => setIntervalValue(e.target.value)} /></label></div>
      {!validInterval && <p className="error">Enter an interval greater than zero.</p>}
      {error && <p className="error" role="alert">{error} — check that the API is running.</p>}
    </section>
    <section className="panel map-panel" aria-label="World map"><div className="map-heading"><h2>World map</h2><div className="legend"><span><i className="swatch empty" />Clear</span><span><i className="swatch fire" />Fire</span><span><i className="swatch truck" />Truck</span><span><i className="swatch burned" />Burned</span></div></div>
      {world && <div className="map-scroll"><div className="grid" role="grid" aria-label={`${world.name}, turn ${world.turn}`} style={{ gridTemplateColumns: `repeat(${world.grid[0]?.length ?? 0}, 1fr)` }}>{world.grid.flatMap((row, r) => row.map((cell, c) => { const kind = cell === 'f' ? 'fire' : cell === 'T' ? 'truck' : cell === 'x' ? 'burned' : cell === ' ' || cell === '=' ? 'empty' : 'other'; return <div role="gridcell" aria-label={`Row ${r + 1}, column ${c + 1}: ${kind === 'other' ? cell : kind}`} title={`Row ${r + 1}, column ${c + 1}: ${kind === 'other' ? cell : kind}`} className={`cell ${kind}`} key={`${r}-${c}`}>{kind === 'truck' ? 'T' : kind === 'other' ? cell : ''}</div>; }))}</div></div>}
    </section>
  </main>;
}

createRoot(document.getElementById('root')!).render(<App />);

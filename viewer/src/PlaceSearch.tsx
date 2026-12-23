import { useEffect, useRef, useState, type FormEvent } from 'react';
import { findPlaces, searchStatus, type Place } from './api';

export function PlaceSearch({ onPlace, debounceMs = 300 }: {
  onPlace: (place: Place) => void;
  debounceMs?: number;
}) {
  const [query, setQuery] = useState('');
  const [configured, setConfigured] = useState(false);
  const [results, setResults] = useState<Place[]>([]);
  const [message, setMessage] = useState('');
  const timer = useRef<number | undefined>(undefined);
  const active = useRef<{ controller: AbortController; mode: string } | null>(null);

  function cancel() {
    window.clearTimeout(timer.current);
    active.current?.controller.abort();
    active.current = null;
  }

  useEffect(() => {
    let mounted = true;
    searchStatus().then(({ configured }) => {
      if (!mounted) return;
      setConfigured(configured);
      if (!configured) setMessage('Add a LocationIQ token to the backend .env to enable search.');
    }).catch(() => {
      if (mounted) setMessage('Place search is unavailable. Check that the local API is running.');
    });
    return () => { mounted = false; cancel(); };
  }, []);

  function choose(place: Place) {
    cancel();
    setQuery(place.label);
    setResults([]);
    setMessage('');
    onPlace(place);
  }

  async function lookup(value: string, mode: 'search' | 'autocomplete') {
    const controller = new AbortController();
    active.current = { controller, mode };
    setResults([]);
    setMessage('Searching…');
    try {
      const places = await findPlaces(value, mode, controller.signal);
      if (controller.signal.aborted) return;
      if (mode === 'search' && places.length === 1) {
        choose(places[0]);
        return;
      }
      setResults(places);
      setMessage(places.length ? '' : 'No places found.');
    } catch (error) {
      if (!controller.signal.aborted) {
        setMessage(error instanceof Error ? error.message : 'Place search is unavailable.');
      }
    } finally {
      if (active.current?.controller === controller) active.current = null;
    }
  }

  function change(value: string) {
    cancel();
    setQuery(value);
    setResults([]);
    setMessage('');
    if (value.replace(/\s/g, '').length >= 3) {
      timer.current = window.setTimeout(() => void lookup(value.trim(), 'autocomplete'), debounceMs);
    }
  }

  function submit(event: FormEvent) {
    event.preventDefault();
    if (!configured || !query.trim() || active.current?.mode === 'search') return;
    cancel();
    void lookup(query.trim(), 'search');
  }

  return <section className="search" aria-label="Place search">
    <form onSubmit={submit}>
      <label htmlFor="place-query">Find a place</label>
      <div className="input-row">
        <input id="place-query" value={query} maxLength={200} autoComplete="off"
          placeholder="City, landmark, or address" disabled={!configured}
          onChange={event => change(event.target.value)} />
        <button disabled={!configured || !query.trim()}>Search</button>
      </div>
    </form>
    {message && <p role="status">{message}</p>}
    {results.length > 0 && <ul className="results" aria-label="Places">
      {results.map((place, index) => <li key={index}>
        <button onClick={() => choose(place)}>{place.label}</button>
      </li>)}
    </ul>}
    <a className="provider" href="https://locationiq.com">Search by LocationIQ.com</a>
  </section>;
}

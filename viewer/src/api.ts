export interface WorldState { name: string; grid: string[][]; turn: number; complete: boolean }

async function request(path: string, method = 'GET'): Promise<WorldState> {
  const response = await fetch(path, { method });
  if (!response.ok) throw new Error(`API request failed (${response.status})`);
  return response.json() as Promise<WorldState>;
}
export const getState = () => request('/api/state');
export const step = () => request('/api/step', 'POST');

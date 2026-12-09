import tempfile
import unittest
from pathlib import Path

import httpx

from scene import World
from viewer_api import create_app
from moves import LEFT, RIGHT, Move, Suppress


class ViewerApiTests(unittest.IsolatedAsyncioTestCase):
    async def test_generated_world_and_steps(self):
        client = httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app()), base_url="http://test")
        initial = (await client.get('/api/state')).json()
        self.assertEqual(initial['turn'], 0)
        self.assertEqual((len(initial['grid']), len(initial['grid'][0])), (10, 20))
        self.assertEqual(sum(row.count('T') for row in initial['grid']), 3)
        self.assertGreater(sum(row.count('f') for row in initial['grid']), 0)
        for turn in (1, 2):
            response = await client.post('/api/step')
            self.assertEqual(response.status_code, 200)
            state = response.json()
            self.assertEqual(state['turn'], turn)
            self.assertEqual(sum(row.count('T') for row in state['grid']), 3)
        self.assertEqual((await client.get('/api/state')).json()['turn'], 2)

    async def test_loaded_world_spreads_through_api(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'world.csv'
            path.write_text('f,T\n ,f\n', encoding='utf-8')
            app = create_app(World('Loaded', path), seed=42, fire_spread_probability=1)
            app.state.simulator.truck_agent.next_moves = lambda world: [Move(LEFT, subject_id='truck-1')]
            client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://test')
            self.assertEqual((await client.post('/api/step')).json(), {
                'name': 'Loaded', 'grid': [['f', 'T'], ['f', 'f']], 'turn': 1, 'complete': False,
            })

    async def test_instances_are_independent(self):
        first, second = httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app()), base_url="http://test"), httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app()), base_url="http://test")
        await first.post('/api/step')
        self.assertEqual((await second.get('/api/state')).json()['turn'], 0)

    async def test_step_displays_truck_movement(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'world.csv'
            path.write_text('f,T, \n', encoding='utf-8')
            app = create_app(World('Loaded', path), fire_spread_probability=1)
            app.state.simulator.truck_agent.next_moves = lambda world: [Move(RIGHT, subject_id='truck-1')]
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://test') as client:
                self.assertEqual((await client.get('/api/state')).json()['grid'], [['f', 'T', ' ']])
                self.assertEqual((await client.post('/api/step')).json()['grid'], [['f', 'f', 'T']])

    async def test_step_displays_suppression_before_fire_spread(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'world.csv'
            path.write_text('T,f, \n', encoding='utf-8')
            app = create_app(World('Loaded', path), fire_spread_probability=1)
            app.state.simulator.truck_agent.next_moves = lambda world: [Suppress('truck-1', (0, 1))]
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://test') as client:
                self.assertEqual((await client.post('/api/step')).json(),
                                 {'name': 'Loaded', 'grid': [['T', 'x', ' ']], 'turn': 1, 'complete': True})

    async def test_completion_and_repeated_requests(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'world.csv'
            for contents, initially_complete in [('T,x\n', True), ('T,f\n', False)]:
                path.write_text(contents, encoding='utf-8')
                app = create_app(World('Loaded', path), fire_spread_probability=0)
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://test') as client:
                    initial = (await client.get('/api/state')).json()
                    self.assertEqual(initial['complete'], initially_complete)
                    final = (await client.post('/api/step')).json()
                    self.assertTrue(final['complete'])
                    self.assertEqual(final['turn'], 0 if initially_complete else 1)
                    for _ in range(2):
                        self.assertEqual((await client.post('/api/step')).json(), final)
                        self.assertEqual((await client.get('/api/state')).json(), final)

    async def test_nearest_fire_strategy_through_api(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'world.csv'
            path.write_text('T, , ,f\n', encoding='utf-8')
            app = create_app(World('Loaded', path), fire_spread_probability=0)
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://test') as client:
                self.assertEqual((await client.post('/api/step')).json()['grid'], [[' ', 'T', ' ', 'f']])
                self.assertEqual((await client.post('/api/step')).json()['grid'], [[' ', ' ', 'T', 'f']])
                self.assertEqual((await client.post('/api/step')).json()['grid'], [[' ', ' ', 'T', 'x']])


if __name__ == '__main__':
    unittest.main()

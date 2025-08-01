import os
import imageio
import map
from PIL import Image
from seed import Seed
from agent import DecisionAgent

class BaitEnv:
    def __init__(self, level, render):
        self.seed = False
        self.level = level
        self.render = render
        self.level2map = {
            0: map.level_0,
            1: map.level_1,
            2: map.level_2,
        }
        self.image_paths = {
            'floor': 'materials/floor.png',
            'wheat': 'materials/wheat.png',
            'agent': 'materials/agent.png',
            'seed': 'materials/seed.png',
            'rock': 'materials/rock.png',
            'hut': 'materials/hut.png',
        }
        self.seed_list = []
        self.rock = 0
        self.inventory = 32
        self.score = 16
        self.current_step = 0
        self.tick_max = 50
        self.done = False

        self.reset()

    def reset(self):
        self.avatar_pos = None

        self.map = self.level2map[self.level]
        self.height = len(self.map)
        self.width = len(self.map[0])
        self.grid = [[[] for _ in range(self.width)] for _ in range(self.height)]

        for y, row in enumerate(self.map):
            for x, char in enumerate(row):
                cell = []
                if char == '.':
                    cell.append('floor')
                elif char == 'w':
                    cell.append('wheat')
                    cell.append('floor')
                elif char == 'A':
                    self.avatar_pos = (x, y)
                    cell.append('agent')
                    cell.append('floor')
                elif char == 's':
                    self.seed = True
                    seed = Seed(x, y)
                    self.seed_list.append(seed)
                    cell.append('seed')
                    cell.append('floor')
                elif char == 'r':
                    cell.append('rock')
                    cell.append('floor')
                elif char == 'h':
                    cell.append('hut')
                    cell.append('floor')
                self.grid[y][x] = cell

        if self.render:
            self.do_render()

        return self._get_observation()
    
    def step(self, action):
        
        x, y = self.avatar_pos
        if action == 1: # left
            dx, dy = -1, 0
        elif action == 2: # right
            dx, dy = 1, 0
        elif action == 3: # down
            dx, dy = 0, 1
        elif action == 4: # up
            dx, dy = 0, -1
        else:
            return self._get_observation(), self.score, self.done, {'error': 'Invalid action'}

        new_x, new_y = x + dx, y + dy

        # Check boundaries
        if not (0 <= new_x < self.width and 0 <= new_y < self.height):
            return self._get_observation(), self.score, self.done, {'message': 'Hit boundary'}
        
        new_cell = self.grid[new_y][new_x]
        current_cell = self.grid[y][x]
        info = {}

        if 'wheat' in new_cell and self.inventory >= 5:
            self.with_wheat = True; self.with_rock = False; self.with_hut = False; self.can_grow = False
        elif 'rock' in new_cell and self.inventory >= 2:
            self.with_rock = True; self.with_wheat = False; self.with_hut = False; self.can_grow = False
        elif 'hut' in new_cell and ((self.rock > 0 and self.inventory >= 10-2) or (self.score >= 10)):
            self.with_hut = True; self.with_wheat = False; self.with_rock = False; self.can_grow = False
        elif 'seed' not in new_cell and self.score >= 2:
            self.can_grow = True; self.with_wheat = False; self.with_rock = False; self.with_hut = False
        else:
            self.with_wheat = False; self.with_rock = False; self.with_hut = False; self.can_grow = False

        current_cell.remove('agent')
        new_cell.append('agent')
        info['message'] = 'Moved'

        self.avatar_pos = (new_x, new_y)
        self.current_step += 1
        self.score -= 1
        self.inventory += 1
        observation = self._get_observation()
            
        if self.seed:
            self.handle_seed_growth()
        if self.can_grow:
            decision = self.grow_or_not()
            if decision == 1:
                seed = Seed(new_x, new_y)
                self.seed_list.append(seed)
                self.seed = True
                self.score -= 1
                self.inventory += 1
                new_cell.append('seed')
                info['message'] = 'Grew seed'
        if self.with_wheat:
            decision = self.harvest_or_not()
            if decision == 1:
                    self.score += 5
                    self.inventory -= 5
                    new_cell.remove('wheat')
                    info['message'] = 'Harvested wheat'
        if self.with_rock:
            decision = self.collect_or_not()
            if decision == 1:
                self.rock += 1
                self.inventory -= 2
                new_cell.remove('rock')
                info['message'] = 'Collected rock'
        if self.with_hut:
            decision = self.trade_or_not()
            if decision == 1: # trade rock for wheat
                self.rock -= 1
                self.inventory += 2
                self.score += 10
                self.inventory -= 10
                info['message'] = 'Traded rock for wheat'
            elif decision == -1: # trade wheat for rock
                self.score -= 10
                self.inventory += 10
                self.rock += 1
                self.inventory -= 2
                info['message'] = 'Traded wheat for rock'
            else:
                info['message'] = 'Did not trade'       

        if self.render:
            self.do_render()

        if self.score <= 0:
            self.done = True
            return self._get_observation(), self.score, self.done, {'message': 'Game over, score is zero and you lose.'}
        
        return observation, self.score, self.done, info
    
    def handle_seed_growth(self):
        for seed in self.seed_list:
            grown = seed.grow()
            if grown:
                x, y = seed.x, seed.y
                if 'seed' in self.grid[y][x]:
                    self.grid[y][x].remove('seed')
                    self.grid[y][x].append('wheat')
                    print(f"Seed at ({x}, {y}) has grown into wheat.")
                self.seed_list.remove(seed)

    def grow_or_not(self):
        agent = DecisionAgent(self, self.tick_max)
        decision = agent.decide_grow()
        return decision

    def harvest_or_not(self):
        agent = DecisionAgent(self, self.tick_max)
        decision = agent.decide_harvest()
        return decision
    
    def collect_or_not(self):
        agent = DecisionAgent(self, self.tick_max)
        decision = agent.decide_collect()
        return decision
    
    def trade_or_not(self):
        agent = DecisionAgent(self, self.tick_max)
        decision = agent.decide_trade()
        return decision
    
    def do_render(self):

        image_cache = {}
        for key, path in self.image_paths.items():
            if os.path.exists(path):
                image_cache[key] = Image.open(path).convert('RGBA')
            else:
                raise FileNotFoundError(f"Image path {path} does not exist.")
            
        tile_width, tile_height = image_cache['floor'].size

        grid_width = self.width * tile_width
        grid_height = self.height * tile_height
        grid_image = Image.new('RGBA', (grid_width, grid_height))

        layer_order = ['floor', 'wheat', 'seed', 'rock', 'hut', 'agent']

        for y in range(self.height):
            for x in range(self.width):
                cell = self.grid[y][x]
                tile_image = Image.new('RGBA', (tile_width, tile_height))
                for layer in layer_order:
                    if layer in cell:
                        tile_image.paste(image_cache[layer], (0, 0), image_cache[layer])
                grid_image.paste(tile_image, (x * tile_width, y * tile_height))

        if not os.path.exists('figs'):
            os.makedirs('figs')
        if not os.path.exists(f'figs/level-{self.level}'):
            os.makedirs(f'figs/level-{self.level}/')
        grid_image.save(f'figs/level-{self.level}/step_{self.current_step}.png')

    def action_space(self):
        x, y = self.avatar_pos
        self.possible_action_lst = []
        if x > 0:
            self.possible_action_lst.append(1)
        if x < self.width - 1:
            self.possible_action_lst.append(2)
        if y > 0:
            self.possible_action_lst.append(4)
        if y < self.height - 1:
            self.possible_action_lst.append(3)

        return self.possible_action_lst
    
    def _get_observation(self):
        return [[list(cell) for cell in row] for row in self.grid]
    
    def make_gif(self, output_filename="result.gif", duration=0.2):
        image_folder = f'figs/level-{self.level}/'
        if not os.path.exists(image_folder):
            raise FileNotFoundError(f"Image folder {image_folder} does not exist.")
        images = sorted([img for img in os.listdir(image_folder) if img.endswith('.png')],
                        key=lambda x: int(x.split('_')[1].split('.')[0]))
        frames = [imageio.v2.imread(os.path.join(image_folder, img)) for img in images]
        gif_path = os.path.join(image_folder, output_filename)
        imageio.mimsave(gif_path, frames, duration=duration)
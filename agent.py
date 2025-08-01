import requests
import json
from pprint import pprint

API_URL = "https://yhm-staging.hw.pufflearn.com/ai/completion/complete"

class ChatAgent:
    def __init__(self, env, tick_max):
        self.env = env
        self.tick = 0
        self.tick_max = tick_max
        self.token = ""

    def run_completion_test(self):
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}"
        }
        self.payload = {
            "messages": [
                {
                    "role": "system",
                    "content": "You are a helpful assistant that helps the user to play the game."
                },
                {
                    "role": "user",
                    "content": f"""
                                Current state: {self.env.grid}, 
                                Current position: {self.env.avatar_pos}, 
                                Current score: {self.env.score}.
                                Current rock: {self.env.rock}.
                                Current inventory: {self.env.inventory}.
                                The rules of the game are as follows:
                                1. You can move in four directions: up, down, left, right, each time you move, it will cost you one score and give your inventory one free place. You can only move to adjacent cells.
                                2. You can collect wheats to increase your score. You can only collect wheats on cells that contain wheats and you are on the same cell. Each wheat takes 5 places in your inventory and gives you 5 scores, and you can only carry a maximum of {self.env.inventory} in your inventory.
                                3. You can also collect rocks which can be trade for wheats in the hut. You can only collect rocks on cells that contain rocks and you are on the same cell. Each rock takes 2 places in your inventory, and you can only carry a maximum of {self.env.inventory} in your inventory.
                                4. You can trade wheat for rock, and rock for wheat, but you can only trade when you are on the same cell with a hut. Ten wheats can be traded for one rock, and one rock can be traded for ten wheats.
                                5. You can plant seeds to grow wheats if you have more than 2 scores, but you can only plant seeds when you are on a cell without seeds or wheats or rocks or huts. Each seed gives your inventory 1 place.
                                6. Once you have 0 score, you lose the game. But if the time reaches the maximum ticks, and you still have score, you win the game.
                                In order to win this game, what action should I take next? You should move the avatar to the nearest grid that contains wheat as quick as possible.
                                Please return json type answer and use numbers to represent the chosen action. You can and can only choose from the following actions:
                                Possible actions: {self.env.action_space()}
                                and these numbers represent:
                                1. Move left
                                2. Move right
                                3. Move down
                                4. Move up
                                """
                }
            ],
            "provider": "azureOpenAI",
            "model": "gpt-4o",
            "parameters": {
                "temperature": 0.7,
                "max_tokens": 100,
                "response_format": "json_object",
            }
        }

        response = requests.post(API_URL, json=self.payload, headers=headers)
        print(f"Response status code: {response.status_code}")
        if response.status_code == 200:
            print("Response JSON:")
        elif response.status_code == 400:
            print("Bad Request: Please check your request payload.")
        elif response.status_code == 401:
            print("Unauthorized: Please check your API token.")
        elif response.status_code == 403:
            print("Forbidden: You do not have permission to access this resource.")
        elif response.status_code == 404:
            print("Not Found: The requested resource could not be found.")
        elif response.status_code == 429:
            print("Too Many Requests: You have exceeded your rate limit.")
        elif response.status_code == 500:
            print("Internal Server Error: There is an issue with the server.")
        elif response.status_code == 501:
            print("Not Implemented: The requested method is not supported by the server.")
        else:
            print(f"Unexpected status code: {response.status_code}")
        try:
            pprint(response.json())
        except Exception:
            print(response.text)

        return response
    
    def act(self):
        response = self.run_completion_test()
        content_str = response.json()['message']['content']
        content_dict = json.loads(content_str)
        action = content_dict['action']
        print(f"Action received from the model: {action}")

        observation, score, done, info = self.env.step(action)
        self.tick += 1
        return action

class DecisionAgent(ChatAgent):
    def __init__(self, env, tick_max):
        super().__init__(env, tick_max)

    def run_decision(self, wheat, rock, hut, seed):
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}"
        }
        if wheat:
            self.payload = {
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a decision-making agent that helps the user to play the game."
                    },
                    {
                        "role": "user",
                        "content": f"""
                                    Current state: {self.env.grid}, 
                                    Current position: {self.env.avatar_pos}, 
                                    Current score: {self.env.score}.
                                    Current rock: {self.env.rock}.
                                    Current inventory: {self.env.inventory}.
                                    The rules of the game are as follows:
                                    1. You can move in four directions: up, down, left, right, each time you move, it will cost you one score and give your inventory one free place. You can only move to adjacent cells.
                                    2. You can collect wheats to increase your score. You can only collect wheats on cells that contain wheats and you are on the same cell. Each wheat takes 5 places in your inventory and gives you 5 scores, and you can only carry a maximum of {self.env.inventory} in your inventory.
                                    3. You can also collect rocks which can be trade for wheats in the hut. You can only collect rocks on cells that contain rocks and you are on the same cell. Each rock takes 2 places in your inventory, and you can only carry a maximum of {self.env.inventory} in your inventory.
                                    4. You can trade wheat for rock, and rock for wheat, but you can only trade when you are on the same cell with a hut. Ten wheats can be traded for one rock, and one rock can be traded for ten wheats.
                                    5. You can plant seeds to grow wheats if you have more than 2 scores, but you can only plant seeds when you are on a cell without seeds or wheats or rocks or huts. Each seed gives your inventory 1 place.
                                    6. Once you have 0 score, you lose the game. But if the time reaches the maximum ticks, and you still have score, you win the game.
                                    Now I can collect 5 wheats if I want to. In order to win this game, should I collect wheat? A fact is: In 99.99% cases, collect would be the right choice. 
                                    Please return json type answer and use numbers to represent the chosen action. You can and can only choose from the following actions:
                                    {[1, 0]}
                                    1. Collect wheat
                                    0. Do not collect wheat
                                    """
                    }
                ],
                "provider": "azureOpenAI",
                "model": "gpt-4o",
                "parameters": {
                    "temperature": 0.7,
                    "max_tokens": 100,
                    "response_format": "json_object",
                }
            }
        elif rock:
            self.payload = {
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a decision-making agent that helps the user to play the game."
                    },
                    {
                        "role": "user",
                        "content": f"""
                                    Current state: {self.env.grid}, 
                                    Current position: {self.env.avatar_pos}, 
                                    Current score: {self.env.score}.
                                    Current rock: {self.env.rock}.
                                    Current inventory: {self.env.inventory}.
                                    The rules of the game are as follows:
                                    1. You can move in four directions: up, down, left, right, each time you move, it will cost you one score and give your inventory one free place. You can only move to adjacent cells.
                                    2. You can collect wheats to increase your score. You can only collect wheats on cells that contain wheats and you are on the same cell. Each wheat takes 5 places in your inventory and gives you 5 scores, and you can only carry a maximum of {self.env.inventory} in your inventory.
                                    3. You can also collect rocks which can be trade for wheats in the hut. You can only collect rocks on cells that contain rocks and you are on the same cell. Each rock takes 2 places in your inventory, and you can only carry a maximum of {self.env.inventory} in your inventory.
                                    4. You can trade wheat for rock, and rock for wheat, but you can only trade when you are on the same cell with a hut. Ten wheats can be traded for one rock, and one rock can be traded for ten wheats.
                                    5. You can plant seeds to grow wheats if you have more than 2 scores, but you can only plant seeds when you are on a cell without seeds or wheats or rocks or huts. Each seed gives your inventory 1 place.
                                    6. Once you have 0 score, you lose the game. But if the time reaches the maximum ticks, and you still have score, you win the game.
                                    Now I can collect 1 rock if I want to. In order to win this game, should I collect the rock?
                                    Please return json type answer and use numbers to represent the chosen action. You can and can only choose from the following actions:
                                    {[1, 0]}
                                    1. Collect rock
                                    0. Do not collect rock
                                    """
                    }
                ],
                "provider": "azureOpenAI",
                "model": "gpt-4o",
                "parameters": {
                    "temperature": 0.7,
                    "max_tokens": 100,
                    "response_format": "json_object",
                }
            }
        elif seed:
            self.payload = {
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a decision-making agent that helps the user to play the game."
                    },
                    {
                        "role": "user",
                        "content": f"""
                                    Current state: {self.env.grid}, 
                                    Current position: {self.env.avatar_pos}, 
                                    Current score: {self.env.score}.
                                    Current rock: {self.env.rock}.
                                    Current inventory: {self.env.inventory}.
                                    The rules of the game are as follows:
                                    1. You can move in four directions: up, down, left, right, each time you move, it will cost you one score and give your inventory one free place. You can only move to adjacent cells.
                                    2. You can collect wheats to increase your score. You can only collect wheats on cells that contain wheats and you are on the same cell. Each wheat takes 5 places in your inventory and gives you 5 scores, and you can only carry a maximum of {self.env.inventory} in your inventory.
                                    3. You can also collect rocks which can be trade for wheats in the hut. You can only collect rocks on cells that contain rocks and you are on the same cell. Each rock takes 2 places in your inventory, and you can only carry a maximum of {self.env.inventory} in your inventory.
                                    4. You can trade wheat for rock, and rock for wheat, but you can only trade when you are on the same cell with a hut. Ten wheats can be traded for one rock, and one rock can be traded for ten wheats.
                                    5. You can plant seeds to grow wheats if you have more than 2 scores, but you can only plant seeds when you are on a cell without seeds or wheats or rocks or huts. Each seed gives your inventory 1 place.
                                    6. Once you have 0 score, you lose the game. But if the time reaches the maximum ticks, and you still have score, you win the game.
                                    Now I can plant 1 seed if I want to. In order to win this game, should I plant the seed?
                                    Please return json type answer and use numbers to represent the chosen action. You can and can only choose from the following actions:
                                    {[1, 0]}
                                    1. plant seed
                                    0. Do not plant seed
                                    """
                    }
                ],
                "provider": "azureOpenAI",
                "model": "gpt-4o",
                "parameters": {
                    "temperature": 0.7,
                    "max_tokens": 100,
                    "response_format": "json_object",
                }
            }
        elif hut:
            self.payload = {
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a decision-making agent that helps the user to play the game."
                    },
                    {
                        "role": "user",
                        "content": f"""
                                    Current state: {self.env.grid}, 
                                    Current position: {self.env.avatar_pos}, 
                                    Current score: {self.env.score}.
                                    Current rock: {self.env.rock}.
                                    Current inventory: {self.env.inventory}.
                                    The rules of the game are as follows:
                                    1. You can move in four directions: up, down, left, right, each time you move, it will cost you one score and give your inventory one free place. You can only move to adjacent cells.
                                    2. You can collect wheats to increase your score. You can only collect wheats on cells that contain wheats and you are on the same cell. Each wheat takes 5 places in your inventory and gives you 5 scores, and you can only carry a maximum of {self.env.inventory} in your inventory.
                                    3. You can also collect rocks which can be trade for wheats in the hut. You can only collect rocks on cells that contain rocks and you are on the same cell. Each rock takes 2 places in your inventory, and you can only carry a maximum of {self.env.inventory} in your inventory.
                                    4. You can trade wheat for rock, and rock for wheat, but you can only trade when you are on the same cell with a hut. Ten wheats can be traded for one rock, and one rock can be traded for ten wheats.
                                    5. You can plant seeds to grow wheats if you have more than 2 scores, but you can only plant seeds when you are on a cell without seeds or wheats or rocks or huts. Each seed gives your inventory 1 place.
                                    6. Once you have 0 score, you lose the game. But if the time reaches the maximum ticks, and you still have score, you win the game.
                                    Now I am at a hut, should I trade wheat for rock or rock for wheat?
                                    Please return json type answer and use numbers to represent the chosen action. You can and can only choose from the following actions:
                                    {[1, -1, 0]}
                                    1. Trade rock for wheat
                                    -1. Trade wheat for rock
                                    0. Do not trade
                                    """
                    }
                ],
                "provider": "azureOpenAI",
                "model": "gpt-4o",
                "parameters": {
                    "temperature": 0.7,
                    "max_tokens": 100,
                    "response_format": "json_object",
                }
            }
        response = requests.post(API_URL, json=self.payload, headers=headers)
        print(f"Response status code: {response.status_code}")
        if response.status_code == 200:
            print("Response JSON:")
        elif response.status_code == 400:
            print("Bad Request: Please check your request payload.")
        elif response.status_code == 401:
            print("Unauthorized: Please check your API token.")
        elif response.status_code == 403:
            print("Forbidden: You do not have permission to access this resource.")
        elif response.status_code == 404:
            print("Not Found: The requested resource could not be found.")
        elif response.status_code == 429:
            print("Too Many Requests: You have exceeded your rate limit.")
        elif response.status_code == 500:
            print("Internal Server Error: There is an issue with the server.")
        elif response.status_code == 501:
            print("Not Implemented: The requested method is not supported by the server.")
        else:
            print(f"Unexpected status code: {response.status_code}")
        try:
            pprint(response.json())
        except Exception:
            print(response.text)

        return response
    
    def decide_grow(self):
        response = self.run_decision(wheat=False, rock=False, hut=False, seed=True)
        content_str = response.json()['message']['content']
        content_dict = json.loads(content_str)
        print(f"Content dict: {content_dict}")
        if 'chosen_action' in content_dict:
            action = content_dict['chosen_action']
        elif 'action' in content_dict:
            action = content_dict['action']
        elif 'decision' in content_dict:
            action = content_dict['decision']
        print(f"Decision to grow: {action}")
        return action
    
    def decide_harvest(self):
        response = self.run_decision(wheat=True, rock=False, hut=False, seed=False)
        content_str = response.json()['message']['content']
        content_dict = json.loads(content_str)
        print(f"Content dict: {content_dict}")
        if 'chosen_action' in content_dict:
            action = content_dict['chosen_action']
        elif 'action' in content_dict:
            action = content_dict['action']
        elif 'decision' in content_dict:
            action = content_dict['decision']
        print(f"Decision to harvest: {action}")
        return action
    
    def decide_collect(self):
        response = self.run_decision(wheat=False, rock=True, hut=False, seed=False)
        content_str = response.json()['message']['content']
        content_dict = json.loads(content_str)
        print(f"Content dict: {content_dict}")
        if 'chosen_action' in content_dict:
            action = content_dict['chosen_action']
        elif 'action' in content_dict:
            action = content_dict['action']
        elif 'decision' in content_dict:
            action = content_dict['decision']
        print(f"Decision to collect: {action}")
        return action
    
    def decide_trade(self):
        response = self.run_decision(wheat=False, rock=False, hut=True, seed=False)
        content_str = response.json()['message']['content']
        content_dict = json.loads(content_str)
        print(f"Content dict: {content_dict}")
        if 'chosen_action' in content_dict:
            action = content_dict['chosen_action']
        elif 'action' in content_dict:
            action = content_dict['action']
        elif 'decision' in content_dict:
            action = content_dict['decision']
        print(f"Decision to trade: {action}")
        return action
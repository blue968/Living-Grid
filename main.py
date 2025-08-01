from env import BaitEnv
from agent import ChatAgent

if __name__ == "__main__":

    print("Game start!")
    level = 2
    env = BaitEnv(level=level, render=True)
    env.reset()
    agent = ChatAgent(env, env.tick_max)

    for step in range(agent.tick_max):
        if agent.env.done:
            print("Game over! You lost.")
            break

        print(f"Step: {step + 1}/{agent.tick_max}")
        agent.act()

        print(f"Current score: {agent.env.score}")

    if not agent.env.done:
        print("Game over! Maximum ticks reached.")
    agent.env.make_gif()
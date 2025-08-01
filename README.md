# README

## 规则介绍

在本项目中，有1个`agent`，具体规则明细如下：

1. Agent can move in four directions: up, down, left, right. Each time it moves, it will cost itself one score and give its inventory one free place. Agent can only move to adjacent cells.
2. Agent can harvest wheats to increase its score. It can only harvest wheats on cells that contain wheats and the agent is on the same cell. Each time the agent reaches a cell with wheats, if it harvests, it will get 5 scores and takes 5 places in its inventory, which has a limited capacity.
3. Agent can also collect rocks which can be trade for wheats in the hut. It can only collect rocks on cells that contain rocks and the agent is on the same cell. Each rock takes 2 places in its inventory, which has a limited capacity.
4. Agent can trade wheat for rock, and rock for wheat, but it can only trade when it is on the same cell with a hut. 10 wheats can be traded for 1 rock, and 1 rock can be traded for 10 wheats.
5. Agent can plant seeds to grow wheats if it has more than 2 scores, but it can only plant seeds when it is on a cell without seeds or wheats or rocks or huts. Each seed gives its inventory 1 free place and takes some time to grow into wheat.
6. Once the agent has 0 score, it loses the game. But if the time reaches the maximum ticks, and it still has scores, agent wins the game.

> 之所以这一段用英文写，是因为有一些词汇，比如agent，score，cell等等，都直接对应代码当中的变量，如果用中文翻译过来，可能反而指代的东西是什么不太清楚。



## 环境准备

笔者采用的是`python=3.9.23`，在`living-grid-python`目录下，运行

```shell
pip install -r requirements.txt
```

即可完成环境的配置。



## 代码功能

- `agent.py`

  主要有两类agents：

  - 一类决定移动的方向：上/下/左/右
  - 另一类负责决策，是否要harvest wheat，是否要collect rock，是否要grow seeds，是否要trade

  无论是哪一类agents，它的决策的方式都是通过对LLM进行提问，然后从获得的response中提取相应的答案；

- `env.py`

  记录整个2D-Grid的全部信息，包括每一个格子中的物体等等；

- `map.py`

  不同的关卡具有不同的Grid，`map.py`当中提供了3个作为参考；

- `seed.py`

  定义种子和相关的方法；

- `main.py`

  最终的`run code`文档；

- `materials`

  保存图形化的素材；

- `figs`

  保存运行结果的目录；



## 运行方式

直接在`living-grid-python`目录下，运行

```shell
python main.py
```

其中`agent.py`里面添加了很多`print`作为调试工具，可以删除or注释掉。`level`可以自行更改，不同的`level`对应不同的`map`；



## 结果展示

> pdf可能展示不出gif的效果，如果需要，可以进入`figs`文件夹中查看gif动图。

### level_0

<div style="text-align: center;"> 
    <img src="figs/level-0-3/result.gif">
</div>

### level_1

<div style="text-align: center;"> 
    <img src="figs/level-1-1/result.gif">
</div>

### level_2

<div style="text-align: center;"> 
    <img src="figs/level-2-1/result.gif">
</div>


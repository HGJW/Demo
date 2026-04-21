# 智能家居助手项目：从 0 到 1 的完整搭建流程

## 目录

- [第一阶段：Hello World（最小可运行程序）](#第一阶段hello-world最小可运行程序)
- [第二阶段：添加设备模拟器](#第二阶段添加设备模拟器)
- [第三阶段：集成 LLM 对话](#第三阶段集成-llm-对话)
- [第四阶段：引入 LangGraph 工作流](#第四阶段引入-langgraph-工作流)
- [第五阶段：添加工具系统](#第五阶段添加工具系统)
- [第六阶段：集成 RAG 知识库](#第六阶段集成-rag-知识库)
- [第七阶段：完善前端界面](#第七阶段完善前端界面)
- [第八阶段：优化和扩展](#第八阶段优化和扩展)

---

## 学习路径说明

本文档采用**渐进式开发**的方式，从最简单的程序开始，逐步添加功能，最终构建完整的智能家居助手系统。

**每个阶段的特点：**
- ✅ 可独立运行
- ✅ 清晰的学习目标
- ✅ 完整的代码示例
- ✅ 测试验证方法

---

## 第一阶段：Hello World（最小可运行程序）

### 学习目标

创建一个最简单的 FastAPI 应用，能够接收用户消息并返回固定回复。

### 理解重点

- FastAPI 的基本结构
- 如何定义 API 路由
- 如何启动开发服务器

### 代码实现

**步骤 1：创建项目目录**

```bash
mkdir smart_home_assistant
cd smart_home_assistant
```

**步骤 2：创建 main.py**

```python
"""
FastAPI 最小应用
"""
from fastapi import FastAPI

# 创建应用实例
app = FastAPI(title="智能家居助手", version="0.0.1")


@app.get("/")
async def root():
    """根路径，返回欢迎信息"""
    return {"message": "欢迎使用智能家居助手"}


@app.post("/chat")
async def chat(message: str):
    """简单的聊天接口，返回固定回复"""
    return {"response": f"你说了：{message}"}


if __name__ == "__main__":
    import uvicorn

    # 启动开发服务器
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
```

**步骤 3：安装依赖**

```bash
pip install fastapi uvicorn
```

**步骤 4：启动应用**

```bash
python main.py
```

**步骤 5：测试接口**

```bash
# 测试根路径
curl http://127.0.0.1:8000/

# 测试聊天接口
curl -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d '"你好"'
```

### 本阶段完成情况

✅ FastAPI 应用可以运行
✅ 可以接收 POST 请求
✅ 可以返回 JSON 响应
✅ 支持热重载（代码修改自动重启）

---

## 第二阶段：添加设备模拟器

### 学习目标

创建一个设备模拟器，能够在内存中管理设备状态，并提供设备控制接口。

### 理解重点

- 单例模式的应用场景
- 如何设计设备状态结构
- 如何实现设备控制逻辑

### 代码实现

**步骤 1：创建 device_simulator.py**

```python
"""
设备模拟器
"""
from typing import Dict, Any


class DeviceSimulator:
    """智能家居设备模拟器（单例模式）"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DeviceSimulator, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        """初始化设备状态"""
        self.devices: Dict[str, Dict[str, Any]] = {}

        # 初始化 3 个设备
        self.devices["light.living_room"] = {
            "name": "客厅灯",
            "state": "off",
            "type": "light"
        }

        self.devices["light.bedroom"] = {
            "name": "卧室灯",
            "state": "off",
            "type": "light"
        }

        self.devices["climate.bedroom"] = {
            "name": "卧室空调",
            "state": "off",
            "temperature": 24,
            "type": "climate"
        }

        print(f"设备模拟器初始化成功，共 {len(self.devices)} 个设备")

    def control_device(self, device_id: str, action: str) -> Dict[str, Any]:
        """控制设备"""
        if device_id not in self.devices:
            return {"success": False, "error": "设备不存在"}

        device = self.devices[device_id]

        if action == "turn_on":
            device["state"] = "on"
            return {"success": True, "message": f"已打开{device['name']}"}

        elif action == "turn_off":
            device["state"] = "off"
            return {"success": True, "message": f"已关闭{device['name']}"}

        else:
            return {"success": False, "error": "不支持的操作"}

    def get_all_devices(self) -> Dict[str, Dict[str, Any]]:
        """获取所有设备状态"""
        return self.devices.copy()


# 全局单例
_device_simulator = None


def get_device_simulator() -> DeviceSimulator:
    """获取设备模拟器单例"""
    global _device_simulator
    if _device_simulator is None:
        _device_simulator = DeviceSimulator()
    return _device_simulator
```

**步骤 2：更新 main.py**

```python
"""
FastAPI 应用 - 添加设备控制功能
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from device_simulator import get_device_simulator

app = FastAPI(title="智能家居助手", version="0.0.2")


# 请求模型
class ControlRequest(BaseModel):
    device_id: str
    action: str


# 获取设备模拟器实例
device_simulator = get_device_simulator()


@app.get("/")
async def root():
    """根路径"""
    return {"message": "欢迎使用智能家居助手"}


@app.get("/devices")
async def get_devices():
    """获取所有设备状态"""
    return device_simulator.get_all_devices()


@app.post("/device/control")
async def control_device(request: ControlRequest):
    """控制设备"""
    result = device_simulator.control_device(request.device_id, request.action)

    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])

    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
```

**步骤 3：测试设备控制**

```bash
# 获取所有设备
curl http://127.0.0.1:8000/devices

# 打开客厅灯
curl -X POST http://127.0.0.1:8000/device/control \
  -H "Content-Type: application/json" \
  -d '{"device_id": "light.living_room", "action": "turn_on"}'

# 再次查看设备状态
curl http://127.0.0.1:8000/devices
```

### 本阶段完成情况

✅ 实现了设备模拟器（单例模式）
✅ 支持 3 个设备的状态管理
✅ 提供设备查询和控制接口
✅ 使用 Pydantic 进行数据验证

---

## 第三阶段：集成 LLM 对话

### 学习目标

集成 LLM，实现简单的对话功能，理解意图并控制设备。

### 理解重点

- 如何调用 LLM API
- 如何设计系统提示词
- 如何解析 LLM 的响应

### 代码实现

**步骤 1：创建 .env 文件**

```bash
cat > .env << EOF
LLM_API_KEY=your-api-key-here
LLM_MODEL_ID=gpt-3.5-turbo
LLM_BASE_URL=https://api.openai.com/v1
EOF
```

**步骤 2：安装依赖**

```bash
pip install langchain-openai python-dotenv
```

**步骤 3：创建 models.py**

```python
"""
数据模型定义
"""
from pydantic import BaseModel


class ChatRequest(BaseModel):
    """聊天请求"""
    message: str


class ChatResponse(BaseModel):
    """聊天响应"""
    response: str
```

**步骤 4：更新 main.py**

```python
"""
FastAPI 应用 - 集成 LLM 对话
"""
import os
import re
import json
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from models import ChatRequest, ChatResponse
from device_simulator import get_device_simulator

# 加载环境变量
load_dotenv()

app = FastAPI(title="智能家居助手", version="0.0.3")

# 初始化 LLM
llm = ChatOpenAI(
    model=os.getenv("LLM_MODEL_ID"),
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
    temperature=0.1
)

device_simulator = get_device_simulator()


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """聊天接口"""

    # 构建系统提示词
    system_prompt = """你是一个智能家居助手，帮助用户控制设备。

可用设备：
- light.living_room: 客厅灯
- light.bedroom: 卧室灯
- climate.bedroom: 卧室空调

支持的操作：
- turn_on: 打开设备
- turn_off: 关闭设备

当用户说"打开客厅灯"时，你应该执行设备控制。
当用户说其他内容时，简单回复即可。

请返回一个 JSON 对象：
{
  "action": "turn_on/turn_off/chat",
  "device_id": "设备ID",
  "response": "回复文本"
}
"""

    # 调用 LLM
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=request.message)
    ]

    response = await llm.ainvoke(messages)
    response_text = response.content.strip()

    # 解析 JSON
    json_match = re.search(r'\{.*\}', response_text, re.DOTALL)

    if json_match:
        result = json.loads(json_match.group(0))

        # 如果需要控制设备
        if result.get("action") in ["turn_on", "turn_off"]:
            device_id = result.get("device_id")
            control_result = device_simulator.control_device(device_id, result["action"])

            if control_result["success"]:
                return ChatResponse(response=control_result["message"])

        return ChatResponse(response=result.get("response", "抱歉，我没有理解"))
    else:
        return ChatResponse(response=response_text)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
```

**步骤 5：测试对话功能**

```bash
# 测试打开设备
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "打开客厅灯"}'

# 测试普通对话
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "你好"}'

# 查看设备状态
curl http://127.0.0.1:8000/devices
```

### 本阶段完成情况

✅ 集成了 LLM（OpenAI 兼容接口）
✅ 实现了简单的意图理解
✅ 可以通过对话控制设备
✅ 支持混合回复（控制+对话）

---

## 第四阶段：引入 LangGraph 工作流

### 学习目标

引入 LangGraph，构建工作流，将对话过程结构化为多个节点。

### 理解重点

- LangGraph 的核心概念（状态、节点、边）
- 如何定义工作流
- 如何在工作流中传递状态

### 代码实现

**步骤 1：安装依赖**

```bash
pip install langgraph langchain-core
```

**步骤 2：创建 graph/state.py**

```python
"""
LangGraph 状态定义
"""
from typing import TypedDict, List, Dict, Any
from langchain_core.messages import BaseMessage


class AssistantState(TypedDict):
    """助手状态"""
    messages: List[BaseMessage]  # 对话历史
    user_input: str              # 用户输入
    task_queue: List[Dict]       # 任务队列
    execution_results: List[Dict]  # 执行结果
    final_response: str          # 最终回复
```

**步骤 3：创建 graph/nodes.py**

```python
"""
LangGraph 节点函数
"""
import json
import re
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.runnables import RunnableConfig

from .state import AssistantState

# 初始化 LLM
llm = ChatOpenAI(
    model=os.getenv("LLM_MODEL_ID"),
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
    temperature=0.1
)


async def understand_and_plan(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """理解用户意图并规划任务"""

    system_prompt = """你是一个智能家居助手。

可用设备：
- light.living_room: 客厅灯
- light.bedroom: 卧室灯
- climate.bedroom: 卧室空调

支持的操作：turn_on, turn_off

任务格式：
[
  {"device_id": "设备ID", "action": "操作"}
]

示例：用户说"打开客厅灯"
[
  {"device_id": "light.living_room", "action": "turn_on"}
]

只返回 JSON 数组，不要其他文字。"""

    messages = [
        SystemMessage(content=system_prompt),
        *state["messages"],
        HumanMessage(content=state["user_input"])
    ]

    response = await llm.ainvoke(messages)
    response_text = response.content.strip()

    # 提取 JSON
    json_match = re.search(r'\[.*\]', response_text, re.DOTALL)

    if json_match:
        task_queue = json.loads(json_match.group(0))
    else:
        task_queue = []

    return {"task_queue": task_queue, "execution_results": []}


async def execute_tasks(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """执行任务队列"""

    from device_simulator import get_device_simulator

    execution_results = []
    task_queue = state["task_queue"]
    simulator = get_device_simulator()

    for task in task_queue:
        device_id = task["device_id"]
        action = task["action"]

        result = simulator.control_device(device_id, action)

        execution_results.append({
            "device_id": device_id,
            "action": action,
            "result": result
        })

    return {"execution_results": execution_results}


async def generate_response(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """生成最终回复"""

    execution_results = state["execution_results"]

    if not execution_results:
        final_response = "抱歉，我没有理解你的请求。"
    else:
        responses = []
        for result in execution_results:
            if result["result"]["success"]:
                responses.append(result["result"]["message"])
            else:
                responses.append(f"操作失败: {result['result']['error']}")

        final_response = " ".join(responses)

    return {"final_response": final_response}
```

**步骤 4：创建 graph/builder.py**

```python
"""
LangGraph 工作流构建器
"""
from langgraph.graph import StateGraph, END
from .state import AssistantState
from .nodes import understand_and_plan, execute_tasks, generate_response


def build_graph():
    """构建工作流"""

    workflow = StateGraph(AssistantState)

    # 添加节点
    workflow.add_node("understand_and_plan", understand_and_plan)
    workflow.add_node("execute_tasks", execute_tasks)
    workflow.add_node("generate_response", generate_response)

    # 设置入口
    workflow.set_entry_point("understand_and_plan")

    # 添加边
    workflow.add_edge("understand_and_plan", "execute_tasks")
    workflow.add_edge("execute_tasks", "generate_response")
    workflow.add_edge("generate_response", END)

    return workflow.compile()
```

**步骤 5：更新 main.py**

```python
"""
FastAPI 应用 - 使用 LangGraph 工作流
"""
import os
import uuid
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

from models import ChatRequest, ChatResponse
from graph.builder import build_graph, AssistantState

load_dotenv()

app = FastAPI(title="智能家居助手", version="0.0.4")

# 初始化工作流
graph = build_graph()
print("LangGraph 工作流初始化成功")


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """聊天接口"""

    conversation_id = request.conversation_id or str(uuid.uuid4())

    # 构建初始状态
    initial_state: AssistantState = {
        "messages": [],
        "user_input": request.message,
        "task_queue": [],
        "execution_results": [],
        "final_response": ""
    }

    # 调用工作流
    result = await graph.ainvoke(initial_state)

    response_text = result.get("final_response", "抱歉，我没有生成回复")

    return ChatResponse(response=response_text, conversation_id=conversation_id)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
```

**步骤 6：测试工作流**

```bash
# 测试打开设备
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "打开客厅灯"}'

# 测试批量操作
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "打开所有灯"}'

# 查看设备状态
curl http://127.0.0.1:8000/devices
```

### 本阶段完成情况

✅ 引入了 LangGraph 工作流
✅ 定义了三个核心节点
✅ 状态在节点间流转
✅ 结构化的任务执行流程

---

## 第五阶段：添加工具系统

### 学习目标

使用 LangChain 的工具系统，封装设备控制功能。

### 理解重点

- LangChain Tool 的概念
- @tool 装饰器的使用
- 工具的异步调用

### 代码实现

**步骤 1：安装依赖**

```bash
pip install langchain
```

**步骤 2：创建 tools/device_control.py**

```python
"""
设备控制工具
"""
from langchain.tools import tool
from device_simulator import get_device_simulator


@tool
async def control_smart_home_device(device_id: str, action: str) -> str:
    """
    控制智能家居设备

    Args:
        device_id: 设备ID，例如 light.living_room
        action: 操作类型，turn_on 或 turn_off

    Returns:
        操作结果的描述
    """

    simulator = get_device_simulator()
    result = simulator.control_device(device_id, action)

    if result["success"]:
        return f"操作成功: {result['message']}"
    else:
        return f"操作失败: {result['error']}"
```

**步骤 3：创建 tools/__init__.py**

```python
"""
工具模块
"""
from .device_control import control_smart_home_device

__all__ = ['control_smart_home_device']
```

**步骤 4：更新 graph/nodes.py**

```python
"""
LangGraph 节点函数 - 使用工具系统
"""
import json
import re
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.runnables import RunnableConfig

from .state import AssistantState

# 初始化 LLM
llm = ChatOpenAI(
    model=os.getenv("LLM_MODEL_ID"),
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
    temperature=0.1
)


async def understand_and_plan(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """理解用户意图并规划任务"""

    system_prompt = """你是一个智能家居助手。

可用工具：
- control_smart_home_device: 控制设备
  参数：device_id（设备ID）, action（turn_on/turn_off）

任务格式：
[
  {"tool_name": "control_smart_home_device", "params": {"device_id": "...", "action": "..."}}
]

示例：用户说"打开客厅灯"
[
  {"tool_name": "control_smart_home_device", "params": {"device_id": "light.living_room", "action": "turn_on"}}
]

只返回 JSON 数组。"""

    messages = [
        SystemMessage(content=system_prompt),
        *state["messages"],
        HumanMessage(content=state["user_input"])
    ]

    response = await llm.ainvoke(messages)
    response_text = response.content.strip()

    json_match = re.search(r'\[.*\]', response_text, re.DOTALL)

    if json_match:
        task_queue = json.loads(json_match.group(0))
    else:
        task_queue = []

    return {"task_queue": task_queue, "execution_results": []}


async def execute_tasks(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """执行任务队列"""

    from tools.device_control import control_smart_home_device

    execution_results = []
    task_queue = state["task_queue"]

    for task in task_queue:
        tool_name = task["tool_name"]
        params = task["params"]

        try:
            if tool_name == "control_smart_home_device":
                result = await control_smart_home_device.ainvoke(params)
                execution_results.append({
                    "tool_name": tool_name,
                    "params": params,
                    "success": True,
                    "result": result
                })
            else:
                execution_results.append({
                    "tool_name": tool_name,
                    "params": params,
                    "success": False,
                    "error": "未知工具"
                })
        except Exception as e:
            execution_results.append({
                "tool_name": tool_name,
                "params": params,
                "success": False,
                "error": str(e)
            })

    return {"execution_results": execution_results}


async def generate_response(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """生成最终回复"""

    execution_results = state["execution_results"]

    if not execution_results:
        final_response = "抱歉，我没有理解你的请求。"
    else:
        responses = []
        for result in execution_results:
            if result["success"]:
                responses.append(result["result"])
            else:
                responses.append(f"操作失败: {result['error']}")

        final_response = " ".join(responses)

    return {"final_response": final_response}
```

**步骤 5：测试工具系统**

```bash
# 重启服务
python main.py

# 测试工具调用
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "打开客厅灯和卧室灯"}'
```

### 本阶段完成情况

✅ 使用 LangChain Tool 封装功能
✅ 支持异步工具调用
✅ 工具系统解耦了业务逻辑
✅ 易于扩展新的工具

---

## 第六阶段：集成 RAG 知识库

### 学习目标

集成向量数据库，实现知识检索，提升回答准确性。

### 理解重点

- ChromaDB 的基本使用
- Embeddings 的概念
- 相似度搜索原理

### 代码实现

**步骤 1：安装依赖**

```bash
pip install chromadb langchain-community
```

**步骤 2：创建 rag/vectorstore.py**

```python
"""
向量存储
"""
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
import os

_vectorstore = None


def get_vectorstore():
    """获取向量存储单例"""
    global _vectorstore
    if _vectorstore is None:
        embeddings = DashScopeEmbeddings(
            model="text-embedding-v2",
            dashscope_api_key=os.getenv("DASHSCOPE_API_KEY")
        )
        _vectorstore = Chroma(
            persist_directory="./chroma_db",
            embedding_function=embeddings
        )
    return _vectorstore
```

**步骤 3：创建 rag/loader.py**

```python
"""
知识库加载
"""
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.documents import Document
import os
import shutil


PERSIST_DIRECTORY = "./chroma_db"

KNOWLEDGE_BASE = [
    {
        "content": """设备ID: light.living_room
设备名称: 客厅灯
设备类型: 灯光
位置: 客厅
支持的操作: turn_on, turn_off""",
        "metadata": {"device_id": "light.living_room", "type": "light"}
    },
    {
        "content": """设备ID: light.bedroom
设备名称: 卧室灯
设备类型: 灯光
位置: 卧室
支持的操作: turn_on, turn_off""",
        "metadata": {"device_id": "light.bedroom", "type": "light"}
    },
    {
        "content": """设备ID: climate.bedroom
设备名称: 卧室空调
设备类型: 空调
位置: 卧室
支持的操作: turn_on, turn_off""",
        "metadata": {"device_id": "climate.bedroom", "type": "climate"}
    }
]


def main():
    """初始化知识库"""
    print("开始初始化知识库...")

    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        print("错误: 未找到 DASHSCOPE_API_KEY")
        return

    embeddings = DashScopeEmbeddings(
        model="text-embedding-v2",
        dashscope_api_key=api_key
    )

    documents = [Document(page_content=item["content"], metadata=item.get("metadata", {}))
                 for item in KNOWLEDGE_BASE]

    # 清理旧数据
    if os.path.exists(PERSIST_DIRECTORY):
        shutil.rmtree(PERSIST_DIRECTORY)

    # 创建向量存储
    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=PERSIST_DIRECTORY
    )

    vectorstore.persist()
    print(f"知识库初始化成功，共 {len(documents)} 条文档")


if __name__ == "__main__":
    main()
```

**步骤 4：创建 tools/rag_tool.py**

```python
"""
RAG 检索工具
"""
from langchain.tools import tool
from rag.vectorstore import get_vectorstore


@tool
async def search_knowledge_base(query: str) -> str:
    """
    搜索智能家居知识库

    Args:
        query: 搜索查询文本

    Returns:
        最相关的文档内容
    """

    try:
        vectorstore = get_vectorstore()
        retriever = vectorstore.as_retriever(search_kwargs={"k": 1})
        docs = await retriever.ainvoke(query)

        if not docs:
            return "没有找到相关信息"

        return docs[0].page_content
    except Exception as e:
        return f"搜索失败: {str(e)}"
```

**步骤 5：更新 .env 文件**

```bash
# 添加 DashScope API Key
DASHSCOPE_API_KEY=your-dashscope-key-here
```

**步骤 6：初始化知识库**

```bash
python -m rag.loader
```

**步骤 7：更新 graph/nodes.py**

```python
"""
LangGraph 节点函数 - 集成 RAG
"""
import json
import re
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.runnables import RunnableConfig

from .state import AssistantState

# 初始化 LLM
llm = ChatOpenAI(
    model=os.getenv("LLM_MODEL_ID"),
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
    temperature=0.1
)


async def understand_and_plan(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """理解用户意图并规划任务"""

    system_prompt = """你是一个智能家居助手。

可用工具：
- search_knowledge_base: 搜索设备信息
  参数：query（搜索关键词）
- control_smart_home_device: 控制设备
  参数：device_id（设备ID）, action（turn_on/turn_off）

工作流程：
1. 先使用 search_knowledge_base 查找设备ID
2. 再使用 control_smart_home_device 控制设备

任务格式：
[
  {"tool_name": "工具名", "params": {...}}
]

只返回 JSON 数组。"""

    messages = [
        SystemMessage(content=system_prompt),
        *state["messages"],
        HumanMessage(content=state["user_input"])
    ]

    response = await llm.ainvoke(messages)
    response_text = response.content.strip()

    json_match = re.search(r'\[.*\]', response_text, re.DOTALL)

    if json_match:
        task_queue = json.loads(json_match.group(0))
    else:
        task_queue = []

    return {"task_queue": task_queue, "execution_results": []}


async def execute_tasks(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """执行任务队列"""

    from tools.rag_tool import search_knowledge_base
    from tools.device_control import control_smart_home_device

    execution_results = []
    task_queue = state["task_queue"]

    for task in task_queue:
        tool_name = task["tool_name"]
        params = task["params"]

        try:
            if tool_name == "search_knowledge_base":
                result = await search_knowledge_base.ainvoke(params)
                execution_results.append({
                    "tool_name": tool_name,
                    "params": params,
                    "success": True,
                    "result": result
                })
            elif tool_name == "control_smart_home_device":
                result = await control_smart_home_device.ainvoke(params)
                execution_results.append({
                    "tool_name": tool_name,
                    "params": params,
                    "success": True,
                    "result": result
                })
            else:
                execution_results.append({
                    "tool_name": tool_name,
                    "params": params,
                    "success": False,
                    "error": "未知工具"
                })
        except Exception as e:
            execution_results.append({
                "tool_name": tool_name,
                "params": params,
                "success": False,
                "error": str(e)
            })

    return {"execution_results": execution_results}


async def generate_response(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """生成最终回复"""

    execution_results = state["execution_results"]

    if not execution_results:
        final_response = "抱歉，我没有理解你的请求。"
    else:
        responses = []
        for result in execution_results:
            if result["success"]:
                responses.append(result["result"])
            else:
                responses.append(f"操作失败: {result['error']}")

        final_response = " ".join(responses)

    return {"final_response": final_response}
```

**步骤 8：测试 RAG 功能**

```bash
# 重启服务
python main.py

# 测试知识检索
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "客厅的灯怎么操作"}'
```

### 本阶段完成情况

✅ 集成了 ChromaDB 向量数据库
✅ 实现了知识库检索
✅ 支持相似度搜索
✅ 提升了回答准确性

---

## 第七阶段：完善前端界面

### 学习目标

创建一个美观的前端聊天界面，提供友好的用户体验。

### 理解重点

- HTML + CSS + JavaScript 基础
- Fetch API 的使用
- 动态更新 DOM

### 代码实现

**步骤 1：创建 static 目录**

```bash
mkdir static
```

**步骤 2：创建 static/index.html**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>智能家居助手</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-100 min-h-screen">
    <div class="max-w-2xl mx-auto p-4">
        <h1 class="text-3xl font-bold text-center mb-6">智能家居助手</h1>

        <div id="chat-container" class="bg-white rounded-lg shadow-md p-4 mb-4 h-96 overflow-y-auto">
            <div id="messages"></div>
        </div>

        <div class="flex gap-2">
            <input type="text" id="user-input"
                   class="flex-1 border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                   placeholder="输入指令，例如：打开客厅的灯">
            <button onclick="sendMessage()"
                    class="bg-blue-500 text-white px-6 py-2 rounded-lg hover:bg-blue-600">
                发送
            </button>
        </div>

        <div class="mt-4 p-4 bg-blue-50 rounded-lg">
            <h3 class="font-bold mb-2">示例指令：</h3>
            <ul class="text-sm text-gray-700 space-y-1">
                <li>• 打开客厅灯</li>
                <li>• 关闭卧室空调</li>
                <li>• 客厅的灯怎么操作</li>
            </ul>
        </div>
    </div>

    <script>
        async function sendMessage() {
            const input = document.getElementById('user-input');
            const message = input.value.trim();
            if (!message) return;

            addMessage('user', message);
            input.value = '';

            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message })
                });
                const data = await response.json();
                addMessage('assistant', data.response);
            } catch (error) {
                addMessage('system', '错误: ' + error.message);
            }
        }

        function addMessage(role, text) {
            const container = document.getElementById('messages');
            const div = document.createElement('div');
            div.className = `mb-2 ${role === 'user' ? 'text-right' : 'text-left'}`;
            div.innerHTML = `
                <span class="inline-block px-4 py-2 rounded-lg ${
                    role === 'user' ? 'bg-blue-500 text-white' :
                    role === 'assistant' ? 'bg-gray-200 text-gray-800' :
                    'bg-red-500 text-white'
                }">
                    ${text}
                </span>
            `;
            container.appendChild(div);
            document.getElementById('chat-container').scrollTop = document.getElementById('chat-container').scrollHeight;
        }

        document.getElementById('user-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
        });
    </script>
</body>
</html>
```

**步骤 3：更新 main.py，添加静态文件支持**

```python
"""
FastAPI 应用 - 添加静态文件支持
"""
import os
import uuid
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

from models import ChatRequest, ChatResponse
from graph.builder import build_graph, AssistantState

load_dotenv()

app = FastAPI(title="智能家居助手", version="0.0.6")

# 初始化工作流
graph = build_graph()
print("LangGraph 工作流初始化成功")

# 挂载静态文件
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")
    print("静态文件目录已挂载到 /static")


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """聊天接口"""

    conversation_id = request.conversation_id or str(uuid.uuid4())

    initial_state: AssistantState = {
        "messages": [],
        "user_input": request.message,
        "task_queue": [],
        "execution_results": [],
        "final_response": ""
    }

    result = await graph.ainvoke(initial_state)
    response_text = result.get("final_response", "抱歉，我没有生成回复")

    return ChatResponse(response=response_text, conversation_id=conversation_id)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
```

**步骤 4：测试前端界面**

```bash
# 重启服务
python main.py

# 在浏览器中访问
# http://127.0.0.1:8000/static/index.html
```

### 本阶段完成情况

✅ 创建了美观的前端界面
✅ 实现了实时聊天功能
✅ 支持快捷键发送（Enter）
✅ 提供了示例指令

---

## 第八阶段：优化和扩展

### 学习目标

优化现有功能，添加更多特性，提升系统稳定性。

### 优化内容

#### 1. 添加参数验证

**更新 device_simulator.py**

```python
def control_device(self, device_id: str, action: str, params: dict = None) -> Dict[str, Any]:
    """控制设备"""

    if device_id not in self.devices:
        return {"success": False, "error": "设备不存在"}

    device = self.devices[device_id]
    device_type = device["type"]
    params = params or {}

    if action == "turn_on":
        device["state"] = "on"
        return {"success": True, "message": f"已打开{device['name']}"}

    elif action == "turn_off":
        device["state"] = "off"
        return {"success": True, "message": f"已关闭{device['name']}"}

    elif action == "set_brightness" and device_type == "light":
        value = params.get("value", 100)
        if not isinstance(value, int) or value < 0 or value > 100:
            return {"success": False, "error": "亮度值必须在 0-100 之间"}
        device["brightness"] = value
        device["state"] = "on" if value > 0 else "off"
        return {"success": True, "message": f"已将{device['name']}亮度设置为 {value}%"}

    elif action == "set_temperature" and device_type == "climate":
        value = params.get("value", 24)
        if not isinstance(value, int) or value < 16 or value > 30:
            return {"success": False, "error": "温度值必须在 16-30 之间"}
        device["temperature"] = value
        device["state"] = "on"
        return {"success": True, "message": f"已将{device['name']}温度设置为 {value}℃"}

    else:
        return {"success": False, "error": "不支持的操作"}
```

#### 2. 添加错误处理

**更新 graph/nodes.py**

```python
async def execute_tasks(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """执行任务队列（增强错误处理）"""

    from tools.rag_tool import search_knowledge_base
    from tools.device_control import control_smart_home_device

    execution_results = []
    task_queue = state["task_queue"]

    for i, task in enumerate(task_queue):
        tool_name = task["tool_name"]
        params = task["params"]

        print(f"执行任务 {i+1}/{len(task_queue)}: {tool_name}")

        try:
            if tool_name == "search_knowledge_base":
                result = await search_knowledge_base.ainvoke(params)
                execution_results.append({
                    "tool_name": tool_name,
                    "params": params,
                    "success": True,
                    "result": result
                })
                print(f"✓ 检索成功")

            elif tool_name == "control_smart_home_device":
                result = await control_smart_home_device.ainvoke(params)
                execution_results.append({
                    "tool_name": tool_name,
                    "params": params,
                    "success": True,
                    "result": result
                })
                print(f"✓ 控制成功")

            else:
                print(f"✗ 未知工具: {tool_name}")
                execution_results.append({
                    "tool_name": tool_name,
                    "params": params,
                    "success": False,
                    "error": f"未知工具: {tool_name}"
                })

        except Exception as e:
            print(f"✗ 执行失败: {e}")
            execution_results.append({
                "tool_name": tool_name,
                "params": params,
                "success": False,
                "error": str(e)
            })

    print(f"所有任务执行完成，成功 {sum(1 for r in execution_results if r['success'])}/{len(execution_results)}")

    return {"execution_results": execution_results}
```

#### 3. 添加日志记录

**创建 utils/logger.py**

```python
"""
日志工具
"""
import logging
from datetime import datetime


def setup_logger(name: str):
    """设置日志"""

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # 文件处理器
    file_handler = logging.FileHandler(f"logs/{name}_{datetime.now().strftime('%Y%m%d')}.log")
    file_handler.setLevel(logging.DEBUG)

    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # 格式化器
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
```

#### 4. 添加 API 文档

**更新 main.py**

```python
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title="智能家居助手 API",
    description="基于 LangGraph 和 RAG 的智能家居控制系统",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc"  # ReDoc
)

@app.get("/")
async def root():
    """API 根路径"""
    return {
        "message": "智能家居助手 API",
        "version": "1.0.0",
        "endpoints": {
            "chat": "POST /chat - 发送聊天消息",
            "devices": "GET /devices - 获取所有设备状态",
            "frontend": "GET /static/index.html - 访问前端界面",
            "docs": "GET /docs - API 文档"
        }
    }
```

#### 5. 添加配置管理

**创建 config.py**

```python
"""
配置管理
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""

    # LLM 配置
    LLM_MODEL_ID: str = "gpt-3.5-turbo"
    LLM_API_KEY: str
    LLM_BASE_URL: str = "https://api.openai.com/v1"

    # Embeddings 配置
    DASHSCOPE_API_KEY: str

    # 服务配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    RELOAD: bool = True

    # 向量存储配置
    CHROMA_PERSIST_DIR: str = "./chroma_db"

    class Config:
        env_file = ".env"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()
```

### 扩展功能建议

#### 1. 添加更多设备

```python
# 在 device_simulator.py 中添加
self.devices["light.kitchen"] = {
    "name": "厨房灯",
    "state": "off",
    "brightness": 100,
    "type": "light"
}

self.devices["switch.living_room_tv"] = {
    "name": "客厅插座（电视）",
    "state": "off",
    "type": "switch"
}
```

#### 2. 添加场景模式

```python
# 在 tools/ 中创建 scenario.py
@tool
async def activate_scenario(scenario_name: str) -> str:
    """激活场景模式"""

    scenarios = {
        "away_mode": "离家模式",
        "sleep_mode": "睡眠模式",
        "home_mode": "回家模式"
    }

    if scenario_name in scenarios:
        return f"已激活{scenarios[scenario_name]}"
    else:
        return "未知的场景模式"
```

#### 3. 添加对话历史

```python
# 在 main.py 中添加
from collections import defaultdict

conversation_history = defaultdict(list)


@app.post("/chat")
async def chat(request: ChatRequest):
    """聊天接口（支持历史记录）"""

    conversation_id = request.conversation_id or str(uuid.uuid4())

    # 获取历史记录
    history = conversation_history[conversation_id]

    # 添加用户消息
    history.append(HumanMessage(content=request.message))

    # 调用工作流
    initial_state: AssistantState = {
        "messages": history,
        "user_input": request.message,
        "task_queue": [],
        "execution_results": [],
        "final_response": ""
    }

    result = await graph.ainvoke(initial_state)

    # 添加助手回复
    from langchain_core.messages import AIMessage
    history.append(AIMessage(content=result["final_response"]))

    # 限制历史长度
    if len(history) > 10:
        conversation_history[conversation_id] = history[-10:]

    return ChatResponse(response=result["final_response"], conversation_id=conversation_id)
```

### 最终项目结构

```
smart_home_assistant/
├── main.py                      # FastAPI 应用入口
├── models.py                    # Pydantic 数据模型
├── device_simulator.py          # 设备模拟器
├── config.py                    # 配置管理
├── .env                         # 环境变量
├── requirements.txt             # 依赖清单
│
├── graph/                       # LangGraph 工作流
│   ├── __init__.py
│   ├── state.py                # 状态定义
│   ├── nodes.py                # 节点函数
│   └── builder.py              # 工作流构建器
│
├── tools/                       # 工具模块
│   ├── __init__.py
│   ├── device_control.py       # 设备控制工具
│   ├── rag_tool.py             # RAG 检索工具
│   └── scenario.py             # 场景工具（扩展）
│
├── rag/                         # RAG 模块
│   ├── __init__.py
│   ├── vectorstore.py          # 向量存储
│   └── loader.py               # 知识库加载
│
├── static/                      # 静态文件
│   └── index.html              # 前端界面
│
├── utils/                       # 工具函数
│   ├── __init__.py
│   └── logger.py               # 日志工具
│
├── logs/                        # 日志目录
├── chroma_db/                   # 向量数据库
└── README.md                    # 项目说明
```

---

## 总结

### 学习成果

通过这 8 个阶段的学习，你已经：

1. ✅ 掌握了 FastAPI 的基本使用
2. ✅ 理解了单例模式的应用
3. ✅ 学会了调用 LLM API
4. ✅ 掌握了 LangGraph 工作流
5. ✅ 理解了 LangChain 工具系统
6. ✅ 学会了使用 ChromaDB 向量数据库
7. ✅ 创建了前端聊天界面
8. ✅ 实现了完整的智能家居助手系统

### 技术要点

- **架构设计**：分层架构，模块化设计
- **设计模式**：单例模式、工厂模式
- **AI 技术**：LangGraph、LangChain、RAG
- **Web 开发**：FastAPI、异步编程
- **数据库**：ChromaDB 向量数据库
- **前端开发**：HTML、CSS、JavaScript、Fetch API

### 下一步建议

1. **深入学习**
   - 学习 LangGraph 的高级特性
   - 研究更多的 LangChain 工具
   - 了解其他向量数据库

2. **功能扩展**
   - 添加更多设备类型
   - 实现场景自动化
   - 集成真实的 Home Assistant

3. **性能优化**
   - 添加缓存机制
   - 优化向量检索
   - 实现并发控制

4. **部署上线**
   - 使用 Docker 容器化
   - 配置 Nginx 反向代理
   - 设置监控和日志

---

**恭喜你完成了从 0 到 1 的完整学习旅程！**

现在你拥有了一个功能完整、架构清晰的智能家居助手系统。继续保持学习，探索更多 AI 应用的可能性！

"""
LangGraph 图节点函数模块

此模块实现了三个核心节点函数，用于构建智能家居助手的对话流程：
1. understand_and_plan: 理解用户意图，规划需要执行的任务
2. execute_tasks: 执行任务队列中的所有任务
3. generate_response: 汇总执行结果，生成最终回复
"""

import json
import os
import re
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_core.runnables import RunnableConfig

# 导入状态类型
from .state import AssistantState

# 导入工具函数
from tools.rag_tool import search_knowledge_base
from tools.device_control import control_smart_home_device

# 初始化 LLM 模型
# 从环境变量读取配置，温度设置为 0.1 以获得更稳定和确定性的输出
llm = ChatOpenAI(
    model=os.getenv("LLM_MODEL_ID"),
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
    temperature=0.1
)


async def understand_and_plan(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """
    理解用户意图并规划执行任务的节点函数

    此节点的职责：
    1. 接收用户输入，结合对话历史理解用户意图
    2. 判断是否需要调用工具（如搜索知识库、控制设备）
    3. 规划需要执行的任务顺序，构建 task_queue

    Args:
        state: 当前状态，包含 messages 和 user_input
        config: LangGraph 运行时配置

    Returns:
        更新后的状态，包含 task_queue

    Raises:
        Exception: 如果 LLM 调用失败或解析响应失败
    """

    try:
        # 系统提示词，指导 LLM 如何理解和规划任务
        system_prompt = """你是一个智能家居助手，负责帮助用户控制家里的智能设备。

你的职责：
1. 理解用户的自然语言请求
2. 直接控制设备，不需要搜索设备信息

可用设备列表（设备ID - 名称）：
- light.living_room - 客厅灯
- light.bedroom - 卧室灯
- light.kitchen - 厨房灯
- climate.bedroom - 卧室空调
- switch.living_room_tv - 客厅插座（电视）

可用工具：
- control_smart_home_device: 控制智能家居设备
  需要 device_id（设备ID）、action（操作类型）和 params（参数）
  
常见操作：
- turn_on: 打开设备
- turn_off: 关闭设备
- set_brightness: 设置亮度（灯光设备，params: {"value": 0-100}）
- set_temperature: 设置温度（空调设备，params: {"value": 16-30}）
- set_mode: 设置模式（空调设备，params: {"value": "cool/heat/fan/auto"}）

任务规划规则：
1. 根据用户的请求，选择正确的设备ID
2. 选择正确的操作类型
3. 设置必要的参数
4. 返回格式必须是有效的 JSON 数组

任务格式：
{
  "tool_name": "control_smart_home_device",
  "params": {
    "device_id": "设备ID",
    "action": "操作类型",
    "params": {}
  }
}

示例：
用户说"打开客厅的灯"：
[
  {"tool_name": "control_smart_home_device", "params": {"device_id": "light.living_room", "action": "turn_on", "params": {}}}
]

用户说"把卧室空调调到26度"：
[
  {"tool_name": "control_smart_home_device", "params": {"device_id": "climate.bedroom", "action": "set_temperature", "params": {"value": 26}}}
]

请只返回任务列表的 JSON 数组，不要包含其他文字说明。
"""

        # 构建消息列表：系统提示 + 历史消息 + 用户输入
        messages = [
            SystemMessage(content=system_prompt),
            *state["messages"],
            HumanMessage(content=state["user_input"])
        ]

        # 调用 LLM 获取规划结果
        response = await llm.ainvoke(messages)

        # 解析 LLM 返回的任务列表
        response_text = response.content.strip()

        # 尝试提取 JSON 数组
        # 使用正则表达式提取可能的 JSON 数组
        json_match = re.search(r'\[.*\]', response_text, re.DOTALL)

        if json_match:
            task_queue_json = json_match.group(0)
            task_queue = json.loads(task_queue_json)
        else:
            # 如果没有找到 JSON，创建一个默认任务：搜索知识库
            task_queue = [
                {
                    "tool_name": "search_knowledge_base",
                    "params": {"query": state["user_input"]}
                }
            ]

        print(f"规划的任务队列: {task_queue}")

        return {
            "task_queue": task_queue,
            "execution_results": []
        }

    except json.JSONDecodeError as e:
        # JSON 解析失败时的错误处理
        print(f"JSON 解析失败: {e}")
        # 创建默认任务
        task_queue = [
            {
                "tool_name": "search_knowledge_base",
                "params": {"query": state["user_input"]}
            }
        ]
        return {
            "task_queue": task_queue,
            "execution_results": []
        }

    except Exception as e:
        # 其他错误的处理
        print(f"规划阶段出错: {e}")
        return {
            "task_queue": [],
            "execution_results": []
        }


async def execute_tasks(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """
    执行任务队列中所有任务的节点函数

    此节点的职责：
    1. 遍历 task_queue 中的所有任务
    2. 根据任务类型调用对应的工具函数
    3. 记录每个任务的执行结果（成功或失败）
    4. 将结果存入 execution_results

    Args:
        state: 当前状态，包含 task_queue
        config: LangGraph 运行时配置

    Returns:
        更新后的状态，包含 execution_results
    """

    execution_results = []

    try:
        task_queue = state["task_queue"]

        if not task_queue:
            print("没有任务需要执行")
            return {"execution_results": execution_results}

        # 遍历任务队列，逐个执行
        for i, task in enumerate(task_queue):
            tool_name = task["tool_name"]
            params = task["params"]

            print(f"正在执行任务 {i+1}/{len(task_queue)}: {tool_name}")

            try:
                # 根据工具名称调用对应的函数
                if tool_name == "search_knowledge_base":
                    # 调用知识库搜索工具
                    result = await search_knowledge_base.ainvoke(params)
                    execution_results.append({
                        "tool_name": tool_name,
                        "params": params,
                        "success": True,
                        "result": str(result)
                    })
                    print(f"知识库搜索成功: {result}")

                elif tool_name == "control_smart_home_device":
                    # 调用设备控制工具
                    result = await control_smart_home_device.ainvoke(params)
                    execution_results.append({
                        "tool_name": tool_name,
                        "params": params,
                        "success": True,
                        "result": str(result)
                    })
                    print(f"设备控制成功: {result}")

                else:
                    # 未知工具
                    execution_results.append({
                        "tool_name": tool_name,
                        "params": params,
                        "success": False,
                        "error": f"未知工具: {tool_name}"
                    })
                    print(f"未知工具: {tool_name}")

            except Exception as e:
                # 单个任务执行失败，记录错误但继续执行其他任务
                execution_results.append({
                    "tool_name": tool_name,
                    "params": params,
                    "success": False,
                    "error": str(e)
                })
                print(f"任务执行失败: {e}")

        print(f"所有任务执行完成，结果数: {len(execution_results)}")

        return {"execution_results": execution_results}

    except Exception as e:
        # 整体执行出错
        print(f"执行阶段出错: {e}")
        return {"execution_results": execution_results}


async def generate_response(state: AssistantState, config: RunnableConfig) -> Dict[str, Any]:
    """
    汇总执行结果并生成最终回复的节点函数

    此节点的职责：
    1. 收集 execution_results 中所有任务的执行结果
    2. 将结果转换为友好的自然语言回复
    3. 根据执行情况生成恰当的反馈

    Args:
        state: 当前状态，包含 execution_results、messages 和 user_input
        config: LangGraph 运行时配置

    Returns:
        更新后的状态，包含 final_response

    Raises:
        Exception: 如果 LLM 调用失败
    """

    try:
        execution_results = state["execution_results"]
        user_input = state["user_input"]

        # 构建执行结果的摘要文本
        results_summary = ""

        if not execution_results:
            results_summary = "没有执行任何任务。"
        else:
            for i, result in enumerate(execution_results, 1):
                if result["success"]:
                    results_summary += f"任务 {i} ({result['tool_name']}): {result['result']}\n"
                else:
                    results_summary += f"任务 {i} ({result['tool_name']}): 失败 - {result.get('error', '未知错误')}\n"

        # 系统提示词，指导 LLM 生成回复
        system_prompt = """你是一个智能家居助手，负责向用户反馈设备控制的执行结果。

你的职责：
1. 根据任务执行结果，生成友好、清晰的回复
2. 总结成功执行的操作
3. 如果有失败的尝试，简要说明原因
4. 保持简洁，不要啰嗦

回复风格：
- 友好、专业
- 简洁明了
- 使用自然语言，避免技术术语
"""

        # 构建消息列表
        messages = [
            SystemMessage(content=system_prompt),
            *state["messages"],
            HumanMessage(content=f"用户请求: {user_input}\n\n执行结果:\n{results_summary}")
        ]

        # 调用 LLM 生成最终回复
        response = await llm.ainvoke(messages)

        final_response = response.content.strip()

        print(f"生成的回复: {final_response}")

        return {"final_response": final_response}

    except Exception as e:
        # 生成回复失败时的处理
        print(f"生成回复阶段出错: {e}")

        # 生成一个简单的回复
        if execution_results and all(r["success"] for r in execution_results):
            final_response = "操作已成功完成。"
        else:
            final_response = "抱歉，执行过程中遇到了一些问题。"

        return {"final_response": final_response}

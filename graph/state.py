"""
LangGraph 状态定义模块

此模块定义了智能家居助手的状态类型，用于在 LangGraph 的各个节点之间传递数据。

主要组件：
- AssistantState: 定义了整个对话流程中的状态结构
"""

from typing import TypedDict, List, Optional, Dict, Any
from langchain_core.messages import BaseMessage


class AssistantState(TypedDict):
    """
    智能家居助手的状态类型

    这个状态定义了整个 LangGraph 工作流中需要传递的所有数据。

    Attributes:
        messages: 对话历史列表，包含所有的用户消息和助手回复
        user_input: 当前用户的输入文本
        task_queue: 待执行的任务队列，每个任务包含工具名称和参数
        execution_results: 工具执行结果的列表，包含成功和失败的记录
        final_response: 最终生成的自然语言回复，返回给用户
    """

    # 对话历史列表，存储所有的消息（包括用户和助手的消息）
    messages: List[BaseMessage]

    # 当前用户的输入文本
    user_input: str

    # 待执行的任务队列，每个任务是一个字典，包含 tool_name 和 params
    # 示例: [{"tool_name": "search_knowledge_base", "params": {"query": "客厅灯"}}]
    task_queue: List[Dict[str, Any]]

    # 工具执行结果的列表
    # 每个结果包含 tool_name, params, success, result/error 等信息
    execution_results: List[Dict[str, Any]]

    # 最终回复，生成后返回给用户
    final_response: str

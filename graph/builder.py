"""
LangGraph 图构建器模块

此模块负责构建智能家居助手的状态图，包括：
1. 添加节点
2. 设置边和条件边
3. 编译并返回图对象

工作流程：
understand_and_plan -> execute_tasks -> (判断是否还有任务) -> generate_response -> END
"""

from langgraph.graph import StateGraph, END

# 导入状态类型
from .state import AssistantState

# 导入节点函数
from .nodes import understand_and_plan, execute_tasks, generate_response


def should_continue_executing(state: AssistantState) -> str:
    """
    判断是否需要继续执行任务的函数

    此函数是一个条件边的判断逻辑，用于决定工作流的走向：
    - 如果 task_queue 为空，跳转到 generate_response
    - 如果 task_queue 不为空，继续执行 execute_tasks

    Args:
        state: 当前状态

    Returns:
        "continue" 表示继续执行，"end" 表示结束执行
    """

    # 检查 task_queue 是否为空
    # 注意：在 execute_tasks 执行后，task_queue 可能被清空
    # 这个判断实际上用于判断是否完成了所有任务

    # 如果执行结果列表为空，说明刚从 understand_and_plan 过来，需要执行
    if not state["execution_results"]:
        return "continue"

    # 如果有执行结果，说明已经执行过一次，检查是否还有待执行任务
    # 在当前实现中，我们一次性执行所有任务，所以执行完就结束
    # 如果需要循环执行，可以在这里添加判断逻辑

    # 检查是否有新的任务被添加（例如知识库搜索后发现了多个设备）
    if len(state["task_queue"]) > 0 and len(state["execution_results"]) == 0:
        return "continue"

    # 如果已经执行过任务，进入生成回复阶段
    return "end"


def build_graph() -> StateGraph:
    """
    构建并编译 LangGraph 状态图

    此函数的工作流程：
    1. 创建一个 StateGraph 实例
    2. 添加三个节点：understand_and_plan、execute_tasks、generate_response
    3. 设置图的入口点为 understand_and_plan
    4. 添加边：understand_and_plan -> execute_tasks
    5. 添加条件边：execute_tasks -> (判断) -> generate_response 或 execute_tasks
    6. 添加边：generate_response -> END
    7. 编译并返回图对象

    Returns:
        编译后的 StateGraph 对象
    """

    # 创建状态图，使用 AssistantState 作为状态类型
    workflow = StateGraph(AssistantState)

    # 添加节点
    # 节点名称可以自定义，这里使用函数名作为节点名称
    workflow.add_node("understand_and_plan", understand_and_plan)
    workflow.add_node("execute_tasks", execute_tasks)
    workflow.add_node("generate_response", generate_response)

    # 设置入口点
    # 所有对话都从 understand_and_plan 节点开始
    workflow.set_entry_point("understand_and_plan")

    # 添加边：understand_and_plan -> execute_tasks
    # 规划完任务后，直接进入执行阶段
    workflow.add_edge("understand_and_plan", "execute_tasks")

    # 添加条件边：execute_tasks -> generate_response 或 execute_tasks
    # 使用 should_continue_executing 函数作为条件判断
    # 返回 "continue" 时，重新进入 execute_tasks
    # 返回 "end" 时，进入 generate_response
    workflow.add_conditional_edges(
        "execute_tasks",
        should_continue_executing,
        {
            "continue": "execute_tasks",
            "end": "generate_response"
        }
    )

    # 添加边：generate_response -> END
    # 生成回复后，工作流结束
    workflow.add_edge("generate_response", END)

    # 编译图并返回
    graph = workflow.compile()

    return graph

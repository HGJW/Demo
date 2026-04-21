# 智能家居助手项目 - 简历描述

---

## 项目名称
**HomeAssistPro - 基于LangGraph的智能家居AI助手**

## 项目时间
2026年1月 - 至今

## 项目角色
**全栈开发工程师 / AI应用开发**

---

## 项目描述

基于 FastAPI 和 LangGraph 构建的智能家居控制系统，通过自然语言交互控制智能设备，实现了从对话理解到设备执行的端到端自动化。项目集成了 RAG（检索增强生成）技术，支持设备动态管理、场景模式和对话历史等核心功能，为用户提供便捷的智能家居控制体验。

---

## 技术栈

### 后端
- **框架**: FastAPI (Python)
- **AI引擎**: LangGraph, LangChain
- **LLM**: GPT-4 (通过 OpenAI API)
- **向量数据库**: ChromaDB
- **数据验证**: Pydantic
- **异步处理**: asyncio
- **嵌入模型**: DashScope (阿里云)

### 前端
- **技术**: HTML5, JavaScript (原生)
- **样式**: TailwindCSS
- **通信**: Fetch API (RESTful)

### 架构
- **设计模式**: 单例模式 (设备管理器、场景管理器、存储管理器)
- **数据持久化**: JSON文件存储
- **API设计**: RESTful API

---

## 核心功能实现

### 1. AI智能对话系统
- **自然语言理解**: 基于LangGraph构建三阶段工作流（意图理解 → 任务规划 → 执行生成）
- **上下文管理**: 支持会话状态管理，实现多轮对话
- **RAG增强**: 集成向量数据库检索设备知识，减少LLM幻觉
- **工具调用**: 通过LangChain工具封装设备控制和知识检索功能

### 2. 设备管理系统
- **动态设备添加**: 支持用户自定义添加灯光、空调、插座等设备
- **设备控制**: 实现设备的开关、亮度调节、温度设置、模式切换等操作
- **状态实时监控**: 前端实时展示设备状态，支持手动刷新
- **设备删除**: 支持移除不需要的设备

### 3. 场景模式系统
- **预置场景**: 实现离家模式、睡眠模式、归家模式、电影模式4个常用场景
- **自定义场景**: 支持用户创建自定义场景，配置多个设备的操作序列
- **一键执行**: 通过API调用或前端按钮一键执行场景
- **场景管理**: 支持场景的创建、删除和查询

### 4. 对话历史管理
- **自动保存**: 自动保存所有用户和助手的对话消息
- **会话管理**: 支持多会话管理，每个会话独立存储
- **历史查询**: 提供完整的对话历史检索功能
- **会话恢复**: 支持加载历史对话到当前会话继续对话

---

## 我的主要职责和贡献

### 架构设计与实现
- 设计并实现基于LangGraph的AI工作流架构，将自然语言处理、任务规划和执行生成解耦
- 设计RESTful API接口规范，实现了13个核心API端点
- 采用单例模式设计设备管理器、场景管理器和存储管理器，确保状态一致性
- 模块化设计，将功能划分为独立模块（设备控制、场景管理、对话存储等）

### 核心功能开发
- **AI对话系统**: 实现LangGraph三节点工作流，集成RAG检索，提升对话准确性
- **设备管理**: 开发设备模拟器，支持动态添加/删除设备，实现设备的完整生命周期管理
- **场景系统**: 设计并实现场景执行引擎，支持批量设备操作和自定义场景创建
- **对话历史**: 实现基于JSON文件的对话持久化存储，支持会话管理和历史回溯

### 前端开发
- 完全重写前端界面，采用现代化的深色主题UI设计
- 实现三栏布局（控制面板 + 聊天区域），提供良好的用户体验
- 开发标签页切换、模态框、设备卡片、场景卡片等交互组件
- 实现响应式设计，支持实时设备状态更新和消息推送

### 数据模型与验证
- 使用Pydantic定义了9个数据模型，确保API请求/响应的数据完整性
- 实现输入验证和错误处理，提升系统健壮性
- 设计清晰的接口文档，便于前后端协作

### 测试与优化
- 编写单元测试，确保核心功能的正确性
- 优化API响应速度，提升用户体验
- 处理异常情况和边界条件，确保系统稳定运行

---

## 技术亮点

### 1. LangGraph工作流编排
- 采用有向无环图（DAG）编排AI任务，实现复杂的对话理解和决策流程
- 三节点设计：理解规划节点、任务执行节点、回复生成节点
- 支持条件边流转，根据任务队列动态决定下一步操作

### 2. RAG向量检索
- 集成ChromaDB向量数据库，存储设备知识库
- 实现基于语义相似度的知识检索，返回最相关的3条文档
- 有效减少LLM幻觉，提升回答准确性

### 3. 设备模拟器
- 完全模拟真实智能家居设备的行为，无需真实硬件即可测试
- 支持多种设备类型（灯光、空调、插座），每种设备有独立的属性和操作
- 单例模式确保全局设备状态一致性

### 4. 场景执行引擎
- 设计场景配置格式，支持灵活的设备操作定义
- 实现批量执行机制，自动处理设备操作的顺序和错误
- 提供详细的执行结果反馈，包括成功/失败状态和错误信息

### 5. 前端工程化
- 纯JavaScript实现，无需构建工具，轻量高效
- 模块化代码组织，便于维护和扩展
- 优雅的错误处理和用户反馈

---

## 项目成果

- ✅ 实现完整的智能家居控制系统，支持语音对话控制
- ✅ 开发4个预置场景，覆盖常用家居场景
- ✅ 实现13个RESTful API接口，提供完整的后端服务
- ✅ 构建现代化的前端界面，提供良好的用户体验
- ✅ 集成RAG技术，提升对话准确性
- ✅ 实现设备、场景、对话历史的完整管理功能

---

## 代码示例

### LangGraph工作流构建
```python
def build_graph():
    """构建智能家居助手的工作流"""
    graph = StateGraph(AssistantState)

    # 添加节点
    graph.add_node("understand_and_plan", understand_and_plan)
    graph.add_node("execute_tasks", execute_tasks)
    graph.add_node("generate_response", generate_response)

    # 设置入口
    graph.set_entry_point("understand_and_plan")

    # 添加条件边
    graph.add_conditional_edges(
        "understand_and_plan",
        should_execute_tasks,
        {
            "execute": "execute_tasks",
            "respond": "generate_response"
        }
    )

    # 添加结束边
    graph.add_edge("execute_tasks", "generate_response")
    graph.add_edge("generate_response", END)

    return graph.compile()
```

### 设备控制工具封装
```python
@tool
def control_smart_home_device(
    device_id: str,
    action: str,
    params: Optional[Dict[str, Any]] = None
) -> str:
    """
    控制智能家居设备

    Args:
        device_id: 设备唯一标识符
        action: 操作类型（turn_on, turn_off, set_brightness等）
        params: 操作参数

    Returns:
        操作结果描述
    """
    simulator = get_device_simulator()
    result = simulator.control_device(device_id, action, params or {})
    return result.get("message", "操作失败")
```

### 场景执行引擎
```python
def execute_scene(self, scene_id: str) -> Dict[str, Any]:
    """执行场景"""
    scene = self.scenes[scene_id]
    results = []
    errors = []

    # 执行场景中的所有操作
    for action in scene.actions:
        try:
            result = self.device_simulator.control_device(
                device_id=action["device_id"],
                action=action["action"],
                params=action.get("params", {})
            )
            results.append({
                "device_id": action["device_id"],
                "result": result
            })
        except Exception as e:
            errors.append(str(e))

    return {
        "success": len(errors) == 0,
        "message": f"场景执行{'成功' if not errors else '部分失败'}",
        "results": results,
        "errors": errors
    }
```

---

## 经验总结

通过这个项目，我获得了以下经验：

1. **AI应用开发**: 掌握了LangGraph和LangChain的使用，理解了AI Agent的工作原理
2. **RESTful API设计**: 设计了清晰的API接口规范，提升了前后端协作效率
3. **全栈开发**: 独立完成前后端开发，了解完整的Web应用开发流程
4. **系统架构**: 理解了模块化设计、设计模式在项目中的实际应用
5. **用户体验**: 注重UI/UX设计，提供了良好的用户交互体验
6. **数据持久化**: 实现了多种数据存储方案，理解了不同场景下的存储选择

---

## 项目链接

- **GitHub**: [项目仓库地址]
- **在线演示**: [演示地址]
- **API文档**: http://localhost:8000/docs
- **前端界面**: http://localhost:8000/static/index.html

---

## 相关技能

- ✅ Python / FastAPI
- ✅ LangGraph / LangChain
- ✅ LLM应用开发 (GPT-4)
- ✅ RAG (检索增强生成)
- ✅ 向量数据库 (ChromaDB)
- ✅ RESTful API设计
- ✅ 前端开发 (HTML/JS/TailwindCSS)
- ✅ 异步编程
- ✅ 数据建模 (Pydantic)
- ✅ 系统架构设计
- ✅ 全栈开发

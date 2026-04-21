"""
FastAPI 主应用模块

此模块是智能家居助手项目的入口，负责：
1. 初始化 FastAPI 应用
2. 初始化 LangGraph 工作流
3. 初始化设备模拟器
4. 定义 API 路由（聊天、设备查询、设备控制）
5. 配置 CORS 和静态文件服务
"""

import os
import uuid
from typing import Dict, Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage

# 导入自定义模块
from graph import build_graph, AssistantState
from device_simulator import get_device_simulator
from scene_manager import get_scene_manager
from conversation_storage import get_conversation_storage
from models import (
    ChatRequest,
    ChatResponse,
    DeviceControlRequest,
    DeviceStatus,
    DeviceAddRequest,
    SceneInfo,
    SceneCreateRequest,
    ChatHistoryResponse
)

# 加载环境变量
load_dotenv()

# 检查必要的环境变量
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_MODEL_ID = os.getenv("LLM_MODEL_ID")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")

if not LLM_API_KEY:
    print("警告: 未找到 LLM_API_KEY 环境变量")
    print("请在 .env 文件中配置 LLM_API_KEY")
else:
    print(f"使用 LLM: {LLM_MODEL_ID}")
    print(f"API 地址: {LLM_BASE_URL}")

# 创建 FastAPI 应用实例
app = FastAPI(
    title="智能家居助手 API",
    description="基于 LangGraph 和 RAG 的智能家居控制系统",
    version="1.0.0"
)

# 配置 CORS
# 允许所有来源访问（开发环境配置）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该指定具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化 LangGraph 工作流
print("\n正在初始化 LangGraph 工作流...")
try:
    graph = build_graph()
    print("LangGraph 工作流初始化成功")
except Exception as e:
    print(f"LangGraph 工作流初始化失败: {e}")
    graph = None

# 初始化设备模拟器
print("\n正在初始化设备模拟器...")
try:
    device_simulator = get_device_simulator()
    print(f"设备模拟器初始化成功，共 {len(device_simulator.get_all_devices())} 个设备")
except Exception as e:
    print(f"设备模拟器初始化失败: {e}")
    device_simulator = None

# 初始化场景管理器
print("\n正在初始化场景管理器...")
try:
    scene_manager = get_scene_manager()
    print(f"场景管理器初始化成功，共 {len(scene_manager.get_all_scenes())} 个场景")
except Exception as e:
    print(f"场景管理器初始化失败: {e}")
    scene_manager = None

# 初始化对话历史存储
print("\n正在初始化对话历史存储...")
try:
    conversation_storage = get_conversation_storage()
    print("对话历史存储初始化成功")
except Exception as e:
    print(f"对话历史存储初始化失败: {e}")
    conversation_storage = None

# 挂载静态文件目录
# 将 static 目录挂载到 /static 路径
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")
    print("静态文件目录已挂载到 /static")
else:
    print("警告: static 目录不存在，前端页面将无法访问")


@app.get("/")
async def root():
    """
    根路径，返回 API 信息
    """
    return {
        "message": "智能家居助手 API",
        "version": "2.0.0",
        "endpoints": {
            "chat": "POST /chat - 发送聊天消息",
            "devices": "GET /devices - 获取所有设备状态",
            "device_control": "POST /device/control - 控制设备",
            "add_device": "POST /device/add - 添加设备",
            "delete_device": "DELETE /device/{device_id} - 删除设备",
            "scenes": "GET /scenes - 获取所有场景",
            "execute_scene": "POST /scene/execute/{scene_id} - 执行场景",
            "create_scene": "POST /scene/create - 创建场景",
            "delete_scene": "DELETE /scene/{scene_id} - 删除场景",
            "conversations": "GET /conversations - 获取所有对话会话",
            "conversation_history": "GET /conversation/{conversation_id}/history - 获取对话历史",
            "delete_conversation": "DELETE /conversation/{conversation_id} - 删除对话",
            "frontend": "GET /static/index.html - 访问前端界面"
        }
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    聊天接口

    接收用户消息，通过 LangGraph 工作流处理，返回助手的回复。

    Args:
        request: 聊天请求，包含消息内容和可选的会话ID

    Returns:
        ChatResponse: 聊天响应，包含助手的回复和会话ID

    Raises:
        HTTPException: 如果 LangGraph 工作流未初始化或处理失败
    """

    # 检查 LangGraph 是否已初始化
    if graph is None:
        raise HTTPException(
            status_code=500,
            detail="LangGraph 工作流未初始化"
        )

    try:
        # 生成会话ID（如果未提供）
        conversation_id = request.conversation_id or str(uuid.uuid4())

        print(f"\n收到聊天消息: {request.message}")
        print(f"会话ID: {conversation_id}")

        # 保存用户消息到历史
        if conversation_storage:
            conversation_storage.add_message(conversation_id, "user", request.message)

        # 构建初始状态
        # 使用空的消息列表，新的对话从 scratch 开始
        # 如果需要支持多轮对话，可以在数据库中保存和加载消息历史
        initial_state: AssistantState = {
            "messages": [],
            "user_input": request.message,
            "task_queue": [],
            "execution_results": [],
            "final_response": ""
        }

        # 调用 LangGraph 工作流
        print("正在调用 LangGraph 工作流...")
        result = await graph.ainvoke(initial_state)

        # 获取最终回复
        response_text = result.get("final_response", "抱歉，我没有生成回复")

        print(f"生成回复: {response_text}")

        # 保存助手回复到历史
        if conversation_storage:
            conversation_storage.add_message(conversation_id, "assistant", response_text)

        # 返回响应
        return ChatResponse(
            response=response_text,
            conversation_id=conversation_id
        )

    except Exception as e:
        print(f"处理聊天请求失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"处理请求时出错: {str(e)}"
        )


@app.get("/devices", response_model=Dict[str, DeviceStatus])
async def get_devices():
    """
    获取所有设备状态接口

    返回所有智能设备及其当前状态。

    Returns:
        Dict[str, DeviceStatus]: 设备ID到设备状态的映射

    Raises:
        HTTPException: 如果设备模拟器未初始化
    """

    # 检查设备模拟器是否已初始化
    if device_simulator is None:
        raise HTTPException(
            status_code=500,
            detail="设备模拟器未初始化"
        )

    try:
        # 获取所有设备
        all_devices = device_simulator.get_all_devices()

        # 转换为响应模型格式
        response = {}
        for device_id, device_state in all_devices.items():
            response[device_id] = DeviceStatus(
                device_id=device_id,
                name=device_state["name"],
                state=device_state
            )

        return response

    except Exception as e:
        print(f"获取设备状态失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"获取设备状态时出错: {str(e)}"
        )


@app.post("/device/control")
async def control_device(request: DeviceControlRequest):
    """
    设备控制接口

    直接控制智能设备，供调试和测试使用。

    Args:
        request: 设备控制请求，包含设备ID、操作类型和参数

    Returns:
        Dict[str, Any]: 控制结果，包含 success 和 message/error

    Raises:
        HTTPException: 如果设备模拟器未初始化或控制失败
    """

    # 检查设备模拟器是否已初始化
    if device_simulator is None:
        raise HTTPException(
            status_code=500,
            detail="设备模拟器未初始化"
        )

    try:
        # 调用设备控制方法
        print(f"\n控制设备: {request.device_id}")
        print(f"操作: {request.action}")
        print(f"参数: {request.params}")

        result = device_simulator.control_device(
            device_id=request.device_id,
            action=request.action,
            params=request.params or {}
        )

        return result

    except Exception as e:
        print(f"控制设备失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"控制设备时出错: {str(e)}"
        )


# ============ 设备管理接口 ============

@app.post("/device/add")
async def add_device(request: DeviceAddRequest):
    """
    添加新设备接口

    Args:
        request: 添加设备请求，包含设备ID、名称、类型等信息

    Returns:
        Dict[str, Any]: 添加结果
    """

    if device_simulator is None:
        raise HTTPException(
            status_code=500,
            detail="设备模拟器未初始化"
        )

    try:
        result = device_simulator.add_device(
            device_id=request.device_id,
            name=request.name,
            device_type=request.device_type,
            initial_state=request.initial_state
        )

        return result

    except Exception as e:
        print(f"添加设备失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"添加设备时出错: {str(e)}"
        )


@app.delete("/device/{device_id}")
async def delete_device(device_id: str):
    """
    删除设备接口

    Args:
        device_id: 设备唯一标识符

    Returns:
        Dict[str, Any]: 删除结果
    """

    if device_simulator is None:
        raise HTTPException(
            status_code=500,
            detail="设备模拟器未初始化"
        )

    try:
        result = device_simulator.delete_device(device_id=device_id)

        return result

    except Exception as e:
        print(f"删除设备失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"删除设备时出错: {str(e)}"
        )


# ============ 场景管理接口 ============

@app.get("/scenes", response_model=Dict[str, SceneInfo])
async def get_scenes():
    """
    获取所有场景接口

    Returns:
        Dict[str, SceneInfo]: 所有场景的字典
    """

    if scene_manager is None:
        raise HTTPException(
            status_code=500,
            detail="场景管理器未初始化"
        )

    try:
        scenes = scene_manager.get_all_scenes()
        return scenes

    except Exception as e:
        print(f"获取场景列表失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"获取场景列表时出错: {str(e)}"
        )


@app.post("/scene/execute/{scene_id}")
async def execute_scene(scene_id: str):
    """
    执行场景接口

    Args:
        scene_id: 场景唯一标识符

    Returns:
        Dict[str, Any]: 执行结果
    """

    if scene_manager is None:
        raise HTTPException(
            status_code=500,
            detail="场景管理器未初始化"
        )

    try:
        result = scene_manager.execute_scene(scene_id=scene_id)
        return result

    except Exception as e:
        print(f"执行场景失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"执行场景时出错: {str(e)}"
        )


@app.post("/scene/create")
async def create_scene(request: SceneCreateRequest):
    """
    创建新场景接口

    Args:
        request: 创建场景请求

    Returns:
        Dict[str, Any]: 创建结果
    """

    if scene_manager is None:
        raise HTTPException(
            status_code=500,
            detail="场景管理器未初始化"
        )

    try:
        result = scene_manager.create_scene(
            scene_id=request.scene_id,
            name=request.name,
            description=request.description,
            actions=request.actions
        )
        return result

    except Exception as e:
        print(f"创建场景失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"创建场景时出错: {str(e)}"
        )


@app.delete("/scene/{scene_id}")
async def delete_scene(scene_id: str):
    """
    删除场景接口

    Args:
        scene_id: 场景唯一标识符

    Returns:
        Dict[str, Any]: 删除结果
    """

    if scene_manager is None:
        raise HTTPException(
            status_code=500,
            detail="场景管理器未初始化"
        )

    try:
        result = scene_manager.delete_scene(scene_id=scene_id)
        return result

    except Exception as e:
        print(f"删除场景失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"删除场景时出错: {str(e)}"
        )


# ============ 对话历史接口 ============

@app.get("/conversations")
async def get_conversations():
    """
    获取所有对话会话接口

    Returns:
        List[Dict[str, Any]]: 对话会话列表
    """

    if conversation_storage is None:
        raise HTTPException(
            status_code=500,
            detail="对话历史存储未初始化"
        )

    try:
        conversations = conversation_storage.get_all_conversations()
        return conversations

    except Exception as e:
        print(f"获取对话列表失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"获取对话列表时出错: {str(e)}"
        )


@app.get("/conversation/{conversation_id}/history")
async def get_conversation_history(conversation_id: str):
    """
    获取对话历史接口

    Args:
        conversation_id: 会话ID

    Returns:
        ChatHistoryResponse: 对话历史
    """

    if conversation_storage is None:
        raise HTTPException(
            status_code=500,
            detail="对话历史存储未初始化"
        )

    try:
        history = conversation_storage.get_history(conversation_id)

        if history is None:
            raise HTTPException(
                status_code=404,
                detail="会话不存在"
            )

        return ChatHistoryResponse(**history)

    except HTTPException:
        raise
    except Exception as e:
        print(f"获取对话历史失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"获取对话历史时出错: {str(e)}"
        )


@app.delete("/conversation/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """
    删除对话会话接口

    Args:
        conversation_id: 会话ID

    Returns:
        Dict[str, Any]: 删除结果
    """

    if conversation_storage is None:
        raise HTTPException(
            status_code=500,
            detail="对话历史存储未初始化"
        )

    try:
        result = conversation_storage.delete_conversation(conversation_id)
        return result

    except Exception as e:
        print(f"删除对话失败: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"删除对话时出错: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn

    print("\n" + "=" * 50)
    print("智能家居助手服务启动")
    print("=" * 50)
    print(f"API 地址: http://localhost:8000")
    print(f"前端界面: http://localhost:8000/static/index.html")
    print(f"API 文档: http://localhost:8000/docs")
    print("=" * 50 + "\n")

    # 启动 FastAPI 服务器
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False  # 开发模式，代码修改后自动重启
    )

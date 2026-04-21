"""
Pydantic 模型定义模块

此模块定义了 FastAPI 的请求和响应模型，用于数据验证和序列化。

主要模型：
- ChatRequest: 聊天请求模型
- ChatResponse: 聊天响应模型
- DeviceControlRequest: 设备控制请求模型
- DeviceStatus: 设备状态模型
- DeviceAddRequest: 添加设备请求模型
- SceneExecuteRequest: 执行场景请求模型
- SceneCreateRequest: 创建场景请求模型
- ChatHistoryItem: 对话历史记录项
- ChatHistoryResponse: 对话历史响应
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """
    聊天请求模型

    用于接收用户发送的消息，包含消息内容和可选的会话ID。

    Attributes:
        message: 用户的消息文本
        conversation_id: 可选的会话ID，用于关联同一对话的多条消息
    """

    message: str = Field(
        ...,
        description="用户的消息文本",
        example="打开客厅的灯"
    )

    conversation_id: Optional[str] = Field(
        None,
        description="会话ID，用于关联同一对话的多条消息",
        example="conv_123456"
    )


class ChatResponse(BaseModel):
    """
    聊天响应模型

    用于返回助手的回复，包含回复内容和会话ID。

    Attributes:
        response: 助手的回复文本
        conversation_id: 会话ID，用于关联同一对话的多条消息
    """

    response: str = Field(
        ...,
        description="助手的回复文本",
        example="已成功打开客厅灯，当前亮度：100%"
    )

    conversation_id: str = Field(
        ...,
        description="会话ID",
        example="conv_123456"
    )


class DeviceControlRequest(BaseModel):
    """
    设备控制请求模型

    用于直接控制设备，供调试使用。

    Attributes:
        device_id: 设备唯一标识符
        action: 操作类型（turn_on, turn_off, set_brightness, set_temperature, set_mode）
        params: 操作参数字典（可选）
    """

    device_id: str = Field(
        ...,
        description="设备唯一标识符",
        example="light.living_room"
    )

    action: str = Field(
        ...,
        description="操作类型",
        example="turn_on"
    )

    params: Optional[Dict[str, Any]] = Field(
        None,
        description="操作参数字典",
        example={"value": 50}
    )


class DeviceStatus(BaseModel):
    """
    设备状态模型

    用于表示设备的状态信息。

    Attributes:
        device_id: 设备唯一标识符
        name: 设备名称
        state: 设备状态字典，包含 state、brightness、temperature、mode 等属性
    """

    device_id: str = Field(
        ...,
        description="设备唯一标识符",
        example="light.living_room"
    )

    name: str = Field(
        ...,
        description="设备名称",
        example="客厅灯"
    )

    state: Dict[str, Any] = Field(
        ...,
        description="设备状态字典",
        example={"state": "on", "brightness": 100}
    )


class DeviceAddRequest(BaseModel):
    """
    添加设备请求模型

    用于添加新的智能设备。

    Attributes:
        device_id: 设备唯一标识符
        name: 设备名称
        device_type: 设备类型（light, climate, switch）
        initial_state: 初始状态参数（可选）
    """

    device_id: str = Field(
        ...,
        description="设备唯一标识符",
        example="light.bathroom"
    )

    name: str = Field(
        ...,
        description="设备名称",
        example="浴室灯"
    )

    device_type: str = Field(
        ...,
        description="设备类型",
        example="light"
    )

    initial_state: Optional[Dict[str, Any]] = Field(
        None,
        description="初始状态参数",
        example={"brightness": 80}
    )


class SceneInfo(BaseModel):
    """
    场景信息模型

    用于表示场景的详细信息。

    Attributes:
        scene_id: 场景唯一标识符
        name: 场景名称
        description: 场景描述
        actions: 设备操作列表
    """

    scene_id: str = Field(
        ...,
        description="场景唯一标识符",
        example="away"
    )

    name: str = Field(
        ...,
        description="场景名称",
        example="离家模式"
    )

    description: str = Field(
        ...,
        description="场景描述",
        example="关闭所有灯光、空调和插座"
    )

    actions: List[Dict[str, Any]] = Field(
        ...,
        description="设备操作列表"
    )


class SceneCreateRequest(BaseModel):
    """
    创建场景请求模型

    用于创建新的场景。

    Attributes:
        scene_id: 场景唯一标识符
        name: 场景名称
        description: 场景描述
        actions: 设备操作列表
    """

    scene_id: str = Field(
        ...,
        description="场景唯一标识符",
        example="morning"
    )

    name: str = Field(
        ...,
        description="场景名称",
        example="晨间模式"
    )

    description: str = Field(
        ...,
        description="场景描述",
        example="打开所有灯光"
    )

    actions: List[Dict[str, Any]] = Field(
        ...,
        description="设备操作列表",
        example=[
            {"device_id": "light.living_room", "action": "turn_on", "params": {}},
            {"device_id": "light.kitchen", "action": "turn_on", "params": {}}
        ]
    )


class ChatHistoryItem(BaseModel):
    """
    对话历史记录项模型

    Attributes:
        id: 记录ID
        role: 角色（user 或 assistant）
        message: 消息内容
        timestamp: 时间戳
    """

    id: int = Field(
        ...,
        description="记录ID"
    )

    role: str = Field(
        ...,
        description="角色",
        example="user"
    )

    message: str = Field(
        ...,
        description="消息内容",
        example="打开客厅的灯"
    )

    timestamp: str = Field(
        ...,
        description="时间戳",
        example="2024-01-01T10:00:00"
    )


class ChatHistoryResponse(BaseModel):
    """
    对话历史响应模型

    Attributes:
        conversation_id: 会话ID
        history: 对话历史列表
        total: 总记录数
    """

    conversation_id: str = Field(
        ...,
        description="会话ID"
    )

    history: List[ChatHistoryItem] = Field(
        ...,
        description="对话历史列表"
    )

    total: int = Field(
        ...,
        description="总记录数"
    )

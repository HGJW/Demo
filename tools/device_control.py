"""
设备控制工具模块

此模块封装了 LangChain Tool，用于控制智能家居设备。

主要功能：
- control_smart_home_device: 控制设备的开关、亮度、温度等属性
"""

from langchain.tools import tool
from device_simulator import get_device_simulator


@tool
async def control_smart_home_device(device_id: str, action: str, params: dict = None) -> str:
    """
    控制智能家居设备

    根据传入的设备ID、操作类型和参数，执行相应的控制命令。

    Args:
        device_id: 设备唯一标识符，例如 "light.living_room"、"climate.bedroom"
        action: 操作类型，常见值包括：
                - turn_on: 打开设备
                - turn_off: 关闭设备
                - set_brightness: 设置亮度（适用于灯光）
                - set_temperature: 设置温度（适用于空调）
                - set_mode: 设置模式（适用于空调）
        params: 额外参数字典，根据 action 的不同而不同：
                - set_brightness: 需要 {"value": 0-100}
                - set_temperature: 需要 {"value": 16-30}
                - set_mode: 需要 {"value": "cool"/"heat"/"fan"}
                其他操作可以传入空字典 {}

    Returns:
        返回操作结果的描述，包括：
        - 操作是否成功
        - 设备的新状态
        - 如果失败，返回错误原因

    Example:
        >>> await control_smart_home_device.ainvoke({
        ...     "device_id": "light.living_room",
        ...     "action": "turn_on",
        ...     "params": {}
        ... })
        "已成功打开客厅灯，当前亮度：100%"

        >>> await control_smart_home_device.ainvoke({
        ...     "device_id": "climate.bedroom",
        ...     "action": "set_temperature",
        ...     "params": {"value": 24}
        ... })
        "已成功将卧室空调温度设置为 24℃"
    """

    # 如果 params 为 None，初始化为空字典
    if params is None:
        params = {}

    try:
        # 获取设备模拟器实例（单例）
        simulator = get_device_simulator()

        # 调用设备控制方法
        result = simulator.control_device(device_id, action, params)

        if result["success"]:
            # 操作成功
            return f"操作成功: {result['message']}"
        else:
            # 操作失败
            return f"操作失败: {result['error']}"

    except Exception as e:
        # 控制过程中出现异常
        print(f"设备控制失败: {e}")
        return f"控制设备时出错: {str(e)}"

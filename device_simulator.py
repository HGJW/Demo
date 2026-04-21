"""
设备模拟器模块

此模块模拟智能家居设备的状态管理，使用内存字典存储设备状态。

主要功能：
- DeviceSimulator 类：单例模式，管理所有设备状态
- 支持设备的控制、查询等操作
"""

from typing import Dict, Any, Optional


class DeviceSimulator:
    """
    智能家居设备模拟器（单例模式）

    使用内存字典模拟所有设备的状态，提供设备的控制、查询等功能。

    设备状态结构:
        device_id -> {
            "state": "on" | "off",
            "brightness": 0-100,  # 仅灯光设备
            "temperature": 16-30, # 仅空调设备
            "mode": "cool" | "heat" | "fan" | "auto"  # 仅空调设备
        }

    Attributes:
        devices: 字典，存储所有设备的状态
    """

    _instance = None  # 单例实例

    def __new__(cls):
        """
        实现单例模式
        """
        if cls._instance is None:
            cls._instance = super(DeviceSimulator, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        """
        初始化设备状态

        创建所有预定义的设备及其初始状态。
        """
        # 设备状态字典
        self.devices: Dict[str, Dict[str, Any]] = {}

        # 初始化所有设备
        # 客厅灯
        self.devices["light.living_room"] = {
            "name": "客厅灯",
            "state": "off",
            "brightness": 100,
            "type": "light"
        }

        # 卧室灯
        self.devices["light.bedroom"] = {
            "name": "卧室灯",
            "state": "off",
            "brightness": 100,
            "type": "light"
        }

        # 厨房灯
        self.devices["light.kitchen"] = {
            "name": "厨房灯",
            "state": "off",
            "brightness": 100,
            "type": "light"
        }

        # 卧室空调
        self.devices["climate.bedroom"] = {
            "name": "卧室空调",
            "state": "off",
            "temperature": 24,
            "mode": "cool",
            "type": "climate"
        }

        # 客厅插座（电视）
        self.devices["switch.living_room_tv"] = {
            "name": "客厅插座（电视）",
            "state": "off",
            "type": "switch"
        }

        print(f"设备模拟器已初始化，共 {len(self.devices)} 个设备")

    def control_device(self, device_id: str, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        控制智能设备

        Args:
            device_id: 设备唯一标识符
            action: 操作类型（turn_on, turn_off, set_brightness, set_temperature, set_mode）
            params: 操作参数（根据 action 类型不同而不同）

        Returns:
            包含 success, message/error 的字典

        Example:
            >>> simulator.control_device("light.living_room", "turn_on", {})
            {"success": True, "message": "已打开客厅灯"}

            >>> simulator.control_device("climate.bedroom", "set_temperature", {"value": 26})
            {"success": True, "message": "已将卧室空调温度设置为 26℃"}
        """

        # 检查设备是否存在
        if device_id not in self.devices:
            return {
                "success": False,
                "error": f"设备不存在: {device_id}"
            }

        device = self.devices[device_id]
        device_type = device["type"]

        # 根据操作类型执行相应操作
        if action == "turn_on":
            # 打开设备
            device["state"] = "on"

            if device_type == "light":
                # 灯光打开时，恢复之前的亮度
                brightness = device.get("brightness", 100)
                return {
                    "success": True,
                    "message": f"已打开{device['name']}，当前亮度：{brightness}%"
                }
            elif device_type == "climate":
                # 空调打开时，恢复之前的设置
                temp = device.get("temperature", 24)
                mode = device.get("mode", "cool")
                return {
                    "success": True,
                    "message": f"已打开{device['name']}，当前温度：{temp}℃，模式：{mode}"
                }
            else:
                return {
                    "success": True,
                    "message": f"已打开{device['name']}"
                }

        elif action == "turn_off":
            # 关闭设备
            device["state"] = "off"
            return {
                "success": True,
                "message": f"已关闭{device['name']}"
            }

        elif action == "set_brightness" and device_type == "light":
            # 设置亮度（仅灯光设备）
            value = params.get("value", 100)

            # 验证亮度值范围
            if not isinstance(value, int) or value < 0 or value > 100:
                return {
                    "success": False,
                    "error": "亮度值必须在 0-100 之间"
                }

            device["brightness"] = value

            if value == 0:
                # 亮度为0时，自动关闭
                device["state"] = "off"
                return {
                    "success": True,
                    "message": f"已将{device['name']}亮度设置为 0%（已关闭）"
                }
            else:
                device["state"] = "on"
                return {
                    "success": True,
                    "message": f"已将{device['name']}亮度设置为 {value}%"
                }

        elif action == "set_temperature" and device_type == "climate":
            # 设置温度（仅空调设备）
            value = params.get("value", 24)

            # 验证温度值范围
            if not isinstance(value, int) or value < 16 or value > 30:
                return {
                    "success": False,
                    "error": "温度值必须在 16-30 之间"
                }

            device["temperature"] = value

            # 如果设备是关闭的，自动打开
            if device["state"] == "off":
                device["state"] = "on"

            return {
                "success": True,
                "message": f"已将{device['name']}温度设置为 {value}℃"
            }

        elif action == "set_mode" and device_type == "climate":
            # 设置模式（仅空调设备）
            value = params.get("value", "cool")

            # 验证模式值
            valid_modes = ["cool", "heat", "fan", "auto"]
            if value not in valid_modes:
                return {
                    "success": False,
                    "error": f"模式值必须是以下之一: {', '.join(valid_modes)}"
                }

            device["mode"] = value

            # 如果设备是关闭的，自动打开
            if device["state"] == "off":
                device["state"] = "on"

            mode_names = {
                "cool": "制冷",
                "heat": "制热",
                "fan": "送风",
                "auto": "自动"
            }

            return {
                "success": True,
                "message": f"已将{device['name']}模式设置为 {mode_names[value]}"
            }

        else:
            # 不支持的操作
            return {
                "success": False,
                "error": f"设备 {device['name']} 不支持操作 {action}"
            }

    def get_device_status(self, device_id: str) -> Optional[Dict[str, Any]]:
        """
        获取单个设备的状态

        Args:
            device_id: 设备唯一标识符

        Returns:
            设备状态字典，如果设备不存在则返回 None

        Example:
            >>> simulator.get_device_status("light.living_room")
            {
                "device_id": "light.living_room",
                "name": "客厅灯",
                "state": {"state": "on", "brightness": 100}
            }
        """

        if device_id not in self.devices:
            return None

        device = self.devices[device_id]

        return {
            "device_id": device_id,
            "name": device["name"],
            "state": device
        }

    def add_device(self, device_id: str, name: str, device_type: str, initial_state: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        添加新设备

        Args:
            device_id: 设备唯一标识符
            name: 设备名称
            device_type: 设备类型（light, climate, switch）
            initial_state: 初始状态参数（可选）

        Returns:
            包含 success, message/error 的字典
        """
        # 检查设备是否已存在
        if device_id in self.devices:
            return {
                "success": False,
                "error": f"设备已存在: {device_id}"
            }

        # 验证设备类型
        valid_types = ["light", "climate", "switch"]
        if device_type not in valid_types:
            return {
                "success": False,
                "error": f"无效的设备类型: {device_type}，必须是: {', '.join(valid_types)}"
            }

        # 创建默认状态
        state = {
            "name": name,
            "state": "off",
            "type": device_type
        }

        # 根据设备类型添加特定属性
        if device_type == "light":
            state["brightness"] = initial_state.get("brightness", 100) if initial_state else 100
        elif device_type == "climate":
            state["temperature"] = initial_state.get("temperature", 24) if initial_state else 24
            state["mode"] = initial_state.get("mode", "cool") if initial_state else "cool"

        # 添加设备
        self.devices[device_id] = state

        return {
            "success": True,
            "message": f"成功添加设备: {name}",
            "device_id": device_id
        }

    def delete_device(self, device_id: str) -> Dict[str, Any]:
        """
        删除设备

        Args:
            device_id: 设备唯一标识符

        Returns:
            包含 success, message/error 的字典
        """
        # 检查设备是否存在
        if device_id not in self.devices:
            return {
                "success": False,
                "error": f"设备不存在: {device_id}"
            }

        device_name = self.devices[device_id]["name"]
        del self.devices[device_id]

        return {
            "success": True,
            "message": f"成功删除设备: {device_name}",
            "device_id": device_id
        }

    def get_all_devices(self) -> Dict[str, Dict[str, Any]]:
        """
        获取所有设备的状态

        Returns:
            包含所有设备状态的字典

        Example:
            >>> simulator.get_all_devices()
            {
                "light.living_room": {"name": "客厅灯", "state": "on", "brightness": 100},
                "climate.bedroom": {"name": "卧室空调", "state": "off", "temperature": 24}
            }
        """

        return self.devices.copy()


# 创建全局单例实例
_device_simulator = None


def get_device_simulator() -> DeviceSimulator:
    """
    获取设备模拟器单例实例

    Returns:
        DeviceSimulator 实例
    """

    global _device_simulator

    if _device_simulator is None:
        _device_simulator = DeviceSimulator()

    return _device_simulator

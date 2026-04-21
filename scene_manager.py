"""
场景管理模块

此模块管理智能家居场景的定义和执行。
场景是一组预定义的设备操作，可以一键执行。

主要功能：
- SceneManager 类：单例模式，管理所有场景
- 支持场景的创建、删除、执行
"""

from typing import Dict, Any, List, Optional
from device_simulator import get_device_simulator


class Scene:
    """
    场景类

    一个场景包含多个设备操作，每个操作指定设备ID、操作类型和参数。

    Attributes:
        scene_id: 场景唯一标识符
        name: 场景名称
        description: 场景描述
        actions: 设备操作列表
    """

    def __init__(self, scene_id: str, name: str, description: str, actions: List[Dict[str, Any]]):
        self.scene_id = scene_id
        self.name = name
        self.description = description
        self.actions = actions


class SceneManager:
    """
    场景管理器（单例模式）

    管理所有场景，提供场景的创建、删除、执行等功能。

    Attributes:
        scenes: 字典，存储所有场景
        device_simulator: 设备模拟器实例
    """

    _instance = None  # 单例实例

    def __new__(cls):
        """
        实现单例模式
        """
        if cls._instance is None:
            cls._instance = super(SceneManager, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        """
        初始化场景

        创建预定义的场景。
        """
        self.scenes: Dict[str, Scene] = {}
        self.device_simulator = get_device_simulator()

        # 创建预定义场景
        self._create_predefined_scenes()

        print(f"场景管理器已初始化，共 {len(self.scenes)} 个场景")

    def _create_predefined_scenes(self):
        """
        创建预定义场景
        """
        # 离家模式 - 关闭所有设备
        self.scenes["away"] = Scene(
            scene_id="away",
            name="离家模式",
            description="关闭所有灯光、空调和插座",
            actions=[
                {"device_id": "light.living_room", "action": "turn_off", "params": {}},
                {"device_id": "light.bedroom", "action": "turn_off", "params": {}},
                {"device_id": "light.kitchen", "action": "turn_off", "params": {}},
                {"device_id": "climate.bedroom", "action": "turn_off", "params": {}},
                {"device_id": "switch.living_room_tv", "action": "turn_off", "params": {}}
            ]
        )

        # 睡眠模式 - 调暗灯光，关闭其他设备
        self.scenes["sleep"] = Scene(
            scene_id="sleep",
            name="睡眠模式",
            description="将卧室灯调暗，关闭客厅和厨房灯，关闭空调和插座",
            actions=[
                {"device_id": "light.bedroom", "action": "set_brightness", "params": {"value": 20}},
                {"device_id": "light.living_room", "action": "turn_off", "params": {}},
                {"device_id": "light.kitchen", "action": "turn_off", "params": {}},
                {"device_id": "climate.bedroom", "action": "turn_off", "params": {}},
                {"device_id": "switch.living_room_tv", "action": "turn_off", "params": {}}
            ]
        )

        # 归家模式 - 打开客厅和厨房灯
        self.scenes["home"] = Scene(
            scene_id="home",
            name="归家模式",
            description="打开客厅和厨房灯，亮度100%",
            actions=[
                {"device_id": "light.living_room", "action": "set_brightness", "params": {"value": 100}},
                {"device_id": "light.kitchen", "action": "set_brightness", "params": {"value": 100}}
            ]
        )

        # 电影模式 - 调暗客厅灯，关闭其他灯
        self.scenes["movie"] = Scene(
            scene_id="movie",
            name="电影模式",
            description="调暗客厅灯，打开插座（电视），关闭卧室和厨房灯",
            actions=[
                {"device_id": "light.living_room", "action": "set_brightness", "params": {"value": 30}},
                {"device_id": "light.bedroom", "action": "turn_off", "params": {}},
                {"device_id": "light.kitchen", "action": "turn_off", "params": {}},
                {"device_id": "switch.living_room_tv", "action": "turn_on", "params": {}}
            ]
        )

    def create_scene(self, scene_id: str, name: str, description: str, actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        创建新场景

        Args:
            scene_id: 场景唯一标识符
            name: 场景名称
            description: 场景描述
            actions: 设备操作列表

        Returns:
            包含 success, message/error 的字典
        """
        # 检查场景是否已存在
        if scene_id in self.scenes:
            return {
                "success": False,
                "error": f"场景已存在: {scene_id}"
            }

        # 创建场景
        self.scenes[scene_id] = Scene(scene_id, name, description, actions)

        return {
            "success": True,
            "message": f"成功创建场景: {name}",
            "scene_id": scene_id
        }

    def delete_scene(self, scene_id: str) -> Dict[str, Any]:
        """
        删除场景

        Args:
            scene_id: 场景唯一标识符

        Returns:
            包含 success, message/error 的字典
        """
        # 检查场景是否存在
        if scene_id not in self.scenes:
            return {
                "success": False,
                "error": f"场景不存在: {scene_id}"
            }

        scene_name = self.scenes[scene_id].name
        del self.scenes[scene_id]

        return {
            "success": True,
            "message": f"成功删除场景: {scene_name}",
            "scene_id": scene_id
        }

    def execute_scene(self, scene_id: str) -> Dict[str, Any]:
        """
        执行场景

        Args:
            scene_id: 场景唯一标识符

        Returns:
            包含 success, message/error, results 的字典
        """
        # 检查场景是否存在
        if scene_id not in self.scenes:
            return {
                "success": False,
                "error": f"场景不存在: {scene_id}"
            }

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
                    "action": action["action"],
                    "result": result
                })

                if not result.get("success"):
                    errors.append(result.get("error", "操作失败"))

            except Exception as e:
                errors.append(f"{action['device_id']}: {str(e)}")

        # 判断执行结果
        success = len(errors) == 0
        message = f"场景执行{'成功' if success else '部分失败'}: {scene.name}"

        return {
            "success": success,
            "message": message,
            "scene_id": scene_id,
            "scene_name": scene.name,
            "results": results,
            "errors": errors
        }

    def get_scene(self, scene_id: str) -> Optional[Dict[str, Any]]:
        """
        获取单个场景的信息

        Args:
            scene_id: 场景唯一标识符

        Returns:
            场景信息字典，如果场景不存在则返回 None
        """
        if scene_id not in self.scenes:
            return None

        scene = self.scenes[scene_id]

        return {
            "scene_id": scene.scene_id,
            "name": scene.name,
            "description": scene.description,
            "actions": scene.actions
        }

    def get_all_scenes(self) -> Dict[str, Dict[str, Any]]:
        """
        获取所有场景

        Returns:
            包含所有场景信息的字典
        """
        result = {}
        for scene_id, scene in self.scenes.items():
            result[scene_id] = {
                "scene_id": scene.scene_id,
                "name": scene.name,
                "description": scene.description,
                "actions": scene.actions
            }
        return result


# 创建全局单例实例
_scene_manager = None


def get_scene_manager() -> SceneManager:
    """
    获取场景管理器单例实例

    Returns:
        SceneManager 实例
    """
    global _scene_manager

    if _scene_manager is None:
        _scene_manager = SceneManager()

    return _scene_manager

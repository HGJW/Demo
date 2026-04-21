"""
对话历史存储模块

此模块负责管理对话历史的存储和检索。
使用JSON文件进行持久化存储。

主要功能：
- ConversationStorage 类：管理对话历史的存储和检索
- 支持添加消息、获取历史、删除会话等操作
"""

import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path


class ConversationStorage:
    """
    对话历史存储类（单例模式）

    使用JSON文件存储对话历史。
    每个会话对应一个文件，文件名为会话ID。

    Attributes:
        storage_dir: 存储目录路径
    """

    _instance = None  # 单例实例

    def __new__(cls, storage_dir: str = "conversations"):
        """
        实现单例模式
        """
        if cls._instance is None:
            cls._instance = super(ConversationStorage, cls).__new__(cls)
            cls._instance._initialize(storage_dir)
        return cls._instance

    def _initialize(self, storage_dir: str):
        """
        初始化存储

        Args:
            storage_dir: 存储目录路径
        """
        self.storage_dir = Path(storage_dir)

        # 创建存储目录
        self.storage_dir.mkdir(exist_ok=True)

        print(f"对话历史存储已初始化，目录: {self.storage_dir}")

    def _get_conversation_file(self, conversation_id: str) -> Path:
        """
        获取对话文件路径

        Args:
            conversation_id: 会话ID

        Returns:
            文件路径
        """
        return self.storage_dir / f"{conversation_id}.json"

    def add_message(self, conversation_id: str, role: str, message: str) -> Dict[str, Any]:
        """
        添加消息到对话历史

        Args:
            conversation_id: 会话ID
            role: 角色（user 或 assistant）
            message: 消息内容

        Returns:
            包含 success, message/error 的字典
        """
        try:
            # 读取现有对话历史
            conversation_file = self._get_conversation_file(conversation_id)
            history = []

            if conversation_file.exists():
                with open(conversation_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)

            # 添加新消息
            new_message = {
                "id": len(history) + 1,
                "role": role,
                "message": message,
                "timestamp": datetime.now().isoformat()
            }

            history.append(new_message)

            # 保存到文件
            with open(conversation_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, ensure_ascii=False, indent=2)

            return {
                "success": True,
                "message": "消息已保存",
                "message_id": new_message["id"]
            }

        except Exception as e:
            print(f"保存消息失败: {e}")
            return {
                "success": False,
                "error": f"保存消息失败: {str(e)}"
            }

    def get_history(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """
        获取对话历史

        Args:
            conversation_id: 会话ID

        Returns:
            包含 conversation_id, history, total 的字典，如果会话不存在则返回 None
        """
        try:
            conversation_file = self._get_conversation_file(conversation_id)

            if not conversation_file.exists():
                return None

            with open(conversation_file, 'r', encoding='utf-8') as f:
                history = json.load(f)

            return {
                "conversation_id": conversation_id,
                "history": history,
                "total": len(history)
            }

        except Exception as e:
            print(f"获取对话历史失败: {e}")
            return None

    def get_all_conversations(self) -> List[Dict[str, Any]]:
        """
        获取所有对话会话

        Returns:
            包含所有会话信息的列表
        """
        try:
            conversations = []

            for file_path in self.storage_dir.glob("*.json"):
                conversation_id = file_path.stem

                with open(file_path, 'r', encoding='utf-8') as f:
                    history = json.load(f)

                if history:
                    first_message = history[0].get("timestamp", "")
                    last_message = history[-1].get("timestamp", "")
                    message_count = len(history)

                    conversations.append({
                        "conversation_id": conversation_id,
                        "first_message_time": first_message,
                        "last_message_time": last_message,
                        "message_count": message_count
                    })

            # 按最后消息时间倒序排序
            conversations.sort(key=lambda x: x["last_message_time"], reverse=True)

            return conversations

        except Exception as e:
            print(f"获取对话列表失败: {e}")
            return []

    def delete_conversation(self, conversation_id: str) -> Dict[str, Any]:
        """
        删除对话会话

        Args:
            conversation_id: 会话ID

        Returns:
            包含 success, message/error 的字典
        """
        try:
            conversation_file = self._get_conversation_file(conversation_id)

            if not conversation_file.exists():
                return {
                    "success": False,
                    "error": f"会话不存在: {conversation_id}"
                }

            conversation_file.unlink()

            return {
                "success": True,
                "message": f"成功删除会话: {conversation_id}"
            }

        except Exception as e:
            print(f"删除对话失败: {e}")
            return {
                "success": False,
                "error": f"删除对话失败: {str(e)}"
            }


# 创建全局单例实例
_conversation_storage = None


def get_conversation_storage() -> ConversationStorage:
    """
    获取对话历史存储单例实例

    Returns:
        ConversationStorage 实例
    """
    global _conversation_storage

    if _conversation_storage is None:
        _conversation_storage = ConversationStorage()

    return _conversation_storage

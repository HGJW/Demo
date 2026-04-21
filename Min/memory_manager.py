
from langchain_core.messages import HumanMessage, AIMessage
from langchain_classic.memory import ConversationBufferWindowMemory

class MemoryManager:
    """管理对话上下文，保持最近 K 轮对话历史

    为什么用 Window Memory 而非完整 Memory？
    - 完整 Memory 会无限增长，导致 token 消耗爆炸
    - Window Memory 只保留最近 K 轮，兼顾上下文和成本
    - K=5 适合数据分析场景：用户通常会连续追问 3-5 轮

    # chat_memory.messages 是一个列表
    
    ConversationBufferWindowMemory
    │
    ├── chat_memory (存储层)
    │   ├── messages: List[BaseMessage]
    │   ├── add_user_message()
    │   ├── add_ai_message()
    │   └── clear()
    │
    └── 其他属性
        ├── k (窗口大小)
        ├── memory_key (变量名)
        └── buffer (窗口内的消息缓存)
    """

    def __init__(self, k: int = 5):
        """初始化记忆管理器

        参数:
            k: 保留的最近对话轮数（一问一答为 1 轮）
        """
        self.memory = ConversationBufferWindowMemory(
            k=k,
            memory_key="chat_history",
            return_messages=True,  # 返回 LangChain Message 对象而非纯文本
            output_key="output",   # AI 回复对应的键名
        )

    def add_user_message(self, message: str):
        """记录用户消息"""
        self.memory.chat_memory.add_user_message(message)

    def add_ai_message(self, message: str):
        """记录 AI 回复"""
        self.memory.chat_memory.add_ai_message(message)

    def get_history(self) -> list:
        """获取对话历史（LangChain Message 列表）"""
        return self.memory.chat_memory.messages

    def get_history_str(self) -> str:
        """获取对话历史的文本格式（用于 prompt 注入）"""
        messages = self.memory.chat_memory.messages
        if not messages:
            return ""

        lines = []
        for msg in messages:
            role = "用户" if isinstance(msg, HumanMessage) else "AI"
            lines.append(f"{role}: {msg.content}")
        return "\n".join(lines)

    def clear(self):
        """清空对话历史（新文件上传时调用）"""
        self.memory.clear()
"""
RAG 检索工具模块

此模块封装了 LangChain Tool，用于搜索智能家居知识库。

主要功能：
- search_knowledge_base: 搜索知识库，返回相关的设备信息、使用技巧等
"""

from langchain.tools import tool
from rag.vectorstore import get_vectorstore


@tool
async def search_knowledge_base(query: str) -> str:
    """
    搜索智能家居知识库，获取设备ID、位置、功能等信息

    当需要查找或控制设备时，应先调用此工具。

    Args:
        query: 搜索查询文本，可以是设备名称、位置或功能描述
                例如："客厅灯"、"卧室空调"、"如何设置睡眠模式"

    Returns:
        返回知识库中最相关的文档内容，包括：
        - 设备ID和名称
        - 设备功能和控制方式
        - 使用技巧和注意事项
        - 故障排查方法

    Example:
        >>> await search_knowledge_base.ainvoke({"query": "客厅灯"})
        "设备ID: light.living_room，名称: 客厅灯，支持操作：turn_on, turn_off, set_brightness..."
    """

    try:
        # 获取向量存储实例
        vectorstore = get_vectorstore()

        # 创建检索器
        # k=3 表示返回最相关的 3 条文档
        retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

        # 执行相似度搜索
        docs = await retriever.ainvoke(query)

        # 如果没有找到相关文档
        if not docs:
            return f"抱歉，知识库中没有找到与 '{query}' 相关的信息。"

        # 拼接搜索结果
        # 将多个文档的内容合并为一个字符串返回
        results = []
        for i, doc in enumerate(docs, 1):
            # doc.page_content 是文档的内容
            # doc.metadata 包含文档的元数据（如果有）
            content = doc.page_content.strip()

            # 格式化输出，添加序号方便阅读
            results.append(f"{i}. {content}")

        return "\n\n".join(results)

    except Exception as e:
        # 搜索过程中出现异常
        print(f"知识库搜索失败: {e}")
        return f"搜索知识库时出错: {str(e)}"

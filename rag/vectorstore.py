"""
向量存储模块

此模块负责初始化和管理 ChromaDB 向量存储。

主要功能：
- 初始化 ChromaDB 实例
- 提供向量检索器接口
"""

from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_community.embeddings import DashScopeEmbeddings
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 向量数据库的持久化目录
PERSIST_DIRECTORY = "./chroma_db"

# 全局变量，缓存向量存储实例
_vectorstore = None
_embeddings = None


def get_embeddings():
    """
    获取 embeddings 实例（单例模式）

    根据环境变量选择使用哪种 embeddings：
    - 如果配置了 DASHSCOPE_API_KEY，使用阿里云 DashScope embeddings（推荐，免费）
    - 如果 EMBEDDINGS_PROVIDER 为 "openai" 且有 LLM_API_KEY，使用 OpenAI embeddings
    - 否则报错

    Returns:
        embeddings 实例
    """

    global _embeddings

    if _embeddings is not None:
        return _embeddings

    # 优先使用 DashScope（阿里云通义千问）
    dashscope_api_key = os.getenv("DASHSCOPE_API_KEY")
    if dashscope_api_key:
        print("使用阿里云 DashScope embeddings（免费，支持中文）")
        try:
            _embeddings = DashScopeEmbeddings(
                model="text-embedding-v2",
                dashscope_api_key=dashscope_api_key
            )
            return _embeddings
        except Exception as e:
            print(f"DashScope embeddings 初始化失败: {e}")
            raise

    # 其次使用 OpenAI embeddings
    provider = os.getenv("EMBEDDINGS_PROVIDER", "openai").lower()
    if provider == "openai" and os.getenv("LLM_API_KEY"):
        print("使用 OpenAI embeddings")
        try:
            _embeddings = OpenAIEmbeddings(
                openai_api_key=os.getenv("LLM_API_KEY"),
                openai_api_base=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
            )
            return _embeddings
        except Exception as e:
            print(f"OpenAI embeddings 初始化失败: {e}")
            raise
    else:
        raise ValueError(
            "未找到可用的 embeddings 配置。\n"
            "请配置以下之一：\n"
            "1. DASHSCOPE_API_KEY（推荐，免费）\n"
            "2. EMBEDDINGS_PROVIDER=openai 和 LLM_API_KEY"
        )


def get_vectorstore() -> Chroma:
    """
    获取 ChromaDB 向量存储实例（单例模式）

    此函数会：
    1. 检查是否已初始化向量存储
    2. 如果未初始化，从持久化目录加载
    3. 如果持久化目录不存在，返回一个空实例（需要先运行 loader 脚本）

    Returns:
        Chroma 向量存储实例

    Raises:
        Exception: 如果向量数据库初始化失败或不存在
    """

    global _vectorstore

    # 如果已经初始化过，直接返回缓存的实例
    if _vectorstore is not None:
        return _vectorstore

    try:
        # 获取 embeddings 实例
        embeddings = get_embeddings()

        # 从持久化目录加载向量存储
        # 如果目录不存在，ChromaDB 会创建一个空的存储
        _vectorstore = Chroma(
            persist_directory=PERSIST_DIRECTORY,
            embedding_function=embeddings
        )

        # 检查是否有数据
        # 尝试获取集合统计信息
        collection_count = _vectorstore._collection.count()

        if collection_count == 0:
            print("警告: 向量数据库为空，请先运行 'python -m rag.loader' 初始化知识库")
        else:
            print(f"向量数据库已加载，包含 {collection_count} 条文档")

        return _vectorstore

    except Exception as e:
        print(f"加载向量数据库失败: {e}")
        raise

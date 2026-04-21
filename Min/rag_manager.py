"""
RAG 管理器：负责分析洞察的索引和检索

由于 ChromaDB 在 Windows 环境下存在兼容性问题，
使用内存存储 + DashScope embeddings 实现语义搜索
"""

import os
from typing import List, Dict, Optional
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_community.embeddings import DashScopeEmbeddings
from dotenv import load_dotenv

load_dotenv()


class MemoryRAGManager:
    """内存版 RAG 管理器：避免 ChromaDB 兼容性问题"""

    def __init__(self, llm: ChatOpenAI):
        self.llm = llm
        self.embeddings = self._get_embeddings()
        self.documents = []  # 存储 (document, embedding)
        self.doc_embeddings = None

    # =========================
    # Embedding
    # =========================
    def _get_embeddings(self):
        """获取 DashScope embeddings"""
        dashscope_api_key = os.getenv("DASHSCOPE_API_KEY")
        if not dashscope_api_key:
            raise ValueError("未配置 DASHSCOPE_API_KEY")

        print("[Embedding] 使用阿里云 DashScope embeddings（免费，支持中文）")
        try:
            embeddings = DashScopeEmbeddings(
                model="text-embedding-v2",
                dashscope_api_key=dashscope_api_key
            )
            return embeddings
        except Exception as e:
            print(f"[Embedding] DashScope 初始化失败: {e}")
            raise

    # =========================
    # Index
    # =========================
    def index_insight(
        self,
        query: str,
        analysis_result: str,
        metadata: Optional[Dict] = None,
    ):
        """索引洞察"""
        summary = self._summarize_for_index(analysis_result)

        # 生成 embedding
        try:
            embedding = self.embeddings.embed_query(summary)
        except Exception as e:
            print(f"[RAG] Embedding 生成失败: {e}")
            return

        doc = Document(
            page_content=summary,
            metadata={"original_query": query, **(metadata or {})},
        )

        self.documents.append((doc, np.array(embedding)))

        # 更新 embedding 矩阵
        self.doc_embeddings = np.array([emb for _, emb in self.documents])

        print(f"[RAG] 已索引洞察: {query} (总数: {len(self.documents)})")

    # =========================
    # Retrieve（语义搜索）
    # =========================
    def search_insights(self, query: str, k: int = 3) -> List[Document]:
        """使用语义搜索检索相关洞察"""
        if not self.documents:
            return []

        # 生成查询的 embedding
        try:
            query_embedding = np.array(self.embeddings.embed_query(query)).reshape(1, -1)
        except Exception as e:
            print(f"[RAG] 查询 embedding 生成失败: {e}")
            return []

        # 计算余弦相似度
        similarities = cosine_similarity(query_embedding, self.doc_embeddings)[0]

        # 获取前 k 个最相似的文档索引
        top_k_indices = np.argsort(similarities)[::-1][:k]

        # 返回前 k 个文档
        results = [self.documents[i][0] for i in top_k_indices]
        return results

    # =========================
    # Format
    # =========================
    def format_context(self, docs: List[Document]) -> str:
        """格式化检索结果"""
        if not docs:
            return "没有找到相关记录"

        return "\n\n".join(
            f"[记录{i+1}] (来源: {d.metadata.get('original_query')})\n{d.page_content}"
            for i, d in enumerate(docs)
        )

    # =========================
    # Summarize
    # =========================
    def _summarize_for_index(self, text: str) -> str:
        """为索引生成摘要"""
        from prompts import DATA_ANALYSIS_SYSTEM_PROMPT

        chain = (
            ChatPromptTemplate.from_template(DATA_ANALYSIS_SYSTEM_PROMPT)
            | self.llm
            | StrOutputParser()
        )

        try:
            return chain.invoke({"analysis_text": text})
        except Exception as e:
            print(f"[RAG] 摘要生成失败: {e}，使用原文截断")
            return text[:500]

    # =========================
    # Clear
    # =========================
    def clear_collection(self):
        """清空文档库"""
        self.documents = []
        self.doc_embeddings = None
        print("[RAG] 已清空文档库")

    # =========================
    # ✅ 内置测试
    # =========================
    def run_self_test(self):
        """运行自检"""
        print("\n===== RAG 自检开始 =====")

        # 1️⃣ 清空
        self.clear_collection()

        # 2️⃣ 写入测试数据
        print("[Test] 写入测试数据")
        self.index_insight(
            query="用户增长分析",
            analysis_result="用户增长主要来自新用户注册，转化率提升20%。",
        )
        self.index_insight(
            query="销售分析",
            analysis_result="销售额增长30%，主要由老客户复购驱动。",
        )

        # 3️⃣ 检索测试
        print("[Test] 执行语义搜索")
        docs = self.search_insights("用户增长情况如何")

        # 4️⃣ 输出结果
        print("\n[Test] 检索结果：")
        for d in docs:
            print("-", d.page_content[:80])

        # 5️⃣ 格式化测试
        context = self.format_context(docs)
        print("\n[Test] 格式化上下文：\n")
        print(context)

        print("\n===== RAG 自检完成 =====\n")


# =========================
# ✅ 直接运行测试
# =========================
if __name__ == "__main__":
    print("启动内存版 RAG 测试...")

    llm = ChatOpenAI(
        api_key=os.getenv("LLM_API_KEY"),
        base_url=os.getenv("LLM_BASE_URL"),
        model=os.getenv("LLM_MODEL_ID"),
        timeout=10,
    )

    rag = MemoryRAGManager(llm)

    rag.run_self_test()

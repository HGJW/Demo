"""
知识库加载脚本

此脚本用于初始化智能家居知识库，将预定义的知识文档存储到 ChromaDB 向量数据库中。

使用方法：
    python -m rag.loader

功能：
1. 定义 8-10 条智能家居相关知识
2. 使用 DashScope embeddings 生成向量
3. 存入 ChromaDB 并持久化到 ./chroma_db 目录
"""

import os
from dotenv import load_dotenv
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.documents import Document

# 加载环境变量
load_dotenv()

# 向量数据库的持久化目录
PERSIST_DIRECTORY = "./chroma_db"

# 定义智能家居知识库文档
# 每个文档包含页面的内容和可选的元数据
KNOWLEDGE_BASE = [
    {
        "content": """设备ID: light.living_room
设备名称: 客厅灯
设备类型: 灯光
位置: 客厅
支持的操作:
- turn_on: 打开灯光
- turn_off: 关闭灯光
- set_brightness: 设置亮度（范围: 0-100，默认: 100）
使用方法: "打开客厅的灯"、"关闭客厅的灯"、"把客厅灯调到50%"
注意事项: 亮度设置为0时，灯光会自动关闭""",
        "metadata": {"device_id": "light.living_room", "type": "light", "location": "living_room"}
    },
    {
        "content": """设备ID: light.bedroom
设备名称: 卧室灯
设备类型: 灯光
位置: 卧室
支持的操作:
- turn_on: 打开灯光
- turn_off: 关闭灯光
- set_brightness: 设置亮度（范围: 0-100，默认: 100）
使用方法: "打开卧室的灯"、"把卧室灯调暗一点"
注意事项: 卧室灯建议亮度设置为30-50，避免过亮影响睡眠""",
        "metadata": {"device_id": "light.bedroom", "type": "light", "location": "bedroom"}
    },
    {
        "content": """设备ID: climate.bedroom
设备名称: 卧室空调
设备类型: 空调
位置: 卧室
支持的操作:
- turn_on: 打开空调
- turn_off: 关闭空调
- set_temperature: 设置温度（范围: 16-30，默认: 24）
- set_mode: 设置模式
  * cool: 制冷模式
  * heat: 制热模式
  * fan: 送风模式
  * auto: 自动模式
使用方法: "把卧室空调打开"、"把空调调到26度"、"空调切换到制冷模式"
注意事项: 设置温度时，建议夏季26-28℃，冬季18-22℃""",
        "metadata": {"device_id": "climate.bedroom", "type": "climate", "location": "bedroom"}
    },
    {
        "content": """设备ID: switch.living_room_tv
设备名称: 客厅插座（电视）
设备类型: 插座
位置: 客厅
支持的操作:
- turn_on: 打开插座（给电视供电）
- turn_off: 关闭插座（断开电视电源）
使用方法: "打开客厅的电视"、"关掉电视的插座"
注意事项: 关闭插座会完全断开电视电源，建议在长时间不使用时操作""",
        "metadata": {"device_id": "switch.living_room_tv", "type": "switch", "location": "living_room"}
    },
    {
        "content": """设备ID: light.kitchen
设备名称: 厨房灯
设备类型: 灯光
位置: 厨房
支持的操作:
- turn_on: 打开灯光
- turn_off: 关闭灯光
- set_brightness: 设置亮度（范围: 0-100，默认: 100）
使用方法: "打开厨房灯"、"把厨房灯开到最亮"
注意事项: 厨房操作时建议保持高亮度（80-100）以确保安全""",
        "metadata": {"device_id": "light.kitchen", "type": "light", "location": "kitchen"}
    },
    {
        "content": """离家模式使用方法:
1. 关闭所有灯光
2. 关闭所有空调
3. 关闭所有插座
4. 如果有安防设备，设置为布防状态
5. 设置智能锁为离家模式（如果有）

启动方法: "启动离家模式"、"我要出门了"
效果: 节省能源，提高安全性

取消方法: "取消离家模式"、"我回来了"（会自动恢复常用设备）
注意事项: 离家模式会关闭所有设备，确保没有重要设备在运行""",
        "metadata": {"type": "usage_tip", "topic": "away_mode"}
    },
    {
        "content": """睡眠模式使用方法:
1. 关闭客厅、厨房等公共区域的灯光
2. 将卧室灯调至30-50%亮度
3. 卧室空调调至26-28℃，使用制冷或自动模式
4. 关闭所有插座（如果不需要夜间充电）
5. 关闭或静音安防设备（如果有）

启动方法: "启动睡眠模式"、"我要睡觉了"、"晚安"
效果: 营造舒适的睡眠环境，降低能耗

取消方法: "取消睡眠模式"、"我醒了"（会恢复白天常用设备）
注意事项: 睡眠模式只影响卧室和公共区域，书房等独立区域不受影响""",
        "metadata": {"type": "usage_tip", "topic": "sleep_mode"}
    },
    {
        "content": """常见故障排查方法:

1. 灯光无法打开
   - 检查插座是否供电
   - 检查灯泡是否损坏
   - 尝试重新启动设备："重启客厅的灯"

2. 空调无法启动
   - 检查电源是否正常
   - 检查滤网是否需要清洗
   - 检查温度设置是否合理

3. 设备响应延迟
   - 检查网络连接
   - 尝试重新加载智能中心："重置智能中心"

4. 无法连接到智能中心
   - 检查 Wi-Fi 连接
   - 重启路由器
   - 确认智能中心在线状态

如果以上方法都无法解决问题，请联系技术支持。""",
        "metadata": {"type": "troubleshooting"}
    },
    {
        "content": """常用场景控制技巧:

1. "我要看电影"
   - 自动调暗客厅灯（亮度20%）
   - 打开客厅插座（电视）
   - 其他房间灯光保持关闭

2. "我要看书"
   - 打开书房灯（亮度100%）
   - 关闭电视插座
   - 其他房间灯光关闭

3. "我要做饭"
   - 打开厨房灯（亮度100%）
   - 关闭卧室灯
   - 客厅灯调至中等亮度（50%）

4. "回家模式"
   - 打开客厅灯（亮度70%）
   - 打开卧室空调（26℃制冷）
   - 取消离家模式设置

5. "早上好"
   - 打开所有房间的灯（亮度50%）
   - 关闭所有空调
   - 播放轻音乐（如果有智能音箱）""",
        "metadata": {"type": "usage_tip", "topic": "scenarios"}
    }
]


def main():
    """
    主函数：初始化向量数据库

    执行步骤：
    1. 检查环境变量是否配置
    2. 创建文档列表
    3. 初始化 ChromaDB
    4. 添加文档到向量数据库
    5. 持久化到磁盘
    """

    print("=" * 50)
    print("开始初始化智能家居知识库...")
    print("=" * 50)

    # 获取 API Key
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        print("错误: 未找到 DASHSCOPE_API_KEY")
        return

    print(f"API Key: {api_key[:10]}...")

    # 初始化 embeddings
    print("\n正在初始化 DashScope embeddings...")
    embeddings = DashScopeEmbeddings(
        model="text-embedding-v2",
        dashscope_api_key=api_key
    )
    print("✓ Embeddings 初始化成功")

    # 创建文档
    print("\n正在创建知识库文档...")
    documents = [Document(page_content=item["content"], metadata=item.get("metadata", {}))
                 for item in KNOWLEDGE_BASE]
    print(f"✓ 已创建 {len(documents)} 条文档")

    # 初始化向量存储
    print("\n正在初始化向量存储...")
    try:
        # 清理旧数据
        if os.path.exists(PERSIST_DIRECTORY):
            import shutil
            shutil.rmtree(PERSIST_DIRECTORY)
            print("✓ 已清理旧的向量数据库")

        # 创建向量存储
        vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=embeddings,
            persist_directory=PERSIST_DIRECTORY
        )

        # 持久化
        vectorstore.persist()

        print(f"\n✓ 向量数据库已创建: {PERSIST_DIRECTORY}")
        print(f"✓ 共存储 {len(documents)} 条文档")

        # 测试搜索
        print("\n正在测试向量检索...")
        test_query = "客厅灯"
        retriever = vectorstore.as_retriever(search_kwargs={"k": 1})
        results = retriever.invoke(test_query)

        if results:
            print(f"✓ 测试查询: '{test_query}'")
            print(f"✓ 搜索结果: {results[0].page_content[:80]}...")
            print("\n" + "=" * 50)
            print("知识库初始化成功！")
            print("=" * 50)
        else:
            print("警告: 测试搜索未返回结果")

    except Exception as e:
        print(f"\n✗ 初始化失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

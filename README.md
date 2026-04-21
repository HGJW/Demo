# 智能家居助手 MVP

基于 LangGraph 和 RAG 的智能家居控制系统，支持自然语言对话控制智能设备。

## 项目特性

- 🤖 **LangGraph 工作流**: 使用 LangGraph 构建智能对话流程
- 🔍 **RAG 向量检索**: 集成 ChromaDB 向量数据库，智能检索设备信息
- 💬 **自然语言交互**: 支持自然语言对话控制设备
- 🎨 **现代前端界面**: 使用 TailwindCSS 构建的响应式聊天界面
- 🏠 **设备模拟**: 内置设备模拟器，无需真实硬件

## 项目结构

```
.
├── main.py                 # FastAPI 入口，定义 API 路由
├── models.py               # Pydantic 请求/响应模型
├── device_simulator.py     # 模拟智能家居设备
├── graph/                  # LangGraph 图相关模块
│   ├── __init__.py
│   ├── state.py           # LangGraph 状态定义
│   ├── nodes.py           # 图节点函数
│   └── builder.py         # 构建并编译 LangGraph 图
├── tools/                  # LangChain 工具
│   ├── __init__.py
│   ├── device_control.py  # 设备控制工具
│   └── rag_tool.py        # RAG 检索工具
├── rag/                    # RAG 相关模块
│   ├── __init__.py
│   ├── vectorstore.py     # ChromaDB 向量存储初始化
│   └── loader.py          # 知识库数据加载脚本
├── static/                 # 静态文件
│   └── index.html          # 前端聊天界面
├── requirements.txt        # 依赖清单
└── .env.example            # 环境变量示例
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件并配置 OpenAI API Key：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 OpenAI API Key：

```
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_BASE_URL=https://api.openai.com/v1
```

### 3. 初始化知识库

运行知识库加载脚本，将预定义的智能家居知识存入向量数据库：

```bash
python -m rag.loader
```

### 4. 启动服务

```bash
uvicorn main:app --reload
```

或者直接运行：

```bash
python main.py
```

### 5. 访问应用

打开浏览器访问：

- **前端界面**: http://localhost:8000/static/index.html
- **API 文档**: http://localhost:8000/docs

## 使用示例

在聊天界面中尝试以下指令：

- "打开客厅的灯"
- "把卧室空调调到26度"
- "把客厅灯调到50%"
- "启动离家模式"
- "我要睡觉了"（启动睡眠模式）
- "把所有灯都关掉"

## 模拟设备列表

项目内置以下模拟设备：

| 设备ID | 设备名称 | 类型 | 支持操作 |
|--------|----------|------|----------|
| light.living_room | 客厅灯 | 灯光 | 开关、亮度调节 |
| light.bedroom | 卧室灯 | 灯光 | 开关、亮度调节 |
| light.kitchen | 厨房灯 | 灯光 | 开关、亮度调节 |
| climate.bedroom | 卧室空调 | 空调 | 开关、温度设置、模式设置 |
| switch.living_room_tv | 客厅插座（电视） | 插座 | 开关 |

## API 接口

### POST /chat

发送聊天消息

**请求体：**
```json
{
  "message": "打开客厅的灯",
  "conversation_id": "可选的会话ID"
}
```

**响应：**
```json
{
  "response": "已成功打开客厅灯，当前亮度：100%",
  "conversation_id": "conv_123456"
}
```

### GET /devices

获取所有设备状态

**响应：**
```json
{
  "light.living_room": {
    "device_id": "light.living_room",
    "name": "客厅灯",
    "state": {
      "name": "客厅灯",
      "state": "on",
      "brightness": 100,
      "type": "light"
    }
  }
}
```

### POST /device/control

直接控制设备（供调试使用）

**请求体：**
```json
{
  "device_id": "light.living_room",
  "action": "turn_on",
  "params": {}
}
```

**响应：**
```json
{
  "success": true,
  "message": "操作成功: 已打开客厅灯，当前亮度：100%"
}
```

## 技术栈

- **后端**: FastAPI + LangGraph + LangChain + ChromaDB + OpenAI API
- **前端**: HTML5 + TailwindCSS + 原生 JavaScript
- **数据库**: ChromaDB（向量数据库）

## 开发说明

### 代码规范

- 所有注释使用中文
- 使用 Python 3.10+ 语法
- 类型提示要完整
- 代码结构清晰，按功能分文件

### 添加新设备

在 `device_simulator.py` 的 `_initialize()` 方法中添加新设备：

```python
self.devices["light.new_room"] = {
    "name": "新房间灯",
    "state": "off",
    "brightness": 100,
    "type": "light"
}
```

同时在 `rag/loader.py` 的 `KNOWLEDGE_BASE` 中添加相应的知识文档。

### 自定义知识库

编辑 `rag/loader.py` 中的 `KNOWLEDGE_BASE` 列表，添加新的知识文档。

## 故障排查

### 1. 向量数据库初始化失败

**问题**: `python -m rag.loader` 报错

**解决方案**:
- 检查 `.env` 文件中的 `OPENAI_API_KEY` 是否正确
- 确认网络连接正常
- 检查 API 余额是否充足

### 2. 聊天接口返回错误

**问题**: 发送消息后返回 500 错误

**解决方案**:
- 确认已成功初始化向量数据库
- 检查 `chroma_db` 目录是否存在
- 查看控制台日志获取详细错误信息

### 3. 设备控制失败

**问题**: 提示设备不存在或操作不支持

**解决方案**:
- 检查设备ID是否正确（查看 `/devices` 接口返回的设备列表）
- 确认操作类型和参数是否正确
- 查看设备类型支持的操作

## 许可证

MIT License

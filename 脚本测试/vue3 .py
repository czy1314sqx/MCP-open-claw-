# -*- coding: utf-8 -*-
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import dashscope
from dashscope import Generation

# ========== 初始化 FastAPI ==========
app = FastAPI(title="千问大模型接入服务")

# 配置 CORS，允许前端跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],  # Vue 默认端口
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== 配置 DashScope API Key ==========
# 强烈建议从环境变量读取，不要硬编码！
DASHSCOPE_API_KEY = os.environ.get("DASHSCOPE_API_KEY")
if not DASHSCOPE_API_KEY:
    raise ValueError("环境变量 DASHSCOPE_API_KEY 未设置")
dashscope.api_key = DASHSCOPE_API_KEY

# ========== 定义请求/响应模型 ==========
class ChatRequest(BaseModel):
    message: str
    model: str = "qwen-max"          # 可选，默认使用 max
    stream: bool = False             # 是否流式输出
    history: list = []               # 可选，多轮对话历史

class ChatResponse(BaseModel):
    reply: str
    model: str
    usage: dict | None = None

# ========== 核心聊天接口 ==========
@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """
    接收前端消息，调用千问模型，返回回复
    """
    try:
        # 构建 messages 历史
        messages = []
        # 可以加入 system prompt
        messages.append({"role": "system", "content": "你是一个智能客服助手，请友好、专业地回答用户问题。"})
        
        # 添加历史对话（如果有）
        for turn in req.history:
            messages.append({"role": turn["role"], "content": turn["content"]})
        
        # 添加当前用户消息
        messages.append({"role": "user", "content": req.message})

        # 调用 DashScope SDK（非流式）
        response = Generation.call(
            model=req.model,
            messages=messages,
            result_format='message'
        )

        if response.status_code == 200:
            reply = response.output.choices[0].message.content
            usage = {
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
                "total_tokens": response.usage.total_tokens
            }
            return ChatResponse(reply=reply, model=req.model, usage=usage)
        else:
            raise HTTPException(status_code=500, detail=f"模型调用失败: {response.message}")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ========== 健康检查 ==========
@app.get("/api/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
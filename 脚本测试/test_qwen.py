# -*- coding: utf-8 -*-
import sys
import io
import dashscope
from dashscope import Generation

# 强制标准输出为 UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 【重要】请填入您的真实 API Key
dashscope.api_key = "sk-2a9e439a040a46ccac1c9d1028e5bff9"

def ask_qwen(prompt):
    try:
        print("正在调用 qwen-max 模型...")
        response = Generation.call(
            model='qwen-max',
            prompt=prompt,
            result_format='message'
        )
        if response.status_code == 200:
            answer = response.output.choices[0].message.content
            # 同时输出到控制台和文件
            print("✅ 回答：")
            print(answer)
            with open("output.txt", "w", encoding="utf-8") as f:
                f.write(answer)
            print("\n回答已保存至 output.txt")
        else:
            print(f"❌ 错误：{response.code} - {response.message}")
    except Exception as e:
        print(f"❌ 异常：{e}")

if __name__ == "__main__":
    ask_qwen("用Python写一个计算斐波那契数列的函数")
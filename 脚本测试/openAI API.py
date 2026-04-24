import os

from openai import OpenAI


def main():
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        raise ValueError("请先设置环境变量 DASHSCOPE_API_KEY")

    client = OpenAI(
        api_key="sk-2a9e439a040a46ccac1c9d1028e5bff9",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )

    completion = client.chat.completions.create(
        model="qwen-max",
        messages=[
            {"role": "system", "content": "你是一个有帮助的助手。"},
            {"role": "user", "content": "请做个自我介绍。"},
        ],
        temperature=0.7,
    )

    print(completion.choices[0].message.content)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"错误信息：{exc}")

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib import error, request

WECHAT_PORT = int(os.getenv("WECHAT_PORT", "30001"))
LISTEN_HOST = os.getenv("BOT_HOST", "127.0.0.1")
LISTEN_PORT = int(os.getenv("BOT_PORT", "8000"))
CALLBACK_PATH = os.getenv("CALLBACK_PATH", "/receiveChatBotMsg")


def post_json(url, payload, timeout=10):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def send_text(wxid, text):
    payload = {"wxid": wxid, "msg": text}
    url = f"http://127.0.0.1:{WECHAT_PORT}/SendTextMsg"
    return post_json(url, payload)


def pick_first(data, keys, default=""):
    for key in keys:
        value = data.get(key)
        if value not in (None, ""):
            return value
    return default


def normalize_message(payload):
    sender = pick_first(
        payload,
        [
            "wxid",
            "from_wxid",
            "fromWxid",
            "fromusr",
            "sender",
            "talker",
            "from_user",
        ],
    )
    content = pick_first(payload, ["content", "msg", "message", "text"])
    msg_type = pick_first(payload, ["msgtype", "type", "MsgType"], "0")
    is_self = str(pick_first(payload, ["isSendMsg", "is_self", "from_self"], "0")) in ("1", "true", "True")
    return {
        "sender": sender,
        "content": content.strip(),
        "msg_type": str(msg_type),
        "is_self": is_self,
        "raw": payload,
    }


def generate_reply(message):
    """
    这里先放一个最稳的默认回复。
    你后面可以把它替换成任意机器人接口：
    1. OpenAI
    2. 千问
    3. DeepSeek
    4. Coze / Dify / 自建模型服务
    """
    text = message["content"]
    if text in ("hi", "hello", "你好"):
        return "你好，我已接入微信机器人。"
    return f"收到：{text}"


class WechatBotHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != CALLBACK_PATH:
            self.send_error(404, "Not Found")
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length).decode("utf-8", errors="replace")

        try:
            payload = json.loads(raw_body) if raw_body else {}
        except json.JSONDecodeError:
            self.send_error(400, "Invalid JSON")
            return

        print("=" * 50)
        print("[收到回调]")
        print(json.dumps(payload, indent=4, ensure_ascii=False))

        message = normalize_message(payload)

        try:
            if message["is_self"]:
                print("[跳过] 自己发送的消息")
            elif message["msg_type"] != "1":
                print(f"[跳过] 当前仅处理文本消息，msg_type={message['msg_type']}")
            elif not message["sender"] or not message["content"]:
                print("[跳过] 消息缺少 sender 或 content")
            else:
                reply = generate_reply(message)
                result = send_text(message["sender"], reply)
                print("[已回复]")
                print(json.dumps(result, indent=4, ensure_ascii=False))
        except error.URLError as exc:
            print(f"[错误] 回复发送失败: {exc}")
        except Exception as exc:
            print(f"[错误] 回调处理失败: {exc}")

        response = {"code": 0, "msg": "ok"}
        body = json.dumps(response, ensure_ascii=False).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


def main():
    server = ThreadingHTTPServer((LISTEN_HOST, LISTEN_PORT), WechatBotHandler)
    print(f"[启动] 微信机器人回调服务已启动: http://{LISTEN_HOST}:{LISTEN_PORT}{CALLBACK_PATH}")
    print(f"[提示] 请把微信框架回调地址配置成: http://{LISTEN_HOST}:{LISTEN_PORT}{CALLBACK_PATH}")
    server.serve_forever()


if __name__ == "__main__":
    main()

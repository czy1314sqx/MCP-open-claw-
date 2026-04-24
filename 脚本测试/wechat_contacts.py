import csv
import json
import random
import socket
import sys
import time
from pathlib import Path

import requests

MANAGER_PORT = 29999
BUSINESS_PORT = 30001
CONTACT_TYPE = "1"
OUTPUT_JSON = Path("wechat_contacts.json")
OUTPUT_FRIEND_CSV = Path("wechat_contacts_friend.csv")
OUTPUT_CHATROOM_CSV = Path("wechat_contacts_chatroom.csv")


def is_port_open(port, host="127.0.0.1", timeout=1):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        return sock.connect_ex((host, port)) == 0


def call_wechat_api(port, endpoint, payload=None):
    url = f"http://127.0.0.1:{port}/{endpoint}"

    try:
        resp = requests.post(url, json=payload, timeout=10)
        print("=" * 50)
        print(f"请求 URL: {url}")
        print(f"HTTP 状态码: {resp.status_code}")
        print(f"响应头: {dict(resp.headers)}")
        print(f"原始响应内容 (repr): {repr(resp.text[:500])}")
        print("=" * 50)

        resp.raise_for_status()

        body = resp.text.strip()
        if not body:
            print(f"[警告] 接口 `{endpoint}` 已连通，但响应体为空。")
            return None

        return resp.json()
    except requests.exceptions.ConnectionError:
        print(f"[错误] 无法连接到 {url}")
        return None
    except requests.exceptions.JSONDecodeError as exc:
        print(f"[错误] JSON 解析失败: {exc}")
        print(f"无法解析的内容: {resp.text}")
        return None
    except Exception as exc:
        print(f"[错误] 请求失败: {exc}")
        return None


def start_managed_wechat(start_port):
    payload = {
        "StartPort": str(start_port),
        "RDV": f"{random.randint(0, 16**8 - 1):08x}",
        "CallBackURL": "",
    }
    return call_wechat_api(MANAGER_PORT, "StartWechat", payload)


def ensure_business_port(start_port):
    if is_port_open(start_port):
        print(f"[信息] 业务端口 {start_port} 已就绪")
        return True

    print(f"[检查] 业务端口 {start_port} 未监听，尝试自动拉起受控微信实例...")
    result = start_managed_wechat(start_port)
    if result is None:
        return False

    for _ in range(10):
        time.sleep(1)
        if is_port_open(start_port):
            print(f"[成功] 业务端口 {start_port} 已启动")
            return True

    print(f"[失败] 管理器返回启动成功，但业务端口 {start_port} 仍未监听。")
    print("[建议] 关闭手动启动的微信后再试，或检查微信版本是否与框架兼容。")
    return False


def fetch_contacts(contact_type=CONTACT_TYPE):
    payload = {"type": str(contact_type)}
    return call_wechat_api(BUSINESS_PORT, "GetFriendAndChatRoomList", payload)


def extract_contact_sections(data):
    sections = {}

    if isinstance(data, list):
        sections["rows"] = data
        return sections

    if not isinstance(data, dict):
        return sections

    mappings = {
        "friend": ("friend", "friends", "FriendList"),
        "chatroom": ("chatroom", "chatrooms", "ChatRoomList"),
        "rows": ("data", "list", "rows", "contacts", "ContactList"),
    }

    for section_name, candidates in mappings.items():
        for key in candidates:
            value = data.get(key)
            if isinstance(value, list):
                sections[section_name] = value
                break

    return sections


def pick_columns(rows):
    preferred = [
        "wxid",
        "nickname",
        "remark",
        "account",
        "type",
        "avatar",
        "customAccount",
        "bigHeadImgUrl",
        "smallHeadImgUrl",
    ]
    keys = []
    seen = set()

    for key in preferred:
        if any(isinstance(row, dict) and key in row for row in rows):
            keys.append(key)
            seen.add(key)

    for row in rows:
        if not isinstance(row, dict):
            continue
        for key in row.keys():
            if key not in seen:
                keys.append(key)
                seen.add(key)

    return keys


def save_json(data, path):
    path.write_text(
        json.dumps(data, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[成功] 已保存 JSON: {path.resolve()}")


def save_csv(rows, path):
    if not rows or not all(isinstance(row, dict) for row in rows):
        print("[警告] 返回结果不是标准字典列表，跳过 CSV 导出。")
        return

    fieldnames = pick_columns(rows)
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})

    print(f"[成功] 已保存 CSV: {path.resolve()}")


def main():
    print(f"[信息] 管理端口: {MANAGER_PORT}")
    print(f"[信息] 业务端口: {BUSINESS_PORT}")
    print(f"[信息] 通讯录抓取类型: {CONTACT_TYPE}")

    if not ensure_business_port(BUSINESS_PORT):
        return 1

    print("\n[检查] 正在抓取好友和群清单...")
    data = fetch_contacts(CONTACT_TYPE)
    if data is None:
        print("[失败] 未获取到通讯录数据")
        return 1

    sections = extract_contact_sections(data)
    friend_rows = sections.get("friend", [])
    chatroom_rows = sections.get("chatroom", [])
    generic_rows = sections.get("rows", [])

    print(f"[信息] 好友数量: {len(friend_rows)}")
    print(f"[信息] 群数量: {len(chatroom_rows)}")
    if generic_rows:
        print(f"[信息] 其他列表记录数: {len(generic_rows)}")

    save_json(data, OUTPUT_JSON)
    if friend_rows:
        save_csv(friend_rows, OUTPUT_FRIEND_CSV)
    if chatroom_rows:
        save_csv(chatroom_rows, OUTPUT_CHATROOM_CSV)
    if not friend_rows and not chatroom_rows and generic_rows:
        save_csv(generic_rows, Path("wechat_contacts.csv"))

    preview = friend_rows[:5] or chatroom_rows[:5] or generic_rows[:5]
    if preview:
        print("\n[预览] 前 5 条记录:")
        print(json.dumps(preview, indent=4, ensure_ascii=False))
    else:
        print("\n[提示] 已拿到原始响应，但暂未识别出标准列表结构。")
        print("请先查看 wechat_contacts.json 里的真实字段。")

    return 0


if __name__ == "__main__":
    sys.exit(main())

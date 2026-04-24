

import json
import random
import socket
import time

import requests

# 管理端口和业务端口不是同一个。
MANAGER_PORT = 29999
BUSINESS_PORT = 30001


def is_port_open(port, host="127.0.0.1", timeout=1):
    """
    检查本地端口是否处于监听状态。
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        return sock.connect_ex((host, port)) == 0


def call_wechat_api(port, endpoint, payload=None):
    """
    统一调用本地微信接口，并对“空响应体”做单独诊断。
    """
    url = f"http://127.0.0.1:{port}/{endpoint}"

    try:
        resp = requests.post(url, json=payload, timeout=10)

        print("=" * 50)
        print(f"请求 URL: {url}")
        print(f"HTTP 状态码: {resp.status_code}")
        print(f"响应头: {dict(resp.headers)}")
        print(f"原始响应内容 (repr): {repr(resp.text)}")
        print("=" * 50)

        resp.raise_for_status()

        body = resp.text.strip()
        if not body:
            print(f"[警告] 接口 `{endpoint}` 已连通，但响应体为空。")
            print("这通常说明本地服务未真正返回业务数据，而不是 Python JSON 解析本身有问题。")
            return None

        try:
            return resp.json()
        except requests.exceptions.JSONDecodeError as e:
            print(f"[错误] JSON 解析失败: {e}")
            print(f"无法解析的内容: {resp.text}")
            return None

    except requests.exceptions.ConnectionError:
        print("[错误] 连接失败：请确保微信已通过框架启动，且端口正确")
        return None
    except requests.exceptions.HTTPError as e:
        print(f"[错误] HTTP 请求失败: {e}")
        return None
    except Exception as e:
        print(f"[错误] 请求出错: {e}")
        return None


def get_wechat_processes():
    """
    查询管理器识别到的微信进程。
    """
    return call_wechat_api(MANAGER_PORT, "Get_WeChatProcessNumber")


def start_managed_wechat(start_port):
    """
    通过管理端口拉起受控微信实例。
    """
    payload = {
        "StartPort": str(start_port),
        "RDV": f"{random.randint(0, 16**8 - 1):08x}",
        "CallBackURL": "",
    }
    return call_wechat_api(MANAGER_PORT, "StartWechat", payload)


def ensure_business_port(start_port):
    """
    确保业务端口已监听；如果没有，则尝试通过管理器拉起。
    """
    if is_port_open(start_port):
        print(f"[信息] 业务端口 {start_port} 已就绪")
        return True

    print(f"[检查] 业务端口 {start_port} 当前未监听，尝试通过管理端口拉起微信实例...")
    result = start_managed_wechat(start_port)
    if result is None:
        return False

    for _ in range(10):
        time.sleep(1)
        if is_port_open(start_port):
            print(f"[成功] 业务端口 {start_port} 已启动")
            return True

    print(f"[失败] 管理器返回了启动成功，但业务端口 {start_port} 仍未监听。")
    print("这通常表示受控微信实例启动后立即退出，或当前微信版本与框架不兼容。")
    return False


def get_self_info():
    """
    调用 PC 微信接口：获取个人详细信息
    """
    return call_wechat_api(BUSINESS_PORT, "GetSelfLoginInfo")


def check_login_status():
    """
    检查微信登录状态
    """
    return call_wechat_api(BUSINESS_PORT, "IsLoginStatus")


if __name__ == "__main__":
    print(f"\n[信息] 管理端口: {MANAGER_PORT}")
    print(f"[信息] 业务端口: {BUSINESS_PORT}")

    print("\n[检查] 正在查询管理器识别到的微信进程...")
    processes = get_wechat_processes()
    if processes is not None:
        print(json.dumps(processes, indent=4, ensure_ascii=False))
    else:
        print("[警告] 未获取到微信进程信息")

    print("\n" + "=" * 50 + "\n")

    if not ensure_business_port(BUSINESS_PORT):
        print("\n[失败] 无法建立业务端口连接，后续接口不会成功。")
        print("[建议] 先关闭手动启动的微信，再让框架拉起受控实例。")
        print("[建议] 如果仍失败，优先检查微信版本是否与该框架支持版本一致。")
        raise SystemExit(1)

    print("\n[检查] 正在检查微信登录状态...")
    status = check_login_status()
    if status is not None:
        print(f"登录状态返回: {json.dumps(status, indent=4, ensure_ascii=False)}")
    else:
        print("[警告] 未获取到登录状态数据")

    print("\n" + "=" * 50 + "\n")

    print("[检查] 正在获取个人信息...")
    info = get_self_info()

    if info is not None:
        print("\n[成功] 请求成功！返回数据：")
        print(json.dumps(info, indent=4, ensure_ascii=False))

        print("\n[信息] 关键信息：")
        print(f"   微信ID (wxid): {info.get('wxid', '空')}")
        print(f"   微信号 (account): {info.get('account', '空')}")
        print(f"   昵称 (nickname): {info.get('nickname', '空')}")
        print(f"   手机号 (tel): {info.get('tel', '空')}")
    else:
        print("\n[失败] 未能获取到个人信息")
        if status is None:
            print("[警告] `IsLoginStatus` 和 `GetSelfLoginInfo` 都返回了空响应。")
            print("请优先检查微信框架是否真的已完成登录、注入和业务初始化。")

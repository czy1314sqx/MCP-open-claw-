#test phonman txt
#input   list of phonemes
#output list of phonmaes with stress
import requests
import json

# ================== 配置区 ==================
# 您已确认 29999 端口可用，后续若 30001 通了可自行修改
PORT = 29999
# ===========================================

def call_api(endpoint, payload=None, port=PORT):
    """通用 API 调用函数"""
    url = f"http://127.0.0.1:{port}/{endpoint}"
    try:
        if payload is None:
            payload = {}
        resp = requests.post(url, json=payload, timeout=15)
        return resp.json()
    except requests.exceptions.ConnectionError:
        print(f"❌ 连接失败: 无法连接到端口 {port}，请确保微信已通过框架启动。")
        return None
    except requests.exceptions.JSONDecodeError:
        print(f"❌ 响应不是有效 JSON: {resp.text[:200]}")
        return None
    except Exception as e:
        print(f"❌ 请求出错: {e}")
        return None

# 1. 获取并打印个人信息
print("\n" + "="*60)
print("📱 1. 获取当前登录账号信息")
print("="*60)
info = call_api("GetSelfLoginInfo")
if info:
    print(f"✅ 昵称: {info.get('nickname', '未知')}")
    print(f"   wxid: {info.get('wxid', '未知')}")
    print(f"   微信号: {info.get('account', '未知')}")

# 2. 初始化通讯录，获取所有联系人的 ID
print("\n" + "="*60)
print("📋 2. 初始化通讯录，获取所有联系人 ID")
print("="*60)
contact_data = call_api("InitContact")
if contact_data:
    print(f"✅ 初始化状态: {contact_data.get('InitContact', '未知')}")
    # 处理可能的多批次返回
    all_ids = []
    if 'batch' in contact_data:
        for batch in contact_data['batch']:
            if 'list' in batch:
                ids = batch['list'].split(',')
                all_ids.extend(ids)
                print(f"   批次 {batch.get('number')}: 获取到 {len(ids)} 个联系人")
    print(f"   总计获取到 {len(all_ids)} 个联系人 ID")

    # 3. 筛选并展示前5个好友 ID (wxid_开头)
    print("\n" + "="*60)
    print("👤 3. 筛选出好友 (以 wxid_ 开头的 ID)，展示前5个")
    print("="*60)
    friend_ids = [id for id in all_ids if id.startswith('wxid_')]
    if friend_ids:
        print(f"✅ 共找到 {len(friend_ids)} 个好友，前5个如下:")
        for fid in friend_ids[:5]:
            print(f"   - {fid}")
    else:
        print("⚠️ 未找到任何好友 ID，请确认微信已登录且通讯录有好友。")

print("\n" + "="*60)
print("✨ 脚本执行完毕")
print("="*60)
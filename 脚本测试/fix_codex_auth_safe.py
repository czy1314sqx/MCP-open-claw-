# -*- coding: utf-8 -*-
"""
安全的Codex认证问题修复工具
处理权限被拒绝和文件锁定问题
"""
import os
import json
import shutil
import psutil
from pathlib import Path
from datetime import datetime

def check_running_processes():
    """检查是否有相关进程正在运行"""
    print("=" * 50)
    print("[1] 检查运行中的进程")
    print("=" * 50)
    
    # 可能使用codex目录的进程
    process_keywords = ['code', 'vscode', 'cursor', 'windsurf', 'claude']
    found_processes = []
    
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            proc_name = proc.info['name'].lower()
            if any(keyword in proc_name for keyword in process_keywords):
                found_processes.append(proc.info)
                print(f"  ⚠️  发现运行中的进程: {proc.info['name']} (PID: {proc.info['pid']})")
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    
    if not found_processes:
        print("  ✓ 未发现相关进程")
    
    return found_processes

def check_lock_files():
    """检查codex目录中的锁定文件"""
    print("\n" + "=" * 50)
    print("[2] 检查锁定文件")
    print("=" * 50)
    
    codex_dir = Path.home() / ".codex"
    
    if not codex_dir.exists():
        print("  ✓ Codex目录不存在")
        return []
    
    lock_files = []
    for lock_file in codex_dir.rglob("*.lock"):
        lock_files.append(lock_file)
        print(f"  ⚠️  发现锁定文件: {lock_file.relative_to(codex_dir)}")
    
    if not lock_files:
        print("  ✓ 未发现锁定文件")
    
    return lock_files

def backup_codex_directory_safe():
    """安全地备份codex目录"""
    print("\n" + "=" * 50)
    print("[3] 备份Codex目录")
    print("=" * 50)
    
    codex_dir = Path.home() / ".codex"
    
    if not codex_dir.exists():
        print("\n✓ Codex目录不存在，无需备份")
        return True
    
    # 检查锁定文件
    lock_files = check_lock_files()
    if lock_files:
        print("\n⚠️  发现锁定文件，无法直接备份")
        print("建议: 先关闭相关应用程序")
        return False
    
    # 创建备份目录
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = Path.home() / f".codex_backup_{timestamp}"
    
    try:
        shutil.copytree(codex_dir, backup_dir)
        print(f"\n✓ 备份成功: {backup_dir}")
        return True
    except Exception as e:
        print(f"\n❌ 备份失败: {e}")
        print("\n可能的原因:")
        print("1. 文件正在被使用")
        print("2. 权限不足")
        print("3. 磁盘空间不足")
        return False

def remove_codex_directory_force():
    """强制删除codex目录"""
    print("\n" + "=" * 50)
    print("[4] 强制删除Codex目录")
    print("=" * 50)
    
    codex_dir = Path.home() / ".codex"
    
    if not codex_dir.exists():
        print("\n✓ Codex目录不存在，无需删除")
        return True
    
    # 尝试删除
    try:
        shutil.rmtree(codex_dir)
        print(f"\n✓ 删除成功: {codex_dir}")
        return True
    except Exception as e:
        print(f"\n❌ 删除失败: {e}")
        print("\n建议手动删除:")
        print(f"1. 打开文件管理器")
        print(f"2. 导航到: {codex_dir}")
        print(f"3. 手动删除该目录")
        return False

def create_new_auth_json():
    """创建新的auth.json文件"""
    print("\n" + "=" * 50)
    print("[5] 创建新的auth.json配置")
    print("=" * 50)
    
    codex_dir = Path.home() / ".codex"
    auth_file = codex_dir / "auth.json"
    
    # 创建目录（如果不存在）
    codex_dir.mkdir(parents=True, exist_ok=True)
    
    # 创建基本的auth.json配置
    auth_config = {
        "auth_mode": "apikey",
        "OPENAI_API_KEY": ""  # 留空，让用户填入自己的密钥
    }
    
    try:
        with open(auth_file, 'w', encoding='utf-8') as f:
            json.dump(auth_config, f, indent=2, ensure_ascii=False)
        print(f"\n✓ 创建成功: {auth_file}")
        print("\n配置内容:")
        print(json.dumps(auth_config, indent=2, ensure_ascii=False))
        return True
    except Exception as e:
        print(f"\n❌ 创建失败: {e}")
        return False

def create_new_config_toml():
    """创建新的config.toml文件"""
    print("\n" + "=" * 50)
    print("[6] 创建新的config.toml配置")
    print("=" * 50)
    
    codex_dir = Path.home() / ".codex"
    config_file = codex_dir / "config.toml"
    
    # 创建基本的config.toml配置
    config_content = """[api]
# API密钥配置（可选）
# api_key = "your-api-key-here"

[provider]
# API提供商配置
# name = "openai"
# base_url = "https://api.openai.com/v1"

[model]
# 模型配置
# name = "gpt-4o"

[auth]
# 认证方式
# requires_openai_auth = false
"""
    
    try:
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(config_content)
        print(f"\n✓ 创建成功: {config_file}")
        print("\n配置内容:")
        print(config_content)
        return True
    except Exception as e:
        print(f"\n❌ 创建失败: {e}")
        return False

def clear_vscode_auth_storage():
    """清除VS Code认证存储"""
    print("\n" + "=" * 50)
    print("[7] 清除VS Code认证存储")
    print("=" * 50)
    
    storage_paths = [
        Path(os.path.expandvars(r"%APPDATA%\Code\User\globalStorage")),
        Path(os.path.expandvars(r"%APPDATA%\Trae CN\User\globalStorage")),
    ]
    
    cleared_count = 0
    for storage_path in storage_paths:
        if storage_path.exists():
            print(f"\n检查: {storage_path}")
            
            # 查找并删除Code X相关存储
            for item in storage_path.iterdir():
                if item.is_dir() and any(keyword in item.name.lower() for keyword in ['openai', 'chatgpt', 'codex', 'claude']):
                    try:
                        shutil.rmtree(item)
                        print(f"  ✓ 删除: {item.name}")
                        cleared_count += 1
                    except Exception as e:
                        print(f"  ✗ 删除失败: {item.name} - {e}")
    
    if cleared_count == 0:
        print("\n✓ 未找到需要清除的认证存储")
    else:
        print(f"\n✓ 清除了 {cleared_count} 个认证存储")
    
    return cleared_count > 0

def provide_manual_instructions():
    """提供手动操作指导"""
    print("\n" + "=" * 50)
    print("[8] 手动操作指导")
    print("=" * 50)
    
    codex_dir = Path.home() / ".codex"
    
    print("\n如果自动修复失败，请按以下步骤手动操作:")
    print("\n步骤1: 关闭所有相关应用程序")
    print("  - VS Code")
    print("  - Cursor")
    print("  - Windsurf")
    print("  - Claude")
    print("  - 任何使用codex目录的应用")
    
    print("\n步骤2: 手动删除codex目录")
    print(f"  1. 打开文件管理器")
    print(f"  2. 在地址栏输入: {codex_dir}")
    print("  3. 删除整个.codex文件夹")
    
    print("\n步骤3: 重新打开VS Code")
    print("  - VS Code会自动创建新的codex目录")
    print("  - 打开Code X扩展")
    print("  - 重新配置登录方式")
    
    print("\n步骤4: 配置认证方式")
    print("  选项A: 使用ChatGPT账号登录（推荐）")
    print("  选项B: 使用API密钥")
    print("    - 编辑auth.json文件")
    print("    - 填入您的API密钥")

def provide_next_steps():
    """提供后续步骤指导"""
    print("\n" + "=" * 50)
    print("[9] 后续步骤")
    print("=" * 50)
    
    steps = [
        "1. 完全关闭VS Code",
        "2. 重新打开VS Code",
        "3. 打开Code X扩展",
        "4. 选择登录方式（API密钥或ChatGPT账号）",
        "5. 如果使用API密钥，编辑auth.json填入您的密钥",
        "6. 如果使用ChatGPT账号，在扩展中选择账号登录",
        "7. 测试功能是否正常"
    ]
    
    for i, step in enumerate(steps, 1):
        print(f"{step}")
    
    print("\n" + "=" * 50)
    print("重要提示")
    print("=" * 50)
    print("\n• 如果使用API密钥：")
    print("  - 请确保API密钥有效")
    print("  - 检查API密钥是否已过期")
    print("  - 确认账户余额充足")
    
    print("\n• 如果使用ChatGPT账号：")
    print("  - 确保网络连接正常")
    print("  - 检查ChatGPT账号状态")
    print("  - 完成登录流程")
    
    print("\n• 如果问题仍然存在：")
    print("  - 检查VS Code版本")
    print("  - 更新Code X扩展")
    print("  - 查看扩展日志")

def main():
    """主函数"""
    print("\n" + "=" * 50)
    print("    Codex认证问题安全修复工具")
    print("=" * 50)
    print("\n错误信息: Your access token could not be refreshed")
    print("\n开始安全修复...\n")
    
    # 检查运行中的进程
    processes = check_running_processes()
    
    if processes:
        print("\n⚠️  发现运行中的进程")
        print("建议: 先关闭这些应用程序")
        print("\n是否继续? (y/n): ", end="")
        choice = input().strip().lower()
        if choice != 'y':
            print("\n修复已取消")
            return
    
    # 检查锁定文件
    lock_files = check_lock_files()
    
    if lock_files:
        print("\n⚠️  发现锁定文件，无法自动备份")
        print("\n选择修复方式:")
        print("1. 跳过备份，直接删除")
        print("2. 手动操作指导")
        print("\n请选择 (1/2): ", end="")
        choice = input().strip()
        
        if choice == '1':
            print("\n选择: 跳过备份，直接删除")
        elif choice == '2':
            provide_manual_instructions()
            return
        else:
            print("\n无效选择，退出修复")
            return
    else:
        # 尝试备份
        if not backup_codex_directory_safe():
            print("\n⚠️  备份失败，是否继续? (y/n): ", end="")
            choice = input().strip().lower()
            if choice != 'y':
                print("\n修复已取消")
                return
    
    # 删除codex目录
    if not remove_codex_directory_force():
        print("\n❌ 删除失败，请手动删除后继续")
        return
    
    # 创建新的auth.json
    if not create_new_auth_json():
        print("\n❌ 创建auth.json失败")
        return
    
    # 创建新的config.toml
    if not create_new_config_toml():
        print("\n❌ 创建config.toml失败")
        return
    
    # 清除VS Code认证存储
    clear_vscode_auth_storage()
    
    # 提供后续步骤
    provide_next_steps()
    
    print("\n" + "=" * 50)
    print("修复完成！")
    print("=" * 50)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n修复已中断")
    except ImportError:
        print("\n❌ 缺少psutil库，请安装: pip install psutil")
    except Exception as e:
        print(f"\n\n修复过程中发生错误: {e}")
# -*- coding: utf-8 -*-
"""
修复Codex认证问题
解决访问令牌刷新错误
"""
import os
import json
import shutil
from pathlib import Path
from datetime import datetime

def backup_codex_directory():
    """备份codex目录"""
    print("=" * 50)
    print("[1] 备份Codex目录")
    print("=" * 50)
    
    codex_dir = Path.home() / ".codex"
    
    if not codex_dir.exists():
        print("\n✓ Codex目录不存在，无需备份")
        return True
    
    # 创建备份目录
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = Path.home() / f".codex_backup_{timestamp}"
    
    try:
        shutil.copytree(codex_dir, backup_dir)
        print(f"\n✓ 备份成功: {backup_dir}")
        return True
    except Exception as e:
        print(f"\n❌ 备份失败: {e}")
        return False

def remove_codex_directory():
    """删除codex目录"""
    print("\n" + "=" * 50)
    print("[2] 删除Codex目录")
    print("=" * 50)
    
    codex_dir = Path.home() / ".codex"
    
    if not codex_dir.exists():
        print("\n✓ Codex目录不存在，无需删除")
        return True
    
    try:
        shutil.rmtree(codex_dir)
        print(f"\n✓ 删除成功: {codex_dir}")
        return True
    except Exception as e:
        print(f"\n❌ 删除失败: {e}")
        print("\n请手动删除该目录")
        return False

def create_new_auth_json():
    """创建新的auth.json文件"""
    print("\n" + "=" * 50)
    print("[3] 创建新的auth.json配置")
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
    print("[4] 创建新的config.toml配置")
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
    print("[5] 清除VS Code认证存储")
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
    
    if cleared_count > 0:
        print("\n✓ 未找到需要清除的认证存储")
    else:
        print(f"\n✓ 清除了 {cleared_count} 个认证存储")
    
    return cleared_count > 0

def provide_next_steps():
    """提供后续步骤指导"""
    print("\n" + "=" * 50)
    print("[6] 后续步骤")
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
    print("    Codex认证问题修复工具")
    print("=" * 50)
    print("\n错误信息: Your access token could not be refreshed")
    print("\n开始修复...\n")
    
    # 步骤1：备份codex目录
    if not backup_codex_directory():
        print("\n❌ 备份失败，终止修复流程")
        return
    
    # 步骤2：删除codex目录
    if not remove_codex_directory():
        print("\n❌ 删除失败，请手动删除后继续")
        return
    
    # 步骤3：创建新的auth.json
    if not create_new_auth_json():
        print("\n❌ 创建auth.json失败")
        return
    
    # 步骤4：创建新的config.toml
    if not create_new_config_toml():
        print("\n❌ 创建config.toml失败")
        return
    
    # 步骤5：清除VS Code认证存储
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
    except Exception as e:
        print(f"\n\n修复过程中发生错误: {e}")
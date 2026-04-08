# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path

# 添加父目录以便导入 tools
sys.path.insert(0, str(Path(__file__).parent))
from tools import vision_tool, knowledge_tool

# 品种数据库（从品种性格库.md 读取的数据结构）
CAT_DATABASE = {
    "英国短毛猫": {"origin": "英国", "traits": ["安静", "独立", "温顺", "耐心的", "适应力强"], "description": "性格沉稳安静，喜欢安静陪伴，不粘人但信任主人，是理想的家庭宠物。"},
    "美国短毛猫": {"origin": "美国", "traits": ["活泼", "好奇", "友好", "狩猎本能强", "健康皮实"], "description": "天性活泼好动，好奇心强，对人友善，适应新环境能力强。"},
    "暹罗猫": {"origin": "泰国", "traits": ["粘人", "话多", "聪明", "社交达人", "情感细腻"], "description": "极度依赖主人，喜欢\"说话\"表达情感，智商高，需要大量互动。"},
    "孟加拉豹猫": {"origin": "美国", "traits": ["精力充沛", "好奇", "爱玩水", "聪明", "野性美"], "description": "保留了野生豹猫的活力，需要大量运动和刺激，极其聪明好动。"},
    "俄罗斯蓝猫": {"origin": "俄罗斯", "traits": ["内向", "忠诚", "安静", "敏感", "优雅"], "description": "性格腼腆内敛，对熟悉的人极其忠诚，喜欢安静稳定的环境。"},
    "苏格兰折耳猫": {"origin": "苏格兰", "traits": ["温柔", "安静", "粘人", "服从性强", "圆润可爱"], "description": "性格温和安静，喜欢与人亲近，行为温顺，适合家庭饲养。"},
    "波斯猫": {"origin": "伊朗", "traits": ["安静", "优雅", "温顺", "慵懒", "需要打理"], "description": "性格宁静优雅，喜欢安静环境，动作轻盈，需要每日毛发护理。"},
    "缅因猫": {"origin": "美国", "traits": ["温柔巨人", "友好", "聪明", "爱玩水", "社交达人"], "description": "体型最大的猫之一，性格像狗一样友好，聪明温顺，喜欢水。"},
    "布偶猫": {"origin": "美国", "traits": ["温顺", "粘人", "安静", "容忍度高", "抱起放松"], "description": "被称为\"布偶\"，被抱起时全身放松，性格极其温顺宽容。"},
    "德文卷毛猫": {"origin": "英国", "traits": ["淘气", "好奇", "亲人", "爱跳", "clown性格"], "description": "像小精灵一样活泼淘气，喜欢高处，爱参与一切活动。"},
}


def knowledge_tool_enhanced(variety_name):
    """查询品种数据库，返回完整的品种信息"""
    # 尝试精确匹配
    if variety_name in CAT_DATABASE:
        data = CAT_DATABASE[variety_name]
        return {
            "variety": variety_name,
            "origin": data["origin"],
            "traits": data["traits"],
            "description": data["description"]
        }

    # 尝试模糊匹配
    for name, data in CAT_DATABASE.items():
        if variety_name in name or name in variety_name:
            return {
                "variety": name,
                "origin": data["origin"],
                "traits": data["traits"],
                "description": data["description"]
            }

    # 未找到匹配，返回通用信息
    return {
        "variety": variety_name,
        "origin": "未知",
        "traits": ["独立", "聪明", "适应力强", "健康皮实"],
        "description": "这只猫咪性格独立，聪明可爱，适应能力很强。"
    }


def run_skill(raw_image=None):
    """
    运行猫咪品种识别技能

    逻辑流程：
    1. 优先尝试 vision_tool 填槽
    2. 如果识别失败，通过 input() 多轮对话让用户手动填槽
    3. 槽位填满后，调用 knowledge_tool 并打印最终 Output JSON
    """
    # 数据槽位
    slots = {
        "raw_image": raw_image,
        "cat_variety_zh": None
    }

    print("=" * 50)
    print("🐱 猫咪品种识别助手")
    print("=" * 50)

    # 步骤一：识图阶段
    if slots["raw_image"]:
        print(f"\n[Step 1] 检测到图片，正在识别...")
        result = vision_tool(slots["raw_image"])
        slots["cat_variety_zh"] = result.get("cat_variety_zh")
        confidence = result.get("confidence", 0)

        if confidence >= 0.8:
            print(f"[成功] 识别到品种: {slots['cat_variety_zh']} (置信度: {confidence:.0%})")
        elif confidence >= 0.5:
            print(f"[模糊] 可能品种: {slots['cat_variety_zh']} (置信度: {confidence:.0%})")
            confirm = input("请确认品种是否正确 (y/n): ").strip().lower()
            if confirm == 'n':
                slots["cat_variety_zh"] = None
        else:
            print("[失败] 识别置信度太低，请手动输入品种")
            slots["cat_variety_zh"] = None
    else:
        print("\n[Step 1] 未检测到图片，请手动输入品种信息")

    # 步骤二：多轮对话填槽
    if not slots["cat_variety_zh"]:
        print("\n[Step 2] 启动多轮对话填槽...")
        while True:
            variety_input = input("请输入猫咪品种名称（或输入 'q' 退出）: ").strip()

            if variety_input.lower() == 'q':
                print("已退出程序")
                return None

            if variety_input:
                # 验证品种是否在数据库中
                if variety_input in CAT_DATABASE:
                    slots["cat_variety_zh"] = variety_input
                    print(f"✅ 已确认品种: {variety_input}")
                    break
                else:
                    # 提示可能的品种
                    similar = [name for name in CAT_DATABASE.keys()
                               if variety_input.lower() in name.lower()]
                    if similar:
                        print(f"📋 您是否在说这些品种: {', '.join(similar)}")
                    else:
                        print("⚠️ 未在数据库中找到该品种，将使用默认性格描述")
                    confirm = input("确认使用该品种？(y/n/q): ").strip().lower()
                    if confirm == 'y':
                        slots["cat_variety_zh"] = variety_input
                        break
                    elif confirm == 'q':
                        print("已退出程序")
                        return None
    else:
        print("\n[Step 2] 跳过（槽位已填充）")

    # 步骤三：品种查询
    print("\n[Step 3] 查询品种数据库...")
    output = knowledge_tool_enhanced(slots["cat_variety_zh"])

    # 打印最终输出
    print("\n" + "=" * 50)
    print("📦 Output JSON")
    print("=" * 50)
    print(json.dumps(output, ensure_ascii=False, indent=2))

    return output


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="猫咪品种识别助手")
    parser.add_argument("--image", "-i", type=str, help="猫咪图片路径")
    args = parser.parse_args()

    run_skill(raw_image=args.image)

# -*- coding: utf-8 -*-
import json

def vision_tool(image_path):
    """模拟图像识别工具"""
    print("[Log] 正在识别图片: {}...".format(image_path))
    return {"cat_variety_zh": "德文卷毛猫", "confidence": 0.98}

def knowledge_tool(variety_name):
    """模拟百科查询工具"""
    database = {
        "德文卷毛猫": ["亲人", "淘气", "智商高", "不掉毛"],
        "布偶猫": ["温顺", "粘人", "安静"]
    }
    traits = database.get(variety_name, ["未知特质"])
    return {
        "variety": variety_name,
        "traits": traits,
        "description": "{}是一种非常聪明且活泼的猫咪。".format(variety_name)
    }

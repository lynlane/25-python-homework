#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
训练GRU模型脚本
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from final_gru_predictor import FinalGRUTrainer
from smutils import app

def main():
    """
    主函数，训练GRU模型
    """
    with app.app_context():
        print("开始训练GRU模型...")
        
        # 创建训练器
        trainer = FinalGRUTrainer(
            greenhouse_id=1,
            lookback=60,  # 60分钟的历史数据
            forecast=30   # 预测未来30分钟
        )
        
        # 开始训练 - 使用40个epochs
        success = trainer.train(
            epochs=40,
            batch_size=32
        )
        
        if success:
            print("模型训练成功！")
        else:
            print("模型训练失败！")

if __name__ == "__main__":
    main()

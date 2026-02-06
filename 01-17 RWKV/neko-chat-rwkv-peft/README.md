#### 使用说明

此分支为对 `rwkv7-g1b-1.5b-20251202-ctx8192.pth` 模型进行 State 微调的代码。已包含 `NekoQA-10k` 数据集。

使用步骤：

1.  进入WSL2，配置环境
2.  获取`rwkv7-g1b-1.5b-20251202-ctx8192.pth`基础模型，并调整代码中的基础模型路径为实际路径
3.  运行train.py

更多信息请参考[主分支文档](https://gitee.com/Lynlane/neko-chat-rwkv/blob/chat/README.md)或[rwkv官方文档](https://www.rwkv.cn/tutorials/advanced/Fine-Tune/RWKV-PEFT/State-Tuning)。

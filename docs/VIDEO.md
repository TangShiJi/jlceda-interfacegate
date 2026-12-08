# 演示材料

本项目的视频是将真实执行 CLI 的命令、返回码和判定结果渲染为字幕演示，不是 EDA 编辑器录屏。所有输入均为仓库内明确标记的合成网表，完整执行记录随视频保留，方便复核，不把它作为实机联调证据。

生成方式（可选开发依赖，不影响运行核心库）：

```sh
python -m pip install Pillow imageio-ffmpeg
python scripts/make_demo.py --font /path/to/chinese-font.ttf
```

当前 imageio-ffmpeg 需要 Python 3.10+；核心库仍支持 Python 3.9。Windows 可以使用 `C:/Windows/Fonts/msyh.ttc`。产物在 `reports/demo/`，包含 MP4、预览图、执行 JSON 和编码日志。

发布标题：JLC InterfaceGate：硬件接口改版回归检查工具

发布简介：面向嘉立创 EDA 专业版 .enet 网表的只读 CLI / SDK / CI 工具。演示传感器信号脚互换、调试口网络重命名与真实改线、电源接口约束，以及异常输入不假通过。视频为合成网表案例的实际命令执行结果，不代表已完成真实客户端或硬件测试。源码：https://github.com/TangShiJi/jlceda-interfacegate

**#嘉立创EDA AI生态热身赛**

由参赛者发布到评审期间可公开访问的视频平台，再将实际发布链接填入报名表；本地生成文件不等于已公开发布。补做真实客户端联调后，应更新演示中的完成情况并补充工程来源和导出过程。

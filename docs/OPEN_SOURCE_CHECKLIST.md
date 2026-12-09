# 图片中的开源交付要求核验｜v0.1.1

本表只核对参赛者提供图片中的三项仓库交付要求，不替代原立项的功能验收，也不修改原目标或权重。

| 图片要求 | 当前仓库入口与证据 | 核验结果 |
|---|---|---|
| 开源材料：中文 README、目标验收表 | [中文 README](../README.md)、[目标验收表](ACCEPTANCE.md)、MIT LICENSE，公开仓库可访问 | 已提供 |
| 开发记录：从启动起保留真实、连续的 Commit 或 PR | 从立项、解析器、契约、拓扑、CLI、案例、CI 到本次更新的[提交历史](https://github.com/TangShiJi/jlceda-interfacegate/commits/main/)；bundle 两个增量提交以快进方式接续，没有重写历史 | 已保留 |
| 复现说明：至少三个可运行案例，README 写明安装步骤、运行命令与各案例预期结果 | README 的安装段落和“三个完整场景”；传感器接口、调试口回归、电源接口三个场景；`python examples/run_all.py` 核验 7 次独立 CLI 运行 | 已提供且运行符合预期 |

复现入口：

```sh
python -m pip install .
python -m interfacegate --version
python examples/run_all.py
python -m unittest discover -s tests -v
```

版本应为 `0.1.1`。七次 CLI 运行应符合预期，包括反例退出 1；案例运行器本身退出 0。测试应为 48 项通过。[v0.1.1 远端 CI](https://github.com/TangShiJi/jlceda-interfacegate/actions/runs/48266726065)覆盖 Linux 和 Windows 的安装、构建、测试与案例流程。

当前文件和下载入口只提供 v0.1.1，Git 历史保留真实开发记录。完整功能目标的证据边界继续参见[原立项](PROJECT.md)和[验收表](ACCEPTANCE.md)，不以本表的三项材料齐备宣称全部赛事验收通过。

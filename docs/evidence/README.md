# 评审运行证据｜v0.1.1

核心离线功能的测试日志与七次 CLI 运行记录已更新为本机 Windows 环境复测结果；客户端诊断单独保留，不算作真实导出成功。评审入口是[目标验收表](../ACCEPTANCE.md)。耗时仅是当次运行观测，不是阈值。运行创建时间由环境提供，不用于鉴定来源。

| 证据 | 复现方式（仓库根目录） | 范围与预期 |
|---|---|---|
| [七次 CLI 运行](scenarios.txt) · [结构化记录](scenarios.json) | `python examples/run_all.py` | 生成 `reports/examples/` 的 JSON / HTML / SARIF 与运行记录。运行器退出 0 表示七次实际判定都符合预期，包括预期失败的反例 |
| [测试日志](unit-tests.txt) | `python -m unittest discover -s tests -v` | 通过 48 项。只验证代码与边界；其中编辑器导出成功路径是测试替身 |
| [Wheel 安装](wheel-install.txt) | `python -m pip wheel --no-deps . --wheel-dir dist`，在独立 Python 环境安装 wheel，在仓库外运行 `interfacegate --version` | v0.1.1 本地安装成功；[新版远端 CI](https://github.com/TangShiJi/jlceda-interfacegate/actions/runs/48266726065)亦已全部通过 |
| [官方公开样例](public-samples.json) | `python scripts/verify_public_samples.py --samples-dir private/public-samples --download` | HTTPS 下载并验证固定输入哈希；不随仓库分发第三方输入。纯更名通过、注入断线被拒；不是本机实导样本 |
| [真实 CLI 检测](editor-client.json) · [真实降级摘要](editor-fallback.json) | 见[验证记录](../VERIFICATION.md) | 原客户端未建立桥接。后续防卡入口在这个状态约 1.3 秒完成诊断与离线案例，但总退出 2。参考徽章源文件静态校验报缺失字段，未记为通过 |

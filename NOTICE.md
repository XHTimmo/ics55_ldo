# 发布范围

公开原创内容使用 [Apache License 2.0](LICENSE)。本项目使用同一协议的 [AnalogLib](https://github.com/XHTimmo/ics55_analoglib) 器件生成和验证工具，展开 [CMP](https://github.com/XHTimmo/ics55_cmp) 核心作为 Power Good 检测。联合测试使用 [BGR](https://github.com/XHTimmo/ics55_bgr) 和 [VREF](https://github.com/XHTimmo/ics55_vref)。相关版本记录在 `*_REV` 文件。

`layout.py` 修改了 AnalogLib 的金属总线和端口生成方法，`interface.py` 根据其接口视图生成器调整 PG 方向。`delivery.py` 来自 [OTA](https://github.com/XHTimmo/ics55_ota) 的交付工具，修改了验证清单、端口连接检查和 ERC 状态处理。

公开电路仅引用工艺接口和符号。PDK、模型、符号库、提取规则、工具及内部交付包受各自授权限制。本地模型、日志、工艺物理视图和原始数据只在授权环境使用。工程仿真不构成芯片安全、工艺签核或量产性能保证。

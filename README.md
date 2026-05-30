# Web-RPA-Worker (赛博牛马 01 号) 🤖

基于 Playwright 驱动的轻量级网页自动化与动态 DOM 监控脚本。本项目提供了一种处理现代前端 SPA（单页应用）长文本流式输出的有效方案，特别适用于需要等待复杂元素渲染完毕再进行内容提取的场景。

## ✨ 核心特性

- **🧬 动态 DOM 心跳侦测**：告别死板的 `time.sleep()`。通过实时对比目标 DOM 节点的文本长度变化，精准判断流式渲染是否结束，极大提高自动化脚本的稳定性和效率。
- **⚙️ 纯净浏览器驱动**：基于 Playwright 模拟真实用户交互（点击、输入、按键），完美兼容各类复杂的现代 Web UI 框架。
- **🍪 上下文持久化 (State Context)**：支持保存浏览器 User Data，首次人工介入完成登录/验证后，后续运行可直接复用状态，实现无缝衔接。
- **🛡️ 仿生学容错机制**：内置点击重试、超时捕获与输入抖动（Jitter）模拟，降低被目标网站识别为自动化脚本的概率。

## ⚙️ 快速上手

### 1. 克隆项目 & 安装依赖
```bash
git clone [https://github.com/your-username/web-rpa-worker.git](https://github.com/your-username/web-rpa-worker.git)
cd web-rpa-worker
pip install -r requirements.txt
playwright install chromium
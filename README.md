# AI Vtuber 3.0

这是一个基于 Python 后端和 Unity 前端的 AI 虚拟主播（Vtuber）项目。它能够实时抓取 Bilibili 和 YouTube 的直播弹幕，通过 OpenAI (GPT-4) 进行智能回复，利用 ElevenLabs 进行语音合成，并在 Unity 中驱动 3D 模型进行口型同步和动作表演。

## ✨ 主要功能

*   **多平台直播监听**: 支持 Bilibili 和 YouTube Live 实时弹幕抓取。
*   **AI 智能交互**: 集成 OpenAI API，具备长期记忆功能（基于向量数据库），支持自定义角色设定（Roleplay）。
*   **语音交互**: 
    *   **TTS (语音合成)**: 使用 ElevenLabs 生成高质量语音。
    *   **STT (语音转文字)**: 支持麦克风输入，使用 OpenAI Whisper 模型进行语音识别。
*   **Unity 3D 可视化**:
    *   **自动口型同步**: 基于音频流的实时口型驱动。
    *   **情绪与动作**: AI 根据回复内容自动触发相应的情绪动画（开心、害羞、生气等）。
    *   **打字机效果**: 游戏内的聊天气泡逐字显示回复内容。
*   **Web 控制台**: 提供简洁的网页仪表盘，用于监控状态、修改配置、查看日志和控制直播连接。

## 🛠️ 前置要求

### Python 环境 (所有用户必须)
*   Python 3.12.8+
*   OpenAI API Key
*   ElevenLabs API Key
*   Google Cloud API Key (用于 YouTube 抓取)
*   Bilibili SESSDATA (用于 Bilibili 抓取)

### Unity 环境 (请根据需求选择)

#### A. 普通用户 (仅运行程序)
*   **不需要** 安装 Unity 编辑器。
*   **不需要** 购买付费资产。
*   只需下载本项目提供的 **`AI_Vtuber_3.0.zip`** (预构建版本)。

#### B. 开发者 (需要修改 Unity 源码)
*   Unity 2022.3.62f1 或更高版本
*   **必要付费资产** (若要编辑源码，本项目不包含以下资产，请自行购买并导入):
    1.  **3D 模型**: [カリン -Karin-【オリジナル3Dモデル】](https://komado.booth.pm/items/3470989)
    2.  **场景模型**: [3Dモデル [Gaming Room]](https://nekoyamakun.booth.pm/items/4578690)
    3.  **物理插件**: [Magica Cloth 2](https://assetstore.unity.com/packages/tools/physics/magica-cloth-2-242307?srsltid=AfmBOopexlcz2UzohlSWC7o98eLGRnTynyBFISy_pxtmnW2NGxcAPnsg)

### 系统音频设置
*   必须启用 **Stereo Mix (立体声混音)**。
*   *原因*: Unity 端 `MouthLipSync.cs` 脚本通过监听 "Stereo Mix (Realtek(R) Audio)" 来实现口型同步。

## 🚀 安装指南

### 1. Python 后端设置 (所有用户)

1.  **克隆项目并进入目录**:
    ```bash
    cd AI_Vtuber_3.0
    ```

2.  **安装依赖库**:
    ```bash
    pip install setuptools requests python-dotenv PyAudio numpy selenium-wire blinker==1.4 brotli Flask 
    ```

3.  **配置环境变量**:
    在项目根目录 `.env` 文件填入以下信息：
    ```env
    OPENAI_API_KEY=sk-xxxx
    ELEVENLABS_API_KEY=xxxx
    YOUTUBE_API_KEY=xxxx
    SESSDATA=xxxx
    ```
    *   **获取 Bilibili SESSDATA**: [YouTube 教程](https://www.youtube.com/watch?v=_9R8eSuDoQI&t=31s) | [Bilibili 教程](https://www.bilibili.com/video/BV1ubLMz8EK3?t=31.0)
    *   **获取 YouTube API Key**: [YouTube 教程](https://www.youtube.com/watch?v=HL6a6Kb8Hkk&t=46s) | [Bilibili 教程](https://www.bilibili.com/video/BV12JQXYhETh/?t=46)

### 2. Unity 前端设置 (二选一)

#### 方案 A：直接运行 (推荐)
如果你只是想运行本程序，无需进行二次开发：
1.  找到项目目录中的 **`AI_Vtuber_3.0.zip`** 压缩包。
2.  将其解压到任意位置。
3.  运行解压后的 `.exe` 可执行文件即可直接启动前端。

#### 方案 B：源码开发
如果你需要修改 Unity 部分的代码或场景：
1.  **准备项目**:
    *   新建一个 Unity 项目。
    *   **购买并导入** 上述提到的三个必要资产 (**Karin 模型**, **Gaming Room 模型**, **Magica Cloth 2**)。
    *   导入本项目提供的 `AI_Vtuber_3.0.unitypackage`。

2.  **关键配置 (必须执行)**:
    *   导入后，在 Project 面板找到模型文件：`Assets/Karin/FBX/Karin_ver1.1.1.fbx`。
    *   点击该文件，在 Inspector 面板中选择 **Rig** 选项卡。
    *   将 **Animation Type** 从 `Humanoid` 更改为 **Generic**。
    *   点击 **Apply**。
    *   *注意：如果不这样做，动画和控制脚本将无法正常工作。*

3.  **场景设置**:
    *   打开 `AI_Vtuber_3.0` 场景。

## 🖥️ 使用方法

1.  **启动 Python 后端**:
    ```bash
    python app.py
    ```
    终端显示 `Running on all addresses (0.0.0.0)` 即表示启动成功。

2.  **启动 Unity 客户端**:
    *   **如果是方案 A**: 双击运行解压后的 `.exe` 程序。
    *   **如果是方案 B**: 在 Unity 编辑器顶部点击 Play 按钮。
    *   Unity 将开始监听 `http://127.0.0.1:5005` 等待后端指令。

3.  **打开控制台**:
    *   在浏览器访问 `http://127.0.0.1:5000`。
    *   **配置**: 在 "Configuration" 面板填入 Bilibili 直播间 URL 或 YouTube Live ID。
    *   **连接**: 点击 "Start" 连接直播间。
    *   **语音输入**: 点击麦克风图标可以直接通过语音与 AI 对话。

## 📂 文件结构说明

### 后端 (Python)
*   **`app.py`**: Flask Web 服务器，处理前端请求和 SSE 事件流，作为程序的启动入口。
*   **`chat.py`**: 核心对话逻辑，调用 OpenAI 接口，处理工具调用（Function Calling）。
*   **`message_manage.py`**: 消息队列管理器。负责缓冲直播间弹幕，根据配置的阈值（数量或时间）批量发送给 AI 处理，避免高频请求。
*   **`crawler_bili.py`**: 基于 Selenium Wire 的 Bilibili 直播弹幕抓取器。
*   **`crawler_yt.py`**: 基于 Google API 的 YouTube 直播评论抓取器。
*   **`memory.py`**: 简单的向量记忆系统，负责保存和检索用户对话历史。
*   **`stt.py`**: 调用 OpenAI Whisper 进行语音转文字。
*   **`tts.py`**: 调用 ElevenLabs API 进行文字转语音并播放。
*   **`send_to_unity.py`**: 负责向 Unity 端发送 HTTP 请求，控制角色表情（Animation）和发送聊天文本（Chat）。
*   **`tools.py`**: 定义 AI 可用的工具（如：筛选弹幕、保存记忆、触发表情）。
*   **`common.py`**: 定义全局常量、文件路径配置以及线程同步事件（如 `response` 和 `record_audio` 锁）。
*   **`role.txt`**: AI 的角色设定提示词（System Prompt）。
*   **`config.json`**: 存储用户配置（直播间地址、语言设置、API Key 等）。

### 前端 (Unity Scripts)
*   **`UnityMainThreadDispatcher.cs`**: 线程调度器。确保异步线程（如 HTTP 请求回调）中的操作能在 Unity 主线程执行，防止 API 调用报错。
*   **`AnimationRequest.cs`**: 搭建本地 HTTP 服务，接收 Python 端的情绪指令并触发 Animator。
*   **`ChatDisplay.cs`**: 接收 Python 端的文字流，实现打字机效果显示在 UI 上。
*   **`MouthLipSync.cs`**: 监听系统音频（Stereo Mix），控制模型的 BlendShape 实现口型同步。
*   **`Blink.cs`**: 控制角色的眨眼动画，基于随机时间间隔触发 `Blink` 参数。
*   **`PlayerController.cs`**: 基本的角色移动控制。
*   **`CursorToggle.cs`**: 鼠标光标管理。默认隐藏并锁定光标，按下 Alt 键可切换光标显示状态。
*   **`RandomIdleController.cs`**: 自动播放随机待机动作，使角色更生动。
*   **`CameraFollow.cs`**: 摄像机跟随逻辑，包含防遮挡透视处理。

## 📄 License

本项目采用 [MIT License](LICENSE.txt) 授权。

---
**特别说明**: 
*   本项目提供的 `AI_Vtuber_3.0.zip` 是预先构建好的可执行版本，用户可以直接解压运行，**无需**购买任何 Unity 资产。
*   若您希望修改 Unity 端的源码或场景布局，则必须支持原作者，购买正版 3D 模型和相关插件资产。请尊重版权。

## 使用教程

[YouTube](https://www.youtube.com/watch?v=t_5-yUKAs7w) [Bilibili](https://www.bilibili.com/video/BV1wfmXB6E8s)
# KOL Outbound Automation Tool

自动化工具：通过云端浏览器私信 YouTube/TikTok 创作者，抓取邮箱，同步 Google Sheet，支持邮件批量邀约。

## 功能特性

- ✅ **YouTube 私信机器人** - 模拟人工行为，自动发送私信
- ✅ **TikTok 私信机器人** - 模拟手机端操作，自动私信
- ✅ **邮箱自动提取** - 从频道/主页描述中提取邮箱
- ✅ **Google Sheets 同步** - 自动同步联系人数据
- ✅ **邮件批量发送** - 支持模板变量，批量发送邀约邮件
- ✅ **Web 管理界面** - 可视化配置和监控

## 技术栈

- **后端**: Python + FastAPI + Playwright
- **前端**: Next.js (React)
- **数据存储**: Google Sheets
- **邮件**: SMTP

## 项目结构

```
kol-outreach/
├── backend/
│   ├── browser/           # 浏览器自动化模块
│   │   ├── youtube_bot.py    # YouTube 私信机器人
│   │   ├── tiktok_bot.py     # TikTok 私信机器人
│   │   └── email_extractor.py # 邮箱提取器
│   ├── sheets/           # Google Sheet 集成
│   │   └── sync.py
│   ├── mail/             # 邮件发送服务
│   │   └── sender.py
│   ├── main.py           # FastAPI 主入口
│   └── requirements.txt
├── frontend/             # Next.js 前端
│   ├── pages/
│   │   ├── index.js      # 仪表盘
│   │   ├── campaigns.js   # 邮件模板管理
│   │   ├── contacts.js   # 联系人列表
│   │   └── settings.js   # 配置页面
│   ├── components/
│   │   └── Sidebar.js
│   └── context/
│       └── AppContext.js
├── scripts/
│   └── setup.sh          # 环境安装脚本
├── config.example.json   # 配置示例
└── requirements.txt     # Python 依赖
```

## 快速开始

### 1. 安装依赖

```bash
# Python 后端
cd backend
pip install -r requirements.txt
python -m playwright install chromium

# Node 前端
cd frontend
npm install
```

### 2. 配置

复制 `config.example.json` 为 `config.json`，填入：
- YouTube/TikTok 登录凭据
- Google Sheet ID
- 邮件服务 SMTP 配置

### 3. 运行

```bash
# 启动后端 API
cd backend
uvicorn main:app --reload --port 8000

# 启动前端 (新终端)
cd frontend
npm run dev
```

### 4. 访问

- 前端: http://localhost:3001
- 后端 API: http://localhost:8000
- API 文档: http://localhost:8000/docs

## 安全说明

⚠️ **重要提醒**：
- 凭据仅存储在服务端配置文件中，前端不暴露
- 私信频率已做限制，模拟人工行为，避免封号
- 邮箱抓取仅用于商业邀约合规用途
- 建议使用独立账号进行操作，不要用主号

## 云端部署

此工具设计用于云端部署（如腾讯云函数、VPS），需要：

1. **浏览器环境**: 云端需安装 Chrome/Chromium
2. **持久化存储**: 配置和状态需要持久化
3. **账号池管理**: 多个账号轮换使用降低风险

## 常见问题

### Q: 私信被封号怎么办？
A: 
- 降低每日发送量
- 增加操作间隔
- 使用多个账号轮换

### Q: 找不到邮箱怎么办？
A: 
- 邮箱通常在"关于"页面、视频描述、bio 链接中
- 部分创作者不在公开渠道留下邮箱
- 可以尝试搜索 "site:youtube.com {channel_name} email"

### Q: 如何申请 Google Sheets API？
A:
1. 前往 Google Cloud Console
2. 创建新项目或选择已有项目
3. 启用 Google Sheets API
4. 创建服务账号，下载 JSON 密钥
5. 将服务账号邮箱分享给目标 Sheet

## License

MIT License
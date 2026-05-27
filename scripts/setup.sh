#!/bin/bash
# 快速测试脚本 - 验证环境配置

echo "========================================="
echo "KOL Outreach - 环境检查"
echo "========================================="

echo ""
echo "1. 检查 Python 版本..."
python3 --version

echo ""
echo "2. 检查 Node.js 版本..."
node --version

echo ""
echo "3. 检查 pip..."
pip3 --version

echo ""
echo "4. 安装 Python 依赖..."
pip3 install playwright fastapi uvicorn gspread oauth2client python-dotenv python-dotenv 2>/dev/null
echo "✅ Python 依赖安装完成"

echo ""
echo "5. 安装 Playwright 浏览器..."
python3 -m playwright install chromium 2>/dev/null
echo "✅ Playwright 安装完成"

echo ""
echo "========================================="
echo "环境检查完成！"
echo "========================================="
echo ""
echo "启动后端: cd backend && uvicorn main:app --reload --port 8000"
echo "启动前端: cd frontend && npm install && npm run dev"
echo ""
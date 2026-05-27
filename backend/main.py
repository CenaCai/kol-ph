"""
FastAPI 主服务
KOL Outbound Platform - 菲律宾市场 + 金融/贷款
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import json
import os
from datetime import datetime

from .browser.youtube_bot import YouTubeBot
from .browser.tiktok_bot import TikTokBot
from .browser.instagram_bot import InstagramBot
from .browser.email_extractor import EmailExtractor
from .sheets.sync import SheetsManager
from .mail.sender import EmailSender, DEFAULT_TEMPLATES
from .config.search_config import (
    SEARCH_KEYWORDS, SEARCH_CONFIG, DM_TEMPLATES,
    get_platform_keywords, build_dm_message
)

app = FastAPI(title="KOL Outreach Platform", version="2.0.0")

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局状态
state = {
    'youtube_bot': None,
    'tiktok_bot': None,
    'instagram_bot': None,
    'sheets_manager': None,
    'email_sender': None,
    'tasks': {}
}


# ============== 数据模型 ==============

class Contact(BaseModel):
    platform: str
    username: str
    display_name: Optional[str] = ''
    url: str
    follower_count: Optional[str] = ''
    email: Optional[str] = ''
    note: Optional[str] = ''

class EmailTemplate(BaseModel):
    subject: str
    body_html: str
    body_text: Optional[str] = ''

class SendEmailRequest(BaseModel):
    recipients: List[Contact]
    template: EmailTemplate

class DMRequest(BaseModel):
    platform: str  # 'youtube' | 'tiktok' | 'instagram'
    target: str
    message: str

class SearchRequest(BaseModel):
    platform: str
    language: str  # 'en' | 'filipino' | 'taglish'
    keyword: Optional[str] = None  # 自定义关键词


# ============== 配置接口 ==============

@app.post("/api/config")
async def update_config(config: dict):
    """更新配置"""
    with open('config.json', 'w') as f:
        json.dump(config, f, indent=2)
    await init_services(config)
    return {"status": "ok", "message": "配置已更新"}

@app.get("/api/config")
async def get_config():
    """获取配置（不含敏感信息）"""
    if os.path.exists('config.json'):
        with open('config.json', 'r') as f:
            config = json.load(f)
        if 'email' in config:
            config['email']['password'] = '********'
        return config
    return {}


# ============== 搜索配置接口 ==============

@app.get("/api/search/keywords")
async def get_search_keywords():
    """获取搜索关键词配置"""
    return {
        "keywords": SEARCH_KEYWORDS,
        "config": SEARCH_CONFIG
    }

@app.get("/api/search/templates")
async def get_dm_templates():
    """获取私信模板"""
    return {"templates": DM_TEMPLATES}


# ============== 浏览器初始化接口 ==============

@app.post("/api/browser/init")
async def init_browser(platform: str, headless: bool = True):
    """初始化浏览器"""
    try:
        if platform == 'youtube':
            if state['youtube_bot'] is None:
                state['youtube_bot'] = YouTubeBot({'max_daily_messages': SEARCH_CONFIG['dm']['youtube']['max_per_day']})
                await state['youtube_bot'].init_browser(headless)
            return {"status": "ok", "platform": "youtube"}
        
        elif platform == 'tiktok':
            if state['tiktok_bot'] is None:
                state['tiktok_bot'] = TikTokBot({'max_daily_messages': SEARCH_CONFIG['dm']['tiktok']['max_per_day']})
                await state['tiktok_bot'].init_browser(headless)
            return {"status": "ok", "platform": "tiktok"}
        
        elif platform == 'instagram':
            if state['instagram_bot'] is None:
                state['instagram_bot'] = InstagramBot({'max_daily_messages': SEARCH_CONFIG['dm']['instagram']['max_per_day']})
                await state['instagram_bot'].init_browser(headless)
            return {"status": "ok", "platform": "instagram"}
        
        raise HTTPException(status_code=400, detail="不支持的平台")
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.post("/api/browser/login")
async def login(platform: str, credentials: dict):
    """登录平台"""
    try:
        if platform == 'youtube':
            if state['youtube_bot'] is None:
                raise HTTPException(status_code=400, detail="请先初始化浏览器")
            success = await state['youtube_bot'].login(credentials['email'], credentials['password'])
            return {"status": "ok" if success else "failed"}
        
        elif platform == 'tiktok':
            if state['tiktok_bot'] is None:
                raise HTTPException(status_code=400, detail="请先初始化浏览器")
            success = await state['tiktok_bot'].login(credentials['username'], credentials['password'])
            return {"status": "ok" if success else "failed"}
        
        elif platform == 'instagram':
            if state['instagram_bot'] is None:
                raise HTTPException(status_code=400, detail="请先初始化浏览器")
            success = await state['instagram_bot'].login(credentials['username'], credentials['password'])
            return {"status": "ok" if success else "failed"}
        
        raise HTTPException(status_code=400, detail="不支持的平台")
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ============== 私信接口 ==============

@app.post("/api/dm/send")
async def send_dm(request: DMRequest):
    """发送私信"""
    try:
        if request.platform == 'youtube':
            if state['youtube_bot'] is None:
                raise HTTPException(status_code=400, detail="YouTube 机器人未初始化")
            
            result = await state['youtube_bot'].send_message(request.target, request.message)
            
            if result['success'] and state['sheets_manager']:
                await sync_contact(platform='youtube', url=request.target, status='已私信')
            
            return result
        
        elif request.platform == 'tiktok':
            if state['tiktok_bot'] is None:
                raise HTTPException(status_code=400, detail="TikTok 机器人未初始化")
            
            result = await state['tiktok_bot'].send_message(request.target, request.message)
            
            if result['success'] and state['sheets_manager']:
                await sync_contact(platform='tiktok', url=f"https://www.tiktok.com/@{request.target}", status='已私信')
            
            return result
        
        elif request.platform == 'instagram':
            if state['instagram_bot'] is None:
                raise HTTPException(status_code=400, detail="Instagram 机器人未初始化")
            
            result = await state['instagram_bot'].send_message(request.target, request.message)
            
            if result['success'] and state['sheets_manager']:
                await sync_contact(platform='instagram', url=f"https://www.instagram.com/{request.target}/", status='已私信')
            
            return result
        
        raise HTTPException(status_code=400, detail="不支持的平台")
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============== 邮箱提取接口 ==============

@app.get("/api/extract/email")
async def extract_email(platform: str, target: str):
    """从主页提取邮箱"""
    try:
        if platform == 'youtube':
            if state['youtube_bot'] is None:
                raise HTTPException(status_code=400, detail="YouTube 机器人未初始化")
            
            email = await state['youtube_bot'].extract_email_from_description(target)
            
            if email and state['sheets_manager']:
                await sync_contact(platform='youtube', url=target, email=email)
            
            return {"email": email}
        
        elif platform == 'tiktok':
            if state['tiktok_bot'] is None:
                raise HTTPException(status_code=400, detail="TikTok 机器人未初始化")
            
            email = await state['tiktok_bot'].extract_email_from_profile(target)
            
            if email and state['sheets_manager']:
                await sync_contact(platform='tiktok', url=f"https://www.tiktok.com/@{target}", email=email)
            
            return {"email": email}
        
        elif platform == 'instagram':
            if state['instagram_bot'] is None:
                raise HTTPException(status_code=400, detail="Instagram 机器人未初始化")
            
            email = await state['instagram_bot'].extract_email_from_profile(target)
            
            if email and state['sheets_manager']:
                await sync_contact(platform='instagram', url=f"https://www.instagram.com/{target}/", email=email)
            
            return {"email": email}
        
        raise HTTPException(status_code=400, detail="不支持的平台")
    except Exception as e:
        return {"email": None, "error": str(e)}


@app.post("/api/extract/batch")
async def extract_batch(platform: str, targets: List[str]):
    """批量提取邮箱"""
    results = []
    
    for target in targets:
        try:
            if platform == 'youtube':
                email = await state['youtube_bot'].extract_email_from_description(target)
                results.append({'url': target, 'email': email})
            elif platform == 'tiktok':
                email = await state['tiktok_bot'].extract_email_from_profile(target)
                results.append({'username': target, 'email': email})
            elif platform == 'instagram':
                email = await state['instagram_bot'].extract_email_from_profile(target)
                results.append({'username': target, 'email': email})
        except Exception as e:
            results.append({'target': target, 'error': str(e)})
    
    return {"results": results}


# ============== Google Sheets 接口 ==============

@app.get("/api/sheets/contacts")
async def get_contacts(email_required: bool = True):
    """获取联系人列表"""
    if state['sheets_manager'] is None:
        return {"contacts": []}
    
    contacts = state['sheets_manager'].get_pending_contacts(email_required)
    return {"contacts": contacts}


@app.post("/api/sheets/sync")
async def sync_contact(platform: str, url: str, email: str = None, status: str = None):
    """同步联系人到 Sheets"""
    if state['sheets_manager'] is None:
        raise HTTPException(status_code=400, detail="Sheets 管理器未初始化")
    
    contact = {
        'platform': platform,
        'url': url,
        'email': email or '',
        'status': status or '待联系'
    }
    
    row = state['sheets_manager'].add_contact(contact)
    return {"status": "ok", "row": row}


@app.get("/api/sheets/export")
async def export_csv():
    """导出联系人为 CSV"""
    if state['sheets_manager'] is None:
        raise HTTPException(status_code=400, detail="Sheets 管理器未初始化")
    
    filepath = state['sheets_manager'].export_to_csv()
    return {"filepath": filepath}


# ============== 邮件发送接口 ==============

@app.get("/api/email/templates")
async def get_templates():
    """获取预设模板列表"""
    return {"templates": list(DEFAULT_TEMPLATES.keys())}


@app.get("/api/email/template/{name}")
async def get_template(name: str):
    """获取指定模板"""
    if name not in DEFAULT_TEMPLATES:
        raise HTTPException(status_code=404, detail="模板不存在")
    return {"template": DEFAULT_TEMPLATES[name]}


@app.post("/api/email/send")
async def send_email(request: SendEmailRequest, background_tasks: BackgroundTasks):
    """发送邮件（批量）"""
    if state['email_sender'] is None:
        raise HTTPException(status_code=400, detail="邮件发送器未初始化")
    
    recipients = []
    for contact in request.recipients:
        if contact.email:
            recipients.append({
                'email': contact.email,
                'name': contact.display_name or contact.username,
                'channel_name': contact.display_name or contact.username,
                'platform': contact.platform
            })
    
    background_tasks.add_task(
        state['email_sender'].send_batch,
        recipients,
        request.template.dict(),
        delay_seconds=3
    )
    
    return {
        "status": "queued",
        "total": len(recipients),
        "message": f"已加入队列，准备发送 {len(recipients)} 封邮件"
    }


# ============== 统计接口 ==============

@app.get("/api/stats")
async def get_stats():
    """获取所有统计信息"""
    stats = {
        'youtube': None,
        'tiktok': None,
        'instagram': None,
        'email': None
    }
    
    if state['youtube_bot']:
        stats['youtube'] = state['youtube_bot'].get_stats()
    
    if state['tiktok_bot']:
        stats['tiktok'] = state['tiktok_bot'].get_stats()
    
    if state['instagram_bot']:
        stats['instagram'] = state['instagram_bot'].get_stats()
    
    if state['email_sender']:
        stats['email'] = state['email_sender'].get_stats()
    
    return stats


# ============== 初始化 ==============

async def init_services(config: dict):
    """初始化所有服务"""
    if config.get('google_sheets'):
        state['sheets_manager'] = SheetsManager(
            credentials_path=config['google_sheets'].get('credentials_path'),
            spreadsheet_id=config['google_sheets'].get('spreadsheet_id')
        )
        state['sheets_manager'].authenticate()
    
    if config.get('email'):
        state['email_sender'] = EmailSender(config['email'])

@app.on_event("startup")
async def startup():
    if os.path.exists('config.json'):
        with open('config.json', 'r') as f:
            config = json.load(f)
        await init_services(config)

@app.get("/health")
async def health():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
"""
TikTok 私信机器人
通过 Playwright 控制浏览器，模拟人工操作私信创作者
"""

import asyncio
import random
import re
from datetime import datetime
from typing import Optional, Dict, List
from playwright.async_api import async_playwright, Browser, Page, BrowserContext

class TikTokBot:
    """TikTok 私信机器人"""
    
    def __init__(self, config: dict):
        self.config = config
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.sent_count = 0
        # TikTok 限制更严格，默认每天最多10条
        self.max_daily = config.get('max_daily_messages', 10)
        
    async def init_browser(self, headless: bool = True):
        """初始化浏览器"""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(
            headless=headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-web-security'
            ]
        )
        
        self.context = await self.browser.new_context(
            viewport={'width': 390, 'height': 844},  # 手机尺寸模拟
            user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1'
        )
        
        self.page = await self.context.new_page()
    
    async def login(self, username: str, password: str) -> bool:
        """登录 TikTok"""
        try:
            await self.page.goto('https://www.tiktok.com/login', timeout=30000)
            await asyncio.sleep(3)
            
            # 检查是否已登录
            if '/login' not in self.page.url:
                print("已检测到已登录状态")
                return True
            
            # 点击手机/邮箱登录
            try:
                phone_login = await self.page.query_selector('div[data-e2e="login-with-phone"]')
                if phone_login:
                    await phone_login.click()
                    await asyncio.sleep(2)
            except:
                pass
            
            # 输入凭据
            email_input = await self.page.query_selector('input[type="text"]')
            if email_input:
                await email_input.fill(username)
                await asyncio.sleep(1)
                
                # 点击继续
                continue_btn = await self.page.query_selector('button[type="submit"]')
                if continue_btn:
                    await continue_btn.click()
                    await asyncio.sleep(2)
                
                # 输入密码
                password_input = await self.page.query_selector('input[type="password"]')
                if password_input:
                    await password_input.fill(password)
                    await asyncio.sleep(1)
                    await continue_btn.click()
                    await asyncio.sleep(5)
            
            return True
            
        except Exception as e:
            print(f"登录失败: {e}")
            return False
    
    async def send_message(self, username: str, message: str) -> Dict:
        """
        向用户发送私信
        
        Args:
            username: TikTok 用户名 (不带@)
            message: 要发送的消息
        
        Returns:
            dict: {success: bool, error: str}
        """
        if self.sent_count >= self.max_daily:
            return {'success': False, 'error': '每日发送上限已到达'}
        
        try:
            # 访问用户主页
            await self.page.goto(f'https://www.tiktok.com/@{username}', timeout=30000)
            await asyncio.sleep(random.uniform(2, 4))
            
            # 随机滚动，模拟人工
            for _ in range(3):
                await self.page.evaluate('window.scrollBy(0, 200)')
                await asyncio.sleep(0.5)
            
            # 点击消息按钮（Inbox图标）
            # TikTok 移动版的私信入口
            try:
                message_btn = await self.page.query_selector('div[data-e2e="message-icon"]')
                if not message_btn:
                    message_btn = await self.page.query_selector('svg[class*="message"]')
                
                if message_btn:
                    await message_btn.click()
                    await asyncio.sleep(2)
            except:
                pass
            
            # 如果是首次互动，需要先关注或留言才能发私信
            # 尝试找到私信入口或Follow按钮
            
            # 点击Follow按钮
            follow_btn = await self.page.query_selector('div[data-e2e="follow-button"] button')
            if follow_btn:
                await follow_btn.click()
                await asyncio.sleep(1)
            
            # 再次尝试点击消息按钮
            msg_icon = await self.page.query_selector('div[class*="msg-icon"]')
            if msg_icon:
                await msg_icon.click()
                await asyncio.sleep(2)
            
            # 在消息输入框输入内容
            message_input = await self.page.query_selector('div[contenteditable="true"]')
            if not message_input:
                message_input = await self.page.query_selector('textarea')
            
            if message_input:
                await message_input.click()
                await asyncio.sleep(0.5)
                
                # 逐字输入
                for char in message:
                    await self.page.keyboard.type(char, delay=random.uniform(50, 120))
                
                await asyncio.sleep(1)
                
                # 点击发送
                send_btn = await self.page.query_selector('button[data-e2e="send-message-button"]')
                if not send_btn:
                    send_btn = await self.page.query_selector('button[class*="send"]')
                
                if send_btn:
                    await send_btn.click()
                    await asyncio.sleep(2)
                    
                    self.sent_count += 1
                    return {'success': True, 'message': '发送成功'}
            
            return {'success': False, 'error': '无法找到消息输入框'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    async def get_profile_info(self, username: str) -> Dict:
        """获取用户资料：粉丝数、简介"""
        try:
            await self.page.goto(f'https://www.tiktok.com/@{username}', timeout=30000)
            await asyncio.sleep(3)
            
            # 获取用户名
            name_elem = await self.page.query_selector('h1[data-e2e="profile-user-name"]')
            display_name = await name_elem.inner_text() if name_elem else username
            
            # 获取粉丝数
            fans_elem = await self.page.query_selector('strong[data-e2e="profile-follower-count"]')
            follower_count = await fans_elem.inner_text() if fans_elem else 'N/A'
            
            # 获取简介
            bio_elem = await self.page.query_selector('h2[data-e2e="profile-bio"]')
            bio = await bio_elem.inner_text() if bio_elem else ''
            
            # 邮箱提取
            email = None
            if bio:
                email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
                emails = re.findall(email_pattern, bio)
                if emails:
                    email = emails[0]
            
            return {
                'username': username,
                'display_name': display_name,
                'follower_count': follower_count,
                'bio': bio,
                'email': email,
                'url': f'https://www.tiktok.com/@{username}'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    async def extract_email_from_profile(self, username: str) -> Optional[str]:
        """从用户主页提取邮箱"""
        info = await self.get_profile_info(username)
        return info.get('email')
    
    async def close(self):
        """关闭浏览器"""
        if self.browser:
            await self.browser.close()
    
    async def get_stats(self) -> Dict:
        """获取发送统计"""
        return {
            'sent_today': self.sent_count,
            'max_daily': self.max_daily,
            'remaining': self.max_daily - self.sent_count
        }


# 测试代码
async def test():
    config = {
        'max_daily_messages': 10,
    }
    
    bot = TikTokBot(config)
    await bot.init_browser(headless=False)  # 调试时显示浏览器
    
    # 登录（需要填入真实账号）
    # await bot.login('your_username', 'your_password')
    
    # 测试获取用户信息
    info = await bot.get_profile_info('charlidamelio')
    print(info)
    
    await bot.close()


if __name__ == '__main__':
    asyncio.run(test())
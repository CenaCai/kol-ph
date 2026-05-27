"""
YouTube 私信机器人
通过 Playwright 控制浏览器，模拟人工操作私信频道所有者
"""

import asyncio
import random
import re
from datetime import datetime
from typing import Optional, Dict, List
from playwright.async_api import async_playwright, Browser, Page, BrowserContext
import json
import os

class YouTubeBot:
    """YouTube 私信机器人"""
    
    def __init__(self, config: dict):
        self.config = config
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.sent_count = 0
        self.max_daily = config.get('max_daily_messages', 30)  # 默认每天最多30条
        
    async def init_browser(self, headless: bool = True):
        """初始化浏览器"""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(
            headless=headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox'
            ]
        )
        
        # 创建上下文（隔离的浏览器会话）
        self.context = await self.browser.new_context(
            viewport={'width': 1280, 'height': 720},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        self.page = await self.context.new_page()
        await self.page.set_viewport_size({'width': 1280, 'height': 720})
        
    async def login(self, email: str, password: str) -> bool:
        """登录 YouTube"""
        try:
            await self.page.goto('https://www.youtube.com/', timeout=30000)
            await asyncio.sleep(2)
            
            # 检查是否已登录
            sign_button = await self.page.query_selector('button[aria-label="Sign in"]')
            if not sign_button:
                print("已检测到已登录状态")
                return True
            
            # 点击登录
            await self.page.click('button[aria-label="Sign in"]')
            await asyncio.sleep(2)
            
            # 输入邮箱
            await self.page.fill('input[type="email"]', email)
            await asyncio.sleep(1)
            await self.page.click('#identifierNext')
            await asyncio.sleep(2)
            
            # 输入密码
            await self.page.fill('input[type="password"]', password)
            await asyncio.sleep(1)
            await self.page.click('#passwordNext')
            await asyncio.sleep(5)
            
            return True
        except Exception as e:
            print(f"登录失败: {e}")
            return False
    
    async def send_message(self, channel_url: str, message: str) -> Dict:
        """
        向频道发送私信
        
        Args:
            channel_url: 频道URL (e.g., https://www.youtube.com/channel/UCxxxx)
            message: 要发送的消息
        
        Returns:
            dict: {success: bool, error: str}
        """
        if self.sent_count >= self.max_daily:
            return {'success': False, 'error': '每日发送上限已到达'}
        
        try:
            # 访问频道
            await self.page.goto(channel_url, timeout=30000)
            await asyncio.sleep(random.uniform(2, 4))
            
            # 滚动页面模拟人工行为
            await self.page.evaluate('window.scrollBy(0, 300)')
            await asyncio.sleep(1)
            
            # 点击"关于"标签
            about_tab = await self.page.query_selector('tab[title="About"]')
            if about_tab:
                await about_tab.click()
            else:
                # 尝试点击About链接
                about_link = await self.page.query_selector('a[href*="/about"]')
                if about_link:
                    await about_link.click()
            
            await asyncio.sleep(2)
            
            # 点击"自定义"或"消息"按钮
            # 很多频道需要先订阅才能发消息
            try:
                # 点击订阅按钮
                subscribe_btn = await self.page.query_selector('tp-yt-paper-button#subscribe-button button')
                if subscribe_btn:
                    await subscribe_btn.click()
                    await asyncio.sleep(2)
            except:
                pass
            
            # 点击消息按钮
            message_btn = await self.page.query_selector('button[aria-label*="Message"]')
            if not message_btn:
                message_btn = await self.page.query_selector('yt-button-shape button:has-text("Message")')
            
            if not message_btn:
                # 尝试寻找直接链接
                message_link = await self.page.query_selector('a[href*="/messages"]')
                if message_link:
                    await message_link.click()
                else:
                    return {'success': False, 'error': '无法找到消息按钮，频道可能不支持私信'}
            
            await message_btn.click()
            await asyncio.sleep(2)
            
            # 输入消息
            message_input = await self.page.query_selector('div[contenteditable="true"]')
            if not message_input:
                return {'success': False, 'error': '无法找到消息输入框'}
            
            await message_input.click()
            await asyncio.sleep(0.5)
            
            # 逐字输入，模拟人工
            for char in message:
                await self.page.keyboard.type(char, delay=random.uniform(30, 80))
            
            await asyncio.sleep(1)
            
            # 点击发送
            send_btn = await self.page.query_selector('yt-button-renderer button:has-text("Send")')
            if not send_btn:
                send_btn = await self.page.query_selector('button[aria-label="Send"]')
            
            if send_btn:
                await send_btn.click()
                await asyncio.sleep(2)
                
                self.sent_count += 1
                return {'success': True, 'message': '发送成功'}
            else:
                return {'success': False, 'error': '无法找到发送按钮'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    async def get_channel_info(self, channel_url: str) -> Dict:
        """获取频道信息：名称、订阅数、简介"""
        try:
            await self.page.goto(channel_url, timeout=30000)
            await asyncio.sleep(3)
            
            # 获取频道名称
            name_elem = await self.page.query_selector('yt-formatted-string.ytd-channel-name a')
            channel_name = await name_elem.inner_text() if name_elem else 'Unknown'
            
            # 获取订阅数
            sub_elem = await self.page.query_selector('yt-formatted-string#subscriber-count')
            subscriber_count = await sub_elem.inner_text() if sub_elem else 'N/A'
            
            # 获取简介（在about页面）
            about_link = await self.page.query_selector('a[href*="/about"]')
            if about_link:
                await about_link.click()
                await asyncio.sleep(2)
            
            desc_elem = await self.page.query_selector('meta[name="description"]')
            description = ''
            if desc_elem:
                description = await desc_elem.get_attribute('content') or ''
            
            return {
                'name': channel_name,
                'subscriber_count': subscriber_count,
                'description': description,
                'url': channel_url
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    async def extract_email_from_description(self, channel_url: str) -> Optional[str]:
        """从频道简介中提取邮箱"""
        info = await self.get_channel_info(channel_url)
        description = info.get('description', '')
        
        # 邮箱正则匹配
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        emails = re.findall(email_pattern, description)
        
        if emails:
            return emails[0]
        
        # 也检查about页面
        try:
            about_url = channel_url.rstrip('/') + '/about'
            await self.page.goto(about_url, timeout=30000)
            await asyncio.sleep(2)
            
            page_text = await self.page.inner_text('body')
            emails = re.findall(email_pattern, page_text)
            
            if emails:
                return emails[0]
        except:
            pass
        
        return None
    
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
        'max_daily_messages': 30,
    }
    
    bot = YouTubeBot(config)
    await bot.init_browser(headless=False)  # 调试时显示浏览器
    
    # 登录（需要填入真实账号）
    # await bot.login('your_email@gmail.com', 'your_password')
    
    # 测试获取频道信息
    info = await bot.get_channel_info('https://www.youtube.com/@MrBeast')
    print(info)
    
    await bot.close()


if __name__ == '__main__':
    asyncio.run(test())
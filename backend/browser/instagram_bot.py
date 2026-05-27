"""
Instagram 私信机器人
通过 Playwright 控制浏览器，模拟人工操作私信创作者
"""

import asyncio
import random
import re
from typing import Optional, Dict, List
from playwright.async_api import async_playwright, Browser, Page, BrowserContext

class InstagramBot:
    """Instagram 私信机器人"""
    
    def __init__(self, config: dict):
        self.config = config
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.sent_count = 0
        # Instagram 限制更严格，默认每天最多20条
        self.max_daily = config.get('max_daily_messages', 20)
        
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
        """登录 Instagram"""
        try:
            await self.page.goto('https://www.instagram.com/', timeout=30000)
            await asyncio.sleep(3)
            
            # 检查是否已登录
            if '/accounts/login/' not in self.page.url:
                print("已检测到已登录状态")
                return True
            
            # 点击登录按钮
            try:
                login_btn = await self.page.query_selector('a[href="/accounts/login/"]')
                if login_btn:
                    await login_btn.click()
                    await asyncio.sleep(2)
            except:
                pass
            
            # 输入用户名
            username_input = await self.page.query_selector('input[name="username"]')
            if username_input:
                await username_input.fill(username)
                await asyncio.sleep(0.5)
            
            # 输入密码
            password_input = await self.page.query_selector('input[name="password"]')
            if password_input:
                await password_input.fill(password)
                await asyncio.sleep(0.5)
                
                # 点击登录
                submit_btn = await self.page.query_selector('button[type="submit"]')
                if submit_btn:
                    await submit_btn.click()
                    await asyncio.sleep(5)
            
            # 处理"保存信息"弹窗
            try:
                save_btn = await self.page.query_selector('button:has-text("Save Info")')
                if save_btn:
                    await save_btn.click()
                    await asyncio.sleep(2)
            except:
                pass
            
            # 处理"开启通知"弹窗
            try:
                not_now = await self.page.query_selector('button:has-text("Not Now")')
                if not_now:
                    await not_now.click()
                    await asyncio.sleep(2)
            except:
                pass
            
            return True
            
        except Exception as e:
            print(f"登录失败: {e}")
            return False
    
    async def send_message(self, username: str, message: str) -> Dict:
        """
        向用户发送私信
        
        Args:
            username: Instagram 用户名
            message: 要发送的消息
        
        Returns:
            dict: {success: bool, error: str}
        """
        if self.sent_count >= self.max_daily:
            return {'success': False, 'error': '每日发送上限已到达'}
        
        try:
            # 访问用户主页
            await self.page.goto(f'https://www.instagram.com/{username}/', timeout=30000)
            await asyncio.sleep(random.uniform(2, 4))
            
            # 随机滚动，模拟人工
            for _ in range(3):
                await self.page.evaluate('window.scrollBy(0, 200)')
                await asyncio.sleep(0.5)
            
            # 点击消息按钮
            try:
                # 桌面版的Message按钮
                msg_btn = await self.page.query_selector('a[href*="/direct/"]')
                if not msg_btn:
                    # 移动版的发送消息按钮
                    msg_btn = await self.page.query_selector('button:has-text("Message")')
                if not msg_btn:
                    # 直接信息按钮
                    msg_btn = await self.page.query_selector('div[role="button"]:has-text("Message")')
                
                if msg_btn:
                    await msg_btn.click()
                    await asyncio.sleep(2)
            except:
                pass
            
            # 在消息输入框输入内容
            message_input = await self.page.query_selector('div[contenteditable="true"][role="textbox"]')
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
                send_btn = await self.page.query_selector('button:has-text("Send")')
                if not send_btn:
                    send_btn = await self.page.query_selector('div[role="button"][aria-label="Send"]')
                if not send_btn:
                    send_btn = await self.page.query_selector('button[type="submit"]')
                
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
            await self.page.goto(f'https://www.instagram.com/{username}/', timeout=30000)
            await asyncio.sleep(3)
            
            # 获取用户名
            name_elem = await self.page.query_selector('span.x1lliihq')
            display_name = await name_elem.inner_text() if name_elem else username
            
            # 获取粉丝数
            followers_elem = await self.page.query_selector('a[href*="followers"] span')
            if not followers_elem:
                followers_elem = await self.page.query_selector('header section span')
            
            follower_count = await followers_elem.inner_text() if followers_elem else 'N/A'
            
            # 获取简介
            bio_elem = await self.page.query_selector('div._ap3a')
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
                'url': f'https://www.instagram.com/{username}/'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    async def extract_email_from_profile(self, username: str) -> Optional[str]:
        """从用户主页提取邮箱"""
        info = await self.get_profile_info(username)
        return info.get('email')
    
    async def search_by_hashtag(self, hashtag: str, limit: int = 20) -> List[Dict]:
        """
        按话题标签搜索用户
        
        Args:
            hashtag: 话题标签（不带#）
            limit: 返回数量限制
        
        Returns:
            List[Dict]: 用户信息列表
        """
        try:
            await self.page.goto(f'https://www.instagram.com/explore/tags/{hashtag}/', timeout=30000)
            await asyncio.sleep(3)
            
            users = []
            
            # 滚动加载更多内容
            for _ in range(5):
                await self.page.evaluate('window.scrollBy(0, 500)')
                await asyncio.sleep(1)
            
            # 提取帖子作者
            # 注意：Instagram 的 DOM 结构可能会有变化
            links = await self.page.query_selector_all('article a')
            
            seen_usernames = set()
            for link in links:
                if len(users) >= limit:
                    break
                    
                href = await link.get_attribute('href')
                if href and '/p/' in href:
                    # 访问帖子获取作者信息
                    post_url = f'https://www.instagram.com{href}'
                    await self.page.goto(post_url, timeout=30000)
                    await asyncio.sleep(2)
                    
                    # 获取作者
                    author_elem = await self.page.query_selector('header a')
                    if author_elem:
                        author_href = await author_elem.get_attribute('href')
                        author_username = author_href.strip('/').split('/')[-1]
                        
                        if author_username and author_username not in seen_usernames:
                            seen_usernames.add(author_username)
                            
                            # 获取邮箱
                            email = await self.extract_email_from_profile(author_username)
                            
                            users.append({
                                'username': author_username,
                                'url': f'https://www.instagram.com/{author_username}/',
                                'email': email
                            })
            
            return users
            
        except Exception as e:
            print(f"搜索失败: {e}")
            return []
    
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
        'max_daily_messages': 20,
    }
    
    bot = InstagramBot(config)
    await bot.init_browser(headless=False)
    
    # 登录（需要填入真实账号）
    # await bot.login('your_username', 'your_password')
    
    # 测试获取用户信息
    info = await bot.get_profile_info('instagram')
    print(info)
    
    await bot.close()


if __name__ == '__main__':
    asyncio.run(test())
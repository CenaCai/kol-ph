"""
邮箱提取器
从YouTube/TikTok频道提取邮箱
"""

import asyncio
import random
import re
from typing import Optional, List, Dict
from playwright.async_api import Page, BrowserContext

class EmailExtractor:
    """邮箱提取器"""
    
    def __init__(self, page: Page):
        self.page = page
        self.email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    
    async def extract_from_youtube_channel(self, channel_url: str) -> Optional[str]:
        """从YouTube频道提取邮箱"""
        try:
            # 访问频道
            await self.page.goto(channel_url, timeout=30000)
            await asyncio.sleep(3)
            
            # 方法1: 检查页面描述
            meta_desc = await self.page.query_selector('meta[name="description"]')
            if meta_desc:
                content = await meta_desc.get_attribute('content')
                emails = re.findall(self.email_pattern, content)
                if emails:
                    return self._filter_valid_email(emails)
            
            # 方法2: 点击About页面
            try:
                about_link = await self.page.query_selector('a[href*="/about"]')
                if about_link:
                    await about_link.click()
                    await asyncio.sleep(2)
            except:
                pass
            
            # 方法3: 搜索页面中的邮箱
            page_text = await self.page.inner_text('body')
            emails = re.findall(self.email_pattern, page_text)
            if emails:
                return self._filter_valid_email(emails)
            
            # 方法4: 检查视频描述（最新视频）
            await self.page.goto(channel_url, timeout=30000)
            await asyncio.sleep(2)
            
            # 尝试点击Videos标签
            videos_link = await self.page.query_selector('a[href*="/videos"]')
            if videos_link:
                await videos_link.click()
                await asyncio.sleep(2)
                
                # 点击第一个视频
                first_video = await self.page.query_selector('ytd-grid-video-renderer a#video-title')
                if first_video:
                    await first_video.click()
                    await asyncio.sleep(3)
                    
                    # 检查视频描述
                    desc_elem = await self.page.query_selector('#description-inline-expander')
                    if desc_elem:
                        text = await desc_elem.inner_text()
                        emails = re.findall(self.email_pattern, text)
                        if emails:
                            return self._filter_valid_email(emails)
            
            return None
            
        except Exception as e:
            print(f"提取邮箱失败: {e}")
            return None
    
    async def extract_from_tiktok_profile(self, username: str) -> Optional[str]:
        """从TikTok主页提取邮箱"""
        try:
            await self.page.goto(f'https://www.tiktok.com/@{username}', timeout=30000)
            await asyncio.sleep(3)
            
            # 方法1: 直接检查Bio
            bio_elem = await self.page.query_selector('h2[data-e2e="profile-bio"]')
            if bio_elem:
                bio = await bio_elem.inner_text()
                emails = re.findall(self.email_pattern, bio)
                if emails:
                    return self._filter_valid_email(emails)
            
            # 方法2: 点击"关于"或Contact按钮
            about_btn = await self.page.query_selector('div[data-e2e="profile-bio"]')
            if about_btn:
                # 检查父元素
                parent = await about_btn.evaluate('el => el.parentElement.innerText')
                emails = re.findall(self.email_pattern, parent)
                if emails:
                    return self._filter_valid_email(emails)
            
            # 方法3: 搜索页面
            page_text = await self.page.inner_text('body')
            emails = re.findall(self.email_pattern, page_text)
            if emails:
                return self._filter_valid_email(emails)
            
            return None
            
        except Exception as e:
            print(f"提取邮箱失败: {e}")
            return None
    
    def _filter_valid_email(self, emails: List[str]) -> Optional[str]:
        """过滤有效的邮箱"""
        # 过滤掉 noreply, no-reply, example 等明显的无效邮箱
        invalid_keywords = ['noreply', 'no-reply', 'example.com', 'test@', 'placeholder']
        
        for email in emails:
            email_lower = email.lower()
            if not any(kw in email_lower for kw in invalid_keywords):
                return email
        
        return emails[0] if emails else None
    
    async def extract_batch(self, targets: List[Dict]) -> List[Dict]:
        """
        批量提取
        
        Args:
            targets: [{'platform': 'youtube', 'url': '...'}, ...]
        
        Returns:
            List[Dict]: [{'platform': 'youtube', 'url': '...', 'email': '...', 'success': True}, ...]
        """
        results = []
        
        for target in targets:
            try:
                platform = target.get('platform')
                url = target.get('url') or target.get('username')
                
                if platform == 'youtube':
                    email = await self.extract_from_youtube_channel(url)
                elif platform == 'tiktok':
                    email = await self.extract_from_tiktok_profile(url)
                else:
                    email = None
                
                results.append({
                    'platform': platform,
                    'target': url,
                    'email': email,
                    'success': email is not None
                })
                
            except Exception as e:
                results.append({
                    'platform': target.get('platform'),
                    'target': target.get('url') or target.get('username'),
                    'email': None,
                    'success': False,
                    'error': str(e)
                })
            
            # 随机延迟避免请求过快
            await asyncio.sleep(random.uniform(1, 3))
        
        return results


# 独立运行测试
async def test():
    from playwright.async_api import async_playwright
    
    playwright = await async_playwright().start()
    browser = await playwright.chromium.launch(headless=False)
    context = await browser.new_context()
    page = await context.new_page()
    
    extractor = EmailExtractor(page)
    
    # 测试 YouTube
    email = await extractor.extract_from_youtube_channel('https://www.youtube.com/@MrBeast')
    print(f"YouTube Email: {email}")
    
    # 测试 TikTok
    # email = await extractor.extract_from_tiktok_profile('charlidamelio')
    # print(f"TikTok Email: {email}")
    
    await browser.close()


if __name__ == '__main__':
    asyncio.run(test())
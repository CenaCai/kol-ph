"""
邮件发送模块
支持模板变量、批量发送、追踪打开状态
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from typing import List, Dict, Optional
from datetime import datetime
import json
import re

class EmailSender:
    """邮件发送器"""
    
    def __init__(self, config: dict):
        """
        初始化邮件发送器
        
        Args:
            config: {
                'smtp_server': 'smtp.gmail.com',
                'smtp_port': 587,
                'sender_email': 'xxx@gmail.com',
                'sender_password': 'xxx',
                'use_tls': True
            }
        """
        self.config = config
        self.sent_count = 0
        self.max_daily = config.get('max_daily_emails', 100)
        
    def validate_email(self, email: str) -> bool:
        """验证邮箱格式"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def create_template(self, subject: str, body_html: str, body_text: str = None) -> Dict:
        """
        创建邮件模板
        
        Args:
            subject: 邮件主题（支持变量 {name}, {channel_name} 等）
            body_html: HTML 格式正文
            body_text: 纯文本正文（可选）
        
        Returns:
            dict: 模板对象
        """
        return {
            'subject': subject,
            'body_html': body_html,
            'body_text': body_text or self._html_to_text(body_html),
            'created_at': datetime.now().isoformat()
        }
    
    def _html_to_text(self, html: str) -> str:
        """简单的 HTML 转纯文本"""
        # 移除 HTML 标签
        text = re.sub(r'<br\s*/?>', '\n', html)
        text = re.sub(r'<p\s*/?>', '\n', text)
        text = re.sub(r'<[^>]+>', '', text)
        # 清理多余空白
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text.strip()
    
    def render_template(self, template: Dict, variables: Dict) -> Dict:
        """
        渲染模板，替换变量
        
        Args:
            template: 模板对象
            variables: 变量字典 {'name': 'John', 'channel_name': 'Test Channel'}
        
        Returns:
            dict: 渲染后的邮件内容
        """
        subject = template['subject']
        body_html = template['body_html']
        body_text = template['body_text']
        
        # 替换所有变量
        for key, value in variables.items():
            placeholder = f'{{{key}}}'
            subject = subject.replace(placeholder, str(value))
            body_html = body_html.replace(placeholder, str(value))
            body_text = body_text.replace(placeholder, str(value))
        
        return {
            'subject': subject,
            'body_html': body_html,
            'body_text': body_text
        }
    
    def send_email(self, to_email: str, subject: str, body_html: str, body_text: str = None) -> Dict:
        """
        发送单封邮件
        
        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            body_html: HTML 正文
            body_text: 纯文本正文
        
        Returns:
            dict: {success: bool, message: str}
        """
        if not self.validate_email(to_email):
            return {'success': False, 'error': '无效的邮箱格式'}
        
        if self.sent_count >= self.max_daily:
            return {'success': False, 'error': '每日发送上限已到达'}
        
        try:
            # 创建邮件
            message = MIMEMultipart('alternative')
            message['Subject'] = Header(subject, 'utf-8')
            message['From'] = self.config['sender_email']
            message['To'] = to_email
            
            # 添加纯文本版本
            if body_text:
                message.attach(MIMEText(body_text, 'plain', 'utf-8'))
            
            # 添加 HTML 版本
            message.attach(MIMEText(body_html, 'html', 'utf-8'))
            
            # 发送邮件
            context = ssl.create_default_context()
            
            if self.config.get('use_tls', True):
                with smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port']) as server:
                    server.starttls(context=context)
                    server.login(self.config['sender_email'], self.config['sender_password'])
                    server.send_message(message)
            else:
                with smtplib.SMTP_SSL(self.config['smtp_server'], self.config['smtp_port'], context=context) as server:
                    server.login(self.config['sender_email'], self.config['sender_password'])
                    server.send_message(message)
            
            self.sent_count += 1
            
            return {
                'success': True,
                'message': f'邮件已发送至 {to_email}',
                'sent_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def send_batch(self, recipients: List[Dict], template: Dict, delay_seconds: int = 2) -> Dict:
        """
        批量发送邮件
        
        Args:
            recipients: 收件人列表 [{'email': 'xxx@xxx.com', 'name': 'John', ...}]
            template: 邮件模板
            delay_seconds: 发送间隔（秒），用于避免被限流
        
        Returns:
            dict: 发送结果统计
        """
        import time
        
        results = {
            'total': len(recipients),
            'sent': 0,
            'failed': 0,
            'errors': []
        }
        
        for recipient in recipients:
            if self.sent_count >= self.max_daily:
                results['errors'].append({'email': recipient.get('email'), 'error': '发送上限'})
                results['failed'] += 1
                break
            
            # 渲染模板
            email_content = self.render_template(template, recipient)
            
            # 发送
            result = self.send_email(
                to_email=recipient['email'],
                subject=email_content['subject'],
                body_html=email_content['body_html'],
                body_text=email_content['body_text']
            )
            
            if result['success']:
                results['sent'] += 1
            else:
                results['failed'] += 1
                results['errors'].append({
                    'email': recipient.get('email'),
                    'error': result.get('error', '未知错误')
                })
            
            # 间隔
            if delay_seconds > 0 and results['sent'] + results['failed'] < len(recipients):
                time.sleep(delay_seconds)
        
        return results
    
    def get_stats(self) -> Dict:
        """获取发送统计"""
        return {
            'sent_today': self.sent_count,
            'max_daily': self.max_daily,
            'remaining': self.max_daily - self.sent_count
        }
    
    def reset_daily_count(self):
        """重置每日计数（通常由调度器在午夜调用）"""
        self.sent_count = 0


# 预设模板
DEFAULT_TEMPLATES = {
    'intro': {
        'subject': '✨ 合作邀请 - {channel_name}',
        'body_html': '''
        <html>
        <body>
            <p>Hi {name},</p>
            <p>我是 {your_name}，来自 {your_company}。</p>
            <p>我非常欣赏您关于 {topic} 的内容，您的频道给我留下了深刻印象。</p>
            <p>我们正在寻找优质创作者进行合作，如果您感兴趣，请回复这封邮件，我很乐意详细说明合作方案。</p>
            <p>期待您的回复！</p>
            <p>Best regards,<br>{your_name}<br>{your_company}</p>
        </body>
        </html>
        ''',
        'body_text': '''
        Hi {name},

        我是 {your_name}，来自 {your_company}。

        我非常欣赏您关于 {topic} 的内容，您的频道给我留下了深刻印象。

        我们正在寻找优质创作者进行合作，如果您感兴趣，请回复这封邮件，我很乐意详细说明合作方案。

        期待您的回复！

        Best regards,
        {your_name}
        {your_company}
        '''
    },
    'collab': {
        'subject': '🤝 商业合作机会 - {channel_name}',
        'body_html': '''
        <html>
        <body>
            <p>Hi {name},</p>
            <p>您的内容在 {topic} 领域非常有影响力，我们希望与您合作。</p>
            <p>合作形式包括：产品测评、品牌植入、直播带货等。</p>
            <p>如果感兴趣，我可以发送详细的合作方案供您参考。</p>
            <p>期待合作！</p>
            <p>{your_name}<br>{your_company}<br>{your_contact}</p>
        </body>
        </html>
        '''
    }
}


# 使用示例
def example():
    config = {
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587,
        'sender_email': 'your_email@gmail.com',
        'sender_password': 'your_app_password',  # 使用应用专用密码
        'max_daily_emails': 100
    }
    
    sender = EmailSender(config)
    
    # 使用默认模板
    template = sender.create_template(
        subject='✨ 合作邀请 - {channel_name}',
        body_html=DEFAULT_TEMPLATES['intro']['body_html']
    )
    
    # 发送给单个联系人
    result = sender.send_email(
        to_email='test@example.com',
        subject='合作邀请',
        body_html='<p>Hi there!</p><p>我们想和您合作...</p>'
    )
    print(result)
    
    # 批量发送
    recipients = [
        {'email': 'creator1@example.com', 'name': 'John', 'channel_name': 'Channel1'},
        {'email': 'creator2@example.com', 'name': 'Jane', 'channel_name': 'Channel2'},
    ]
    
    results = sender.send_batch(recipients, template, delay_seconds=3)
    print(f"发送完成: {results['sent']} 成功, {results['failed']} 失败")


if __name__ == '__main__':
    example()
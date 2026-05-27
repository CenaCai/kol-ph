"""
Google Sheets 同步模块
将提取的邮箱同步到指定的 Google Sheet
"""

import gspread
from google.oauth2.service_account import Credentials
from typing import List, Dict, Optional
import json
from datetime import datetime

class SheetsManager:
    """Google Sheets 管理器"""
    
    def __init__(self, credentials_path: str = None, spreadsheet_id: str = None):
        """
        初始化 Sheets 管理器
        
        Args:
            credentials_path: Google 服务账号 JSON 文件路径
            spreadsheet_id: 电子表格 ID（从 URL 中提取）
        """
        self.credentials_path = credentials_path
        self.spreadsheet_id = spreadsheet_id
        self.client = None
        self.spreadsheet = None
        
    def authenticate(self, scopes: List[str] = None):
        """
        认证 Google Sheets API
        
        Args:
            scopes: API 权限范围，默认使用 Sheets 和 Drive
        """
        if scopes is None:
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive.readonly'
            ]
        
        if self.credentials_path:
            creds = Credentials.from_service_account_file(
                self.credentials_path, 
                scopes=scopes
            )
            self.client = gspread.authorize(creds)
        else:
            # 从环境变量或配置文件读取
            creds_dict = json.loads(os.environ.get('GOOGLE_CREDENTIALS', '{}'))
            if creds_dict:
                creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
                self.client = gspread.authorize(creds)
            else:
                raise ValueError("未提供 Google 凭据")
    
    def open_spreadsheet(self, spreadsheet_id: str = None):
        """打开电子表格"""
        if not self.client:
            self.authenticate()
        
        self.spreadsheet_id = spreadsheet_id or self.spreadsheet_id
        if not self.spreadsheet_id:
            raise ValueError("未指定电子表格 ID")
        
        self.spreadsheet = self.client.open_by_key(self.spreadsheet_id)
        return self.spreadsheet
    
    def get_or_create_sheet(self, sheet_name: str = "KOL Contacts") -> gspread.Worksheet:
        """获取或创建工作表"""
        if not self.spreadsheet:
            self.open_spreadsheet()
        
        try:
            worksheet = self.spreadsheet.worksheet(sheet_name)
        except gspread.WorksheetNotFound:
            worksheet = self.spreadsheet.add_worksheet(sheet_name, rows=1000, cols=10)
        
        return worksheet
    
    def setup_headers(self, worksheet: gspread.Worksheet = None):
        """设置表头"""
        if worksheet is None:
            worksheet = self.get_or_create_sheet()
        
        headers = [
            '序号', '平台', '用户名', '显示名称', '主页链接', 
            '粉丝数', '邮箱', '发现时间', '状态', '备注'
        ]
        
        # 更新表头
        worksheet.update('A1:J1', [headers])
        
        # 格式化表头
        worksheet.format('A1:J1', {
            'backgroundColor': {'red': 0.2, 'green': 0.4, 'blue': 0.8},
            'textFormat': {'bold': True, 'foregroundColor': {'red': 1, 'green': 1, 'blue': 1}}
        })
        
        return worksheet
    
    def add_contact(self, contact: Dict, worksheet: gspread.Worksheet = None) -> int:
        """
        添加联系人到 Sheets
        
        Args:
            contact: 联系人信息字典
                {
                    'platform': 'youtube' | 'tiktok',
                    'username': 'xxx',
                    'display_name': 'xxx',
                    'url': 'https://...',
                    'follower_count': '100K',
                    'email': 'xxx@xxx.com'
                }
            worksheet: 工作表对象
        
        Returns:
            int: 添加的行号
        """
        if worksheet is None:
            worksheet = self.get_or_create_sheet()
        
        # 检查是否已存在该联系人
        all_values = worksheet.get_all_values()
        for i, row in enumerate(all_values[1:], start=2):  # 跳过表头
            if row[4] == contact.get('url', ''):  # 检查链接是否相同
                return i  # 已存在
        
        # 准备行数据
        row = [
            len(all_values),  # 序号
            contact.get('platform', ''),
            contact.get('username', ''),
            contact.get('display_name', ''),
            contact.get('url', ''),
            contact.get('follower_count', ''),
            contact.get('email', ''),
            datetime.now().strftime('%Y-%m-%d %H:%M'),
            '待联系',  # 状态
            contact.get('note', '')  # 备注
        ]
        
        # 添加新行
        worksheet.append_row(row)
        
        return len(all_values)
    
    def add_contacts_batch(self, contacts: List[Dict]) -> int:
        """批量添加联系人"""
        worksheet = self.get_or_create_sheet()
        count = 0
        
        for contact in contacts:
            try:
                self.add_contact(contact, worksheet)
                count += 1
            except Exception as e:
                print(f"添加联系人失败: {e}")
        
        return count
    
    def update_contact_status(self, row: int, status: str, note: str = None):
        """更新联系人状态"""
        worksheet = self.get_or_create_sheet()
        
        update_data = {'I': status}  # 状态列
        if note:
            update_data['J'] = note  # 备注列
        
        for col, value in update_data.items():
            worksheet.update(f'{col}{row}', value)
    
    def get_all_contacts(self) -> List[Dict]:
        """获取所有联系人"""
        worksheet = self.get_or_create_sheet()
        all_values = worksheet.get_all_values()
        
        contacts = []
        for row in all_values[1:]:  # 跳过表头
            if row[0]:  # 有序号
                contacts.append({
                    'index': row[0],
                    'platform': row[1],
                    'username': row[2],
                    'display_name': row[3],
                    'url': row[4],
                    'follower_count': row[5],
                    'email': row[6],
                    'discovered_at': row[7],
                    'status': row[8],
                    'note': row[9]
                })
        
        return contacts
    
    def get_pending_contacts(self, email_required: bool = True) -> List[Dict]:
        """获取待联系且有邮箱的联系人"""
        all_contacts = self.get_all_contacts()
        
        pending = []
        for contact in all_contacts:
            if contact['status'] == '待联系':
                if email_required and contact['email']:
                    pending.append(contact)
                elif not email_required:
                    pending.append(contact)
        
        return pending
    
    def mark_as_contacted(self, row: int):
        """标记为已联系"""
        self.update_contact_status(row, '已联系')
    
    def mark_as_replied(self, row: int):
        """标记为已回复"""
        self.update_contact_status(row, '已回复')
    
    def export_to_csv(self, filepath: str = 'contacts_export.csv'):
        """导出为 CSV 文件"""
        import csv
        
        contacts = self.get_all_contacts()
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            if contacts:
                writer = csv.DictWriter(f, fieldnames=contacts[0].keys())
                writer.writeheader()
                writer.writerows(contacts)
        
        return filepath


# 使用示例
def example():
    # 初始化
    manager = SheetsManager(
        credentials_path='./google_credentials.json',
        spreadsheet_id='your_spreadsheet_id_here'
    )
    
    # 认证
    manager.authenticate()
    
    # 确保表头存在
    manager.setup_headers()
    
    # 添加单个联系人
    manager.add_contact({
        'platform': 'youtube',
        'username': 'mrbeast',
        'display_name': 'MrBeast',
        'url': 'https://www.youtube.com/@MrBeast',
        'follower_count': '200M',
        'email': 'contact@mrbeast.com'
    })
    
    # 批量添加
    contacts = [
        {'platform': 'tiktok', 'username': 'charlidamelio', 'email': 'charli@example.com'},
        {'platform': 'youtube', 'username': 'pewdiepie', 'email': 'felix@example.com'},
    ]
    manager.add_contacts_batch(contacts)
    
    # 获取待联系列表
    pending = manager.get_pending_contacts()
    print(f"待联系: {len(pending)} 人")
    
    # 导出
    manager.export_to_csv()


if __name__ == '__main__':
    example()
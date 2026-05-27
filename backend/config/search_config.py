"""
菲律宾市场 KOL 搜索配置
支持英文、菲律宾语、菲律宾英语
"""

# 固定搜索关键词配置 - 菲律宾 + 金融/贷款
SEARCH_KEYWORDS = {
    'en': {
        'name': 'English',
        'platforms': {
            'youtube': [
                'Philippines personal loan',
                'Philippines financial loan',
                'Philippines online lending',
                'Philippines credit score',
                'Philippines banking tips',
                'Philippines investment',
                'Philippines mortgage',
                'Philippines salary loan',
                'Philippines SME financing',
                'Philippines microfinance',
            ],
            'tiktok': [
                'pinoy loans',
                'philippines personal finance',
                'pinoy budgeting tips',
                'ph money tips',
                'philippines investment',
                'pinoy money hack',
                'ph credit card',
                'philippines banking',
                'gulong pilipinas',
                'pinoy wealth',
            ],
            'instagram': [
                'pinoyfinance',
                'phmoney',
                'philippinesloans',
                'pinoybusiness',
                'phinvest',
                'pinoywealth',
                'phfinance',
                'moneybagofficial',
                'pinoypreneur',
                'phlending',
            ]
        }
    },
    'filipino': {
        'name': 'Filipino (Tagalog)',
        'platforms': {
            'youtube': [
                'pilipinas personal loan',
                'pilipinas pera loan',
                'utang sa pilipinas',
                'kreditong pananalapi pilipinas',
                'bangko pilipinas',
                'puhunan pilipinas',
                'kita sa pilipinas',
                'hiraya pera',
                'pinoy pag-ipon',
                'ph loan tips',
            ],
            'tiktok': [
                'utang pinoy',
                'pera sa pilipinas',
                'tip sa pera',
                'yaman pilipino',
                'kawayan pera',
                'bayanihan pera',
                'hiraya pera',
                'pinoy ambag',
                'galing pera',
                'swerte pera',
            ],
            'instagram': [
                'utangpinoy',
                'perapilipinas',
                'pinoypera',
                'hirayapera',
                'bayanihanpera',
                'galingpinoy',
                'yamanbayan',
                'pinoypuhunan',
                'phutang',
                'kitaofw',
            ]
        }
    },
    'taglish': {
        'name': 'Taglish (Mixed)',
        'platforms': {
            'youtube': [
                'personal loan sa Pinas',
                'how to get loan Philippines',
                'bad credit score sa Pinas',
                'magkano kinikita sa YouTube Philippines',
                'investment tips para sa Pinoy',
                'how to save money Filipino style',
                'credit card tips Philippines',
                'online lending Philippines legit',
                'SME loan Philippines requirements',
                'Pag-IBIG loan guide',
            ],
            'tiktok': [
                'ano best loan sa Pinas',
                'paano kumuha ng credit card',
                'tips para sa savings',
                'investment para sa Pinoy',
                'how to earn pera online',
                'bad credit score fix Philippines',
                'best bank para sa Pinoy',
                'how to get approved loan',
                'money tips for millennials Pinas',
                'business capital Philippines',
            ],
            'instagram': [
                'loaningsapilipinas',
                'pinoysavings',
                'peratipsph',
                'investsa',
                'pinoybusinessowner',
                'moneymovesph',
                'phfinancetips',
                'pinoyinvestor',
                'wealthbuildingph',
                'businesscapph',
            ]
        }
    }
}

# 搜索配置
SEARCH_CONFIG = {
    # 每个平台每天搜索的最大用户数
    'max_users_per_platform': 50,
    
    # 筛选条件
    'filters': {
        'min_followers': 10000,      # 最少粉丝数
        'max_followers': 5000000,   # 最多粉丝数
        'min_engagement_rate': 0.02, # 最低互动率
        'must_have_email': True,     # 必须有邮箱
    },
    
    # 私信配置
    'dm': {
        'youtube': {
            'max_per_day': 30,
            'delay_range': (5, 15),  # 发送间隔范围（秒）
        },
        'tiktok': {
            'max_per_day': 10,
            'delay_range': (10, 20),
        },
        'instagram': {
            'max_per_day': 20,
            'delay_range': (8, 18),
        }
    },
    
    # 邮件配置
    'email': {
        'max_per_day': 100,
        'delay_range': (2, 5),
    }
}

# 私信模板 - 多语言
DM_TEMPLATES = {
    'en': {
        'greeting': 'Hi {name}!',
        'intro': "I came across your content about {topic} and it's really impressive!",
        'pitch': "We're reaching out to Filipino content creators for an exciting collaboration opportunity in the {industry} space.",
        'cta': "Would you be interested in learning more? I'd love to share the details!",
        'closing': "Looking forward to hearing from you!\n\nBest regards,\n{your_name}",
    },
    'filipino': {
        'greeting': 'Kumusta {name}!',
        'intro': "Nakita ko ang content mo about {topic} at talagang nagustuhan ko!",
        'pitch': "Naghanap kami ng mga Pinoy content creators para sa exciting collaboration sa {industry}.",
        'cta': "Interesado ka ba? Gusto ko i-share ang details!",
        'closing': "Sana makita ko reply mo!\n\nMaraming salamat,\n{your_name}",
    },
    'taglish': {
        'greeting': 'Hi {name}!',
        'intro': "I really like your content about {topic}! Sobra helpful ng content mo.",
        'pitch': "We're looking for Filipino creators for an exciting {industry} collaboration opportunity.",
        'cta': "Would you be open to learning more? I'd love to share the details!",
        'closing': "Hope to hear from you soon!\n\nBest,\n{your_name}",
    }
}

def get_combined_keywords() -> dict:
    """获取所有语言组合的搜索关键词"""
    combined = {}
    for lang, data in SEARCH_KEYWORDS.items():
        combined[lang] = {
            'name': data['name'],
            'keywords': []
        }
        for platform, keywords in data['platforms'].items():
            combined[lang]['keywords'].extend(keywords)
    return combined

def get_platform_keywords(platform: str, language: str = None) -> list:
    """获取特定平台的关键词"""
    if language:
        return SEARCH_KEYWORDS.get(language, {}).get('platforms', {}).get(platform, [])
    
    keywords = []
    for lang_data in SEARCH_KEYWORDS.values():
        keywords.extend(lang_data['platforms'].get(platform, []))
    return keywords

def build_dm_message(language: str, variables: dict) -> str:
    """构建完整的私信消息"""
    template = DM_TEMPLATES.get(language, DM_TEMPLATES['en'])
    
    message = f"{template['greeting'].format(name=variables.get('name', 'there'))}\n\n"
    message += f"{template['intro'].format(topic=variables.get('topic', 'finance'))}\n\n"
    message += f"{template['pitch'].format(industry=variables.get('industry', 'financial services'))}\n\n"
    message += f"{template['cta']}\n\n"
    message += template['closing'].format(your_name=variables.get('your_name', 'Team'))
    
    return message


if __name__ == '__main__':
    # 测试
    print("=== 搜索关键词 ===")
    for lang, data in SEARCH_KEYWORDS.items():
        print(f"\n{data['name']} ({lang}):")
        for platform, keywords in data['platforms'].items():
            print(f"  {platform}: {len(keywords)} 个关键词")
    
    print("\n=== 私信模板示例 ===")
    msg = build_dm_message('taglish', {
        'name': 'Juan',
        'topic': 'personal finance',
        'industry': 'loan',
        'your_name': 'Maria'
    })
    print(msg)
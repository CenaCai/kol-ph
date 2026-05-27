import { useState } from 'react'
import { useApp } from '../context/AppContext'

export default function Settings() {
  const { config, setConfig } = useApp()
  
  // 表单状态
  const [formData, setFormData] = useState({
    // YouTube 凭据
    youtube_email: config?.youtube?.email || '',
    youtube_password: '',
    
    // TikTok 凭据
    tiktok_username: config?.tiktok?.username || '',
    tiktok_password: '',
    
    // Google Sheets
    spreadsheet_id: config?.google_sheets?.spreadsheet_id || '',
    credentials_path: config?.google_sheets?.credentials_path || '',
    
    // 邮件配置
    smtp_server: config?.email?.smtp_server || 'smtp.gmail.com',
    smtp_port: config?.email?.smtp_port || '587',
    sender_email: config?.email?.sender_email || '',
    sender_password: ''
  })

  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState(null)

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({ ...prev, [name]: value }))
  }

  const handleSave = async () => {
    setSaving(true)
    setMessage(null)
    
    try {
      const res = await fetch('/api/config', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      })
      
      if (res.ok) {
        setMessage({ type: 'success', text: '配置已保存' })
        setConfig(formData)
      } else {
        setMessage({ type: 'error', text: '保存失败' })
      }
    } catch (e) {
      setMessage({ type: 'error', text: '保存失败: ' + e.message })
    }
    
    setSaving(false)
  }

  const handleTestConnection = async (type) => {
    try {
      let res
      if (type === 'youtube') {
        res = await fetch('/api/browser/init', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ platform: 'youtube', headless: false })
        })
      } else if (type === 'sheets') {
        res = await fetch('/api/sheets/contacts')
      }
      
      const data = await res.json()
      if (res.ok) {
        alert(`${type} 连接成功`)
      } else {
        alert(`${type} 连接失败: ${data.detail || '未知错误'}`)
      }
    } catch (e) {
      alert(`${type} 连接失败`)
    }
  }

  return (
    <div>
      <h1 style={styles.title}>设置</h1>

      {message && (
        <div style={{
          ...styles.message,
          background: message.type === 'success' ? '#d1fae5' : '#fee2e2',
          color: message.type === 'success' ? '#059669' : '#dc2626'
        }}>
          {message.text}
        </div>
      )}

      <div style={styles.sections}>
        {/* YouTube 配置 */}
        <div style={styles.section}>
          <h2 style={styles.sectionTitle}>📺 YouTube 登录凭据</h2>
          <p style={styles.hint}>输入你要用于私信的 Google 账号</p>
          <div style={styles.formGrid}>
            <div style={styles.field}>
              <label style={styles.label}>邮箱</label>
              <input 
                type="email" 
                name="youtube_email"
                value={formData.youtube_email}
                onChange={handleChange}
                style={styles.input}
                placeholder="your_email@gmail.com"
              />
            </div>
            <div style={styles.field}>
              <label style={styles.label}>密码</label>
              <input 
                type="password" 
                name="youtube_password"
                value={formData.youtube_password}
                onChange={handleChange}
                style={styles.input}
                placeholder="留空则不修改"
              />
            </div>
          </div>
          <button 
            style={styles.testBtn}
            onClick={() => handleTestConnection('youtube')}
          >
            🔗 测试连接
          </button>
        </div>

        {/* TikTok 配置 */}
        <div style={styles.section}>
          <h2 style={styles.sectionTitle}>🎵 TikTok 登录凭据</h2>
          <div style={styles.formGrid}>
            <div style={styles.field}>
              <label style={styles.label}>用户名</label>
              <input 
                type="text" 
                name="tiktok_username"
                value={formData.tiktok_username}
                onChange={handleChange}
                style={styles.input}
              />
            </div>
            <div style={styles.field}>
              <label style={styles.label}>密码</label>
              <input 
                type="password" 
                name="tiktok_password"
                value={formData.tiktok_password}
                onChange={handleChange}
                style={styles.input}
                placeholder="留空则不修改"
              />
            </div>
          </div>
        </div>

        {/* Google Sheets 配置 */}
        <div style={styles.section}>
          <h2 style={styles.sectionTitle}>📑 Google Sheets 同步</h2>
          <p style={styles.hint}>
            在 Google Cloud Console 创建服务账号并下载 JSON 密钥
          </p>
          <div style={styles.formGrid}>
            <div style={styles.field}>
              <label style={styles.label}>Spreadsheet ID</label>
              <input 
                type="text" 
                name="spreadsheet_id"
                value={formData.spreadsheet_id}
                onChange={handleChange}
                style={styles.input}
                placeholder="从 Google Sheet URL 复制"
              />
            </div>
            <div style={styles.field}>
              <label style={styles.label}>服务账号密钥文件路径</label>
              <input 
                type="text" 
                name="credentials_path"
                value={formData.credentials_path}
                onChange={handleChange}
                style={styles.input}
                placeholder="./credentials.json"
              />
            </div>
          </div>
          <button 
            style={styles.testBtn}
            onClick={() => handleTestConnection('sheets')}
          >
            🔗 测试连接
          </button>
        </div>

        {/* 邮件配置 */}
        <div style={styles.section}>
          <h2 style={styles.sectionTitle}>📧 邮件发送配置</h2>
          <p style={styles.hint}>
            建议使用 Gmail 应用专用密码（App Password）
          </p>
          <div style={styles.formGrid}>
            <div style={styles.field}>
              <label style={styles.label}>SMTP 服务器</label>
              <input 
                type="text" 
                name="smtp_server"
                value={formData.smtp_server}
                onChange={handleChange}
                style={styles.input}
              />
            </div>
            <div style={styles.field}>
              <label style={styles.label}>SMTP 端口</label>
              <input 
                type="text" 
                name="smtp_port"
                value={formData.smtp_port}
                onChange={handleChange}
                style={styles.input}
              />
            </div>
            <div style={styles.field}>
              <label style={styles.label}>发件邮箱</label>
              <input 
                type="email" 
                name="sender_email"
                value={formData.sender_email}
                onChange={handleChange}
                style={styles.input}
              />
            </div>
            <div style={styles.field}>
              <label style={styles.label}>邮箱密码/应用专用密码</label>
              <input 
                type="password" 
                name="sender_password"
                value={formData.sender_password}
                onChange={handleChange}
                style={styles.input}
                placeholder="留空则不修改"
              />
            </div>
          </div>
        </div>

        {/* 保存按钮 */}
        <div style={styles.saveSection}>
          <button 
            style={styles.saveBtn}
            onClick={handleSave}
            disabled={saving}
          >
            {saving ? '保存中...' : '💾 保存所有配置'}
          </button>
        </div>
      </div>
    </div>
  )
}

const styles = {
  title: {
    fontSize: '24px',
    fontWeight: '600',
    marginBottom: '24px',
    color: '#1a1a2e'
  },
  message: {
    padding: '12px 16px',
    borderRadius: '8px',
    marginBottom: '20px',
    fontSize: '14px'
  },
  sections: {
    display: 'flex',
    flexDirection: 'column',
    gap: '24px'
  },
  section: {
    background: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
  },
  sectionTitle: {
    fontSize: '16px',
    fontWeight: '600',
    marginBottom: '8px',
    color: '#1a1a2e'
  },
  hint: {
    fontSize: '13px',
    color: '#666',
    marginBottom: '16px'
  },
  formGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
    gap: '16px'
  },
  field: {
    display: 'flex',
    flexDirection: 'column',
    gap: '6px'
  },
  label: {
    fontSize: '13px',
    fontWeight: '500',
    color: '#666'
  },
  input: {
    padding: '10px 12px',
    borderRadius: '8px',
    border: '1px solid #ddd',
    fontSize: '14px'
  },
  testBtn: {
    marginTop: '12px',
    padding: '8px 16px',
    borderRadius: '6px',
    border: '1px solid #4f46e5',
    background: 'transparent',
    color: '#4f46e5',
    fontSize: '13px',
    cursor: 'pointer'
  },
  saveSection: {
    textAlign: 'right'
  },
  saveBtn: {
    padding: '14px 28px',
    borderRadius: '8px',
    border: 'none',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: '#fff',
    fontSize: '15px',
    fontWeight: '600',
    cursor: 'pointer'
  }
}
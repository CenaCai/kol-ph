import { useState, useEffect } from 'react'
import { useApp } from '../context/AppContext'

const PRESET_TEMPLATES = {
  intro: {
    name: '初次联系',
    subject: '✨ 合作邀请 - {channel_name}',
    body: `Hi {name},

我是 {your_name}，来自 {your_company}。

我非常欣赏您关于 {topic} 的内容，您的频道给我留下了深刻印象。

我们正在寻找优质创作者进行合作，如果您感兴趣，请回复这封邮件，我很乐意详细说明合作方案。

期待您的回复！

Best regards,
{your_name}
{your_company}`
  },
  collab: {
    name: '商业合作',
    subject: '🤝 商业合作机会 - {channel_name}',
    body: `Hi {name},

您的内容在 {topic} 领域非常有影响力，我们希望与您合作。

合作形式包括：产品测评、品牌植入、直播带货等。

如果感兴趣，我可以发送详细的合作方案供您参考。

期待合作！

{your_name}
{your_company}`
  },
  sponsorship: {
    name: '赞助邀请',
    subject: '💰 赞助合作 - {channel_name}',
    body: `Hi {name},

我是 {your_name}，代表 {your_company}。

我们正在寻找优质创作者加入我们的赞助计划。待遇优厚，包括：

• 产品赞助
• 固定赞助费
• 长期合作机会

如果感兴趣，请回复邮件，我会发送详细资料。

Best,
{your_name}`
  }
}

export default function Campaigns() {
  const { contacts } = useApp()
  const [templates, setTemplates] = useState([PRESET_TEMPLATES.intro])
  const [selectedTemplate, setSelectedTemplate] = useState(null)
  const [sending, setSending] = useState(false)
  const [sendResult, setSendResult] = useState(null)

  // 编辑中的模板
  const [editSubject, setEditSubject] = useState('')
  const [editBody, setEditBody] = useState('')

  const selectTemplate = (template) => {
    setSelectedTemplate(template)
    setEditSubject(template.subject)
    setEditBody(template.body)
  }

  const saveTemplate = () => {
    if (selectedTemplate) {
      const updated = templates.map(t => 
        t.name === selectedTemplate.name 
          ? { ...t, subject: editSubject, body: editBody }
          : t
      )
      setTemplates(updated)
      alert('模板已保存')
    }
  }

  const addNewTemplate = () => {
    const name = prompt('输入模板名称:')
    if (name) {
      const newTemplate = {
        name,
        subject: '合作邀请 - {channel_name}',
        body: `Hi {name},\n\n我们希望与您合作...\n\nBest regards,\n{your_name}`
      }
      setTemplates([...templates, newTemplate])
      selectTemplate(newTemplate)
    }
  }

  const sendToAll = async () => {
    if (!editSubject || !editBody) {
      alert('请先填写邮件主题和内容')
      return
    }

    const hasEmail = contacts.filter(c => c.email)
    if (hasEmail.length === 0) {
      alert('暂无有邮箱的联系人')
      return
    }

    if (!confirm(`确定发送给 ${hasEmail.length} 位联系人？`)) {
      return
    }

    setSending(true)
    try {
      const res = await fetch('/api/email/send', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          recipients: hasEmail,
          template: {
            subject: editSubject,
            body_html: editBody.replace(/\n/g, '<br>')
          }
        })
      })
      const data = await res.json()
      setSendResult(data)
    } catch (e) {
      alert('发送失败')
    }
    setSending(false)
  }

  return (
    <div>
      <div style={styles.header}>
        <h1 style={styles.title}>邮件模板</h1>
        <button style={styles.addBtn} onClick={addNewTemplate}>+ 新建模板</button>
      </div>

      <div style={styles.container}>
        {/* 模板列表 */}
        <div style={styles.sidebar}>
          <h3 style={styles.sidebarTitle}>选择模板</h3>
          {templates.map((t, i) => (
            <button
              key={i}
              style={{
                ...styles.templateBtn,
                ...(selectedTemplate?.name === t.name ? styles.templateBtnActive : {})
              }}
              onClick={() => selectTemplate(t)}
            >
              <span style={styles.templateIcon}>✉️</span>
              <span>{t.name}</span>
            </button>
          ))}
        </div>

        {/* 编辑区域 */}
        <div style={styles.editor}>
          {selectedTemplate ? (
            <>
              <div style={styles.field}>
                <label style={styles.label}>邮件主题</label>
                <input 
                  type="text" 
                  value={editSubject} 
                  onChange={e => setEditSubject(e.target.value)}
                  style={styles.input}
                  placeholder="使用 {变量名} 可插入动态内容"
                />
                <div style={styles.hint}>
                  可用变量: {'{name}'}, {'{channel_name}'}, {'{your_name}'}, {'{your_company}'}
                </div>
              </div>

              <div style={styles.field}>
                <label style={styles.label}>邮件内容</label>
                <textarea 
                  value={editBody} 
                  onChange={e => setEditBody(e.target.value)}
                  style={styles.textarea}
                  rows={15}
                />
              </div>

              <div style={styles.actions}>
                <button style={styles.saveBtn} onClick={saveTemplate}>💾 保存模板</button>
                <button style={styles.sendBtn} onClick={sendToAll} disabled={sending}>
                  {sending ? '发送中...' : '📤 发送给所有联系人'}
                </button>
              </div>

              {sendResult && (
                <div style={styles.result}>
                  <h4>发送结果</h4>
                  <p>状态: {sendResult.status}</p>
                  <p>总数: {sendResult.total}</p>
                  <p>{sendResult.message}</p>
                </div>
              )}
            </>
          ) : (
            <div style={styles.empty}>
              <p>请从左侧选择一个模板进行编辑</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

const styles = {
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '24px'
  },
  title: {
    fontSize: '24px',
    fontWeight: '600',
    color: '#1a1a2e'
  },
  addBtn: {
    padding: '10px 20px',
    borderRadius: '8px',
    border: 'none',
    background: '#4f46e5',
    color: '#fff',
    fontSize: '14px',
    fontWeight: '500',
    cursor: 'pointer'
  },
  container: {
    display: 'flex',
    gap: '20px'
  },
  sidebar: {
    width: '220px',
    background: '#fff',
    borderRadius: '12px',
    padding: '20px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
  },
  sidebarTitle: {
    fontSize: '14px',
    color: '#666',
    marginBottom: '12px'
  },
  templateBtn: {
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
    width: '100%',
    padding: '12px',
    borderRadius: '8px',
    border: '1px solid #eee',
    background: '#fafafa',
    fontSize: '14px',
    cursor: 'pointer',
    marginBottom: '8px',
    textAlign: 'left'
  },
  templateBtnActive: {
    background: '#e0e7ff',
    borderColor: '#4f46e5',
    color: '#4f46e5'
  },
  templateIcon: {
    fontSize: '18px'
  },
  editor: {
    flex: 1,
    background: '#fff',
    borderRadius: '12px',
    padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
  },
  field: {
    marginBottom: '20px'
  },
  label: {
    display: 'block',
    fontSize: '14px',
    fontWeight: '600',
    color: '#1a1a2e',
    marginBottom: '8px'
  },
  input: {
    width: '100%',
    padding: '12px',
    borderRadius: '8px',
    border: '1px solid #ddd',
    fontSize: '14px'
  },
  hint: {
    fontSize: '12px',
    color: '#999',
    marginTop: '4px'
  },
  textarea: {
    width: '100%',
    padding: '12px',
    borderRadius: '8px',
    border: '1px solid #ddd',
    fontSize: '14px',
    fontFamily: 'monospace',
    resize: 'vertical'
  },
  actions: {
    display: 'flex',
    gap: '12px',
    marginTop: '20px'
  },
  saveBtn: {
    padding: '12px 20px',
    borderRadius: '8px',
    border: '1px solid #ddd',
    background: '#fff',
    fontSize: '14px',
    cursor: 'pointer'
  },
  sendBtn: {
    padding: '12px 20px',
    borderRadius: '8px',
    border: 'none',
    background: '#10b981',
    color: '#fff',
    fontSize: '14px',
    fontWeight: '500',
    cursor: 'pointer'
  },
  result: {
    marginTop: '20px',
    padding: '16px',
    borderRadius: '8px',
    background: '#f0fdf4',
    border: '1px solid #10b981'
  },
  empty: {
    textAlign: 'center',
    padding: '60px',
    color: '#999'
  }
}
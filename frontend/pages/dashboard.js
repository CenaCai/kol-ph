import { useState, useEffect } from 'react'
import { useApp } from '../context/AppContext'

export default function Dashboard() {
  const { refreshContacts, contacts } = useApp()
  const [stats, setStats] = useState({
    youtube: { sent: 0, remaining: 30 },
    tiktok: { sent: 0, remaining: 10 },
    email: { sent: 0, remaining: 100 }
  })
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    refreshContacts()
    fetchStats()
  }, [])

  const fetchStats = async () => {
    try {
      const res = await fetch('/api/stats')
      const data = await res.json()
      setStats(data)
    } catch (e) {
      console.error(e)
    }
  }

  const handleBrowserAction = async (action, platform) => {
    setLoading(true)
    try {
      const res = await fetch(`/api/browser/${action}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ platform })
      })
      const data = await res.json()
      alert(data.message || data.status)
    } catch (e) {
      alert('操作失败')
    }
    setLoading(false)
  }

  return (
    <div>
      <h1 style={styles.title}>仪表盘</h1>
      
      {/* 统计卡片 */}
      <div style={styles.statsGrid}>
        <StatCard 
          title="YouTube 私信" 
          icon="📺"
          sent={stats.youtube?.sent || 0}
          remaining={stats.youtube?.remaining || 30}
          color="#FF0000"
        />
        <StatCard 
          title="TikTok 私信" 
          icon="🎵"
          sent={stats.tiktok?.sent || 0}
          remaining={stats.tiktok?.remaining || 10}
          color="#00f2ea"
        />
        <StatCard 
          title="邮件发送" 
          icon="📧"
          sent={stats.email?.sent || 0}
          remaining={stats.email?.remaining || 100}
          color="#4285F4"
        />
        <StatCard 
          title="待联系 KOL" 
          icon="👥"
          sent={contacts.length}
          remaining={contacts.length}
          color="#10b981"
        />
      </div>

      {/* 快速操作 */}
      <div style={styles.section}>
        <h2 style={styles.sectionTitle}>快速操作</h2>
        <div style={styles.actionGrid}>
          <ActionButton 
            icon="🌐"
            label="初始化 YouTube 浏览器"
            onClick={() => handleBrowserAction('init', 'youtube')}
          />
          <ActionButton 
            icon="🎵"
            label="初始化 TikTok 浏览器"
            onClick={() => handleBrowserAction('init', 'tiktok')}
          />
          <ActionButton 
            icon="📧"
            label="同步 Google Sheets"
            onClick={refreshContacts}
          />
          <ActionButton 
            icon="🔄"
            label="刷新统计"
            onClick={fetchStats}
          />
        </div>
      </div>

      {/* 最近联系人 */}
      <div style={styles.section}>
        <h2 style={styles.sectionTitle}>最近联系人</h2>
        <div style={styles.contactsList}>
          {contacts.slice(0, 5).map((contact, i) => (
            <div key={i} style={styles.contactItem}>
              <span style={styles.platformIcon}>
                {contact.platform === 'youtube' ? '📺' : '🎵'}
              </span>
              <div style={styles.contactInfo}>
                <div style={styles.contactName}>{contact.display_name || contact.username}</div>
                <div style={styles.contactEmail}>{contact.email || '暂无邮箱'}</div>
              </div>
              <span style={styles.contactStatus}>{contact.status}</span>
            </div>
          ))}
          {contacts.length === 0 && (
            <div style={styles.empty}>暂无联系人，请先配置并运行提取器</div>
          )}
        </div>
      </div>
    </div>
  )
}

function StatCard({ title, icon, sent, remaining, color }) {
  return (
    <div style={styles.statCard}>
      <div style={styles.statHeader}>
        <span style={styles.statIcon}>{icon}</span>
        <span style={styles.statTitle}>{title}</span>
      </div>
      <div style={styles.statBody}>
        <div style={styles.statNumbers}>
          <span style={{ ...styles.statSent, color }}>{sent}</span>
          <span style={styles.statDivider}>/</span>
          <span style={styles.statRemaining}>{remaining}</span>
        </div>
        <div style={styles.statLabel}>今日已发送 / 剩余</div>
      </div>
      <div style={{ ...styles.progressBar, '--progress': `${(sent/remaining)*100}%`, '--color': color }} />
    </div>
  )
}

function ActionButton({ icon, label, onClick }) {
  return (
    <button style={styles.actionBtn} onClick={onClick}>
      <span style={styles.actionIcon}>{icon}</span>
      <span>{label}</span>
    </button>
  )
}

const styles = {
  title: {
    fontSize: '24px',
    fontWeight: '600',
    marginBottom: '24px',
    color: '#1a1a2e'
  },
  statsGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
    gap: '20px',
    marginBottom: '32px'
  },
  statCard: {
    background: '#fff',
    borderRadius: '12px',
    padding: '20px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
  },
  statHeader: {
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
    marginBottom: '16px'
  },
  statIcon: {
    fontSize: '24px'
  },
  statTitle: {
    fontSize: '14px',
    color: '#666',
    fontWeight: '500'
  },
  statBody: {
    marginBottom: '12px'
  },
  statNumbers: {
    display: 'flex',
    alignItems: 'baseline',
    gap: '4px'
  },
  statSent: {
    fontSize: '32px',
    fontWeight: '700'
  },
  statDivider: {
    fontSize: '20px',
    color: '#999'
  },
  statRemaining: {
    fontSize: '20px',
    color: '#999'
  },
  statLabel: {
    fontSize: '12px',
    color: '#999',
    marginTop: '4px'
  },
  progressBar: {
    height: '4px',
    background: '#eee',
    borderRadius: '2px',
    overflow: 'hidden'
  },
  section: {
    background: '#fff',
    borderRadius: '12px',
    padding: '20px',
    marginBottom: '20px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
  },
  sectionTitle: {
    fontSize: '16px',
    fontWeight: '600',
    marginBottom: '16px',
    color: '#1a1a2e'
  },
  actionGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
    gap: '12px'
  },
  actionBtn: {
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
    padding: '14px 18px',
    borderRadius: '8px',
    border: '1px solid #eee',
    background: '#fafafa',
    fontSize: '14px',
    cursor: 'pointer',
    transition: 'all 0.2s'
  },
  actionIcon: {
    fontSize: '20px'
  },
  contactsList: {
    display: 'flex',
    flexDirection: 'column',
    gap: '12px'
  },
  contactItem: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    padding: '12px',
    borderRadius: '8px',
    background: '#f8f9fa'
  },
  platformIcon: {
    fontSize: '24px'
  },
  contactInfo: {
    flex: 1
  },
  contactName: {
    fontWeight: '600',
    color: '#1a1a2e'
  },
  contactEmail: {
    fontSize: '13px',
    color: '#666'
  },
  contactStatus: {
    fontSize: '12px',
    padding: '4px 10px',
    borderRadius: '12px',
    background: '#e0e7ff',
    color: '#4f46e5'
  },
  empty: {
    padding: '40px',
    textAlign: 'center',
    color: '#999'
  }
}
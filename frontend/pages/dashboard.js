import { useState, useEffect } from 'react'
import { useApp } from '../context/AppContext'

export default function Dashboard() {
  const { refreshContacts, contacts } = useApp()
  const [stats, setStats] = useState({
    youtube: { sent: 0, remaining: 30 },
    tiktok: { sent: 0, remaining: 10 },
    instagram: { sent: 0, remaining: 20 },
    email: { sent: 0, remaining: 100 }
  })
  const [loading, setLoading] = useState(false)
  const [searchKeywords, setSearchKeywords] = useState({})
  const [selectedPlatform, setSelectedPlatform] = useState('youtube')
  const [selectedLanguage, setSelectedLanguage] = useState('taglish')

  useEffect(() => {
    refreshContacts()
    fetchStats()
    fetchKeywords()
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

  const fetchKeywords = async () => {
    try {
      const res = await fetch('/api/search/keywords')
      const data = await res.json()
      setSearchKeywords(data.keywords)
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

  const getCurrentKeywords = () => {
    const platformKeywords = searchKeywords[selectedLanguage]?.platforms?.[selectedPlatform] || []
    return platformKeywords.slice(0, 5)
  }

  return (
    <div>
      <h1 style={styles.title}>Dashboard</h1>
      
      {/* Stats Cards */}
      <div style={styles.statsGrid}>
        <StatCard 
          title="YouTube" 
          icon="📺"
          sent={stats.youtube?.sent || 0}
          remaining={stats.youtube?.remaining || 30}
          color="#FF0000"
        />
        <StatCard 
          title="TikTok" 
          icon="🎵"
          sent={stats.tiktok?.sent || 0}
          remaining={stats.tiktok?.remaining || 10}
          color="#00f2ea"
        />
        <StatCard 
          title="Instagram" 
          icon="📷"
          sent={stats.instagram?.sent || 0}
          remaining={stats.instagram?.remaining || 20}
          color="#E4405F"
        />
        <StatCard 
          title="Email" 
          icon="📧"
          sent={stats.email?.sent || 0}
          remaining={stats.email?.remaining || 100}
          color="#4285F4"
        />
      </div>

      {/* Search Configuration */}
      <div style={styles.section}>
        <h2 style={styles.sectionTitle}>🔍 Search Configuration</h2>
        <p style={styles.hint}>Market: Philippines | Niche: Finance/Loan</p>
        
        <div style={styles.configGrid}>
          <div style={styles.field}>
            <label style={styles.label}>Platform</label>
            <div style={styles.platformBtns}>
              {['youtube', 'tiktok', 'instagram'].map(p => (
                <button
                  key={p}
                  onClick={() => setSelectedPlatform(p)}
                  style={{
                    ...styles.platformBtn,
                    ...(selectedPlatform === p ? styles.platformBtnActive : {})
                  }}
                >
                  {p === 'youtube' ? '📺' : p === 'tiktok' ? '🎵' : '📷'}
                  {p.charAt(0).toUpperCase() + p.slice(1)}
                </button>
              ))}
            </div>
          </div>
          
          <div style={styles.field}>
            <label style={styles.label}>Language</label>
            <div style={styles.langBtns}>
              {[
                { id: 'en', name: 'English' },
                { id: 'filipino', name: 'Filipino' },
                { id: 'taglish', name: 'Taglish' }
              ].map(l => (
                <button
                  key={l.id}
                  onClick={() => setSelectedLanguage(l.id)}
                  style={{
                    ...styles.langBtn,
                    ...(selectedLanguage === l.id ? styles.langBtnActive : {})
                  }}
                >
                  {l.name}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div style={styles.keywordsBox}>
          <h4 style={styles.keywordsTitle}>Current Search Keywords:</h4>
          <div style={styles.keywordsList}>
            {getCurrentKeywords().map((kw, i) => (
              <span key={i} style={styles.keyword}>{kw}</span>
            ))}
          </div>
          <p style={styles.keywordsHint}>
            Full keywords: {searchKeywords[selectedLanguage]?.platforms?.[selectedPlatform]?.length || 0} terms
          </p>
        </div>
      </div>

      {/* Quick Actions */}
      <div style={styles.section}>
        <h2 style={styles.sectionTitle}>⚡ Quick Actions</h2>
        <div style={styles.actionGrid}>
          <ActionButton 
            icon="🌐"
            label="Initialize YouTube"
            onClick={() => handleBrowserAction('init', 'youtube')}
          />
          <ActionButton 
            icon="🎵"
            label="Initialize TikTok"
            onClick={() => handleBrowserAction('init', 'tiktok')}
          />
          <ActionButton 
            icon="📷"
            label="Initialize Instagram"
            onClick={() => handleBrowserAction('init', 'instagram')}
          />
          <ActionButton 
            icon="🔄"
            label="Refresh Stats"
            onClick={fetchStats}
          />
        </div>
      </div>

      {/* Recent Contacts */}
      <div style={styles.section}>
        <h2 style={styles.sectionTitle}>Recent Contacts</h2>
        <div style={styles.contactsList}>
          {contacts.slice(0, 5).map((contact, i) => (
            <div key={i} style={styles.contactItem}>
              <span style={styles.platformIcon}>
                {contact.platform === 'youtube' ? '📺' : contact.platform === 'tiktok' ? '🎵' : '📷'}
              </span>
              <div style={styles.contactInfo}>
                <div style={styles.contactName}>{contact.display_name || contact.username}</div>
                <div style={styles.contactEmail}>{contact.email || 'No email'}</div>
              </div>
              <span style={styles.contactStatus}>{contact.status}</span>
            </div>
          ))}
          {contacts.length === 0 && (
            <div style={styles.empty}>No contacts yet. Configure and run extractor first.</div>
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
        <div style={styles.statLabel}>Sent / Remaining today</div>
      </div>
      <div style={styles.progressBar} />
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
    gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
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
    borderRadius: '2px'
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
  hint: {
    fontSize: '13px',
    color: '#666',
    marginBottom: '16px'
  },
  configGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
    gap: '20px',
    marginBottom: '20px'
  },
  field: {
    display: 'flex',
    flexDirection: 'column',
    gap: '8px'
  },
  label: {
    fontSize: '13px',
    fontWeight: '500',
    color: '#666'
  },
  platformBtns: {
    display: 'flex',
    gap: '8px'
  },
  platformBtn: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    padding: '10px 14px',
    borderRadius: '8px',
    border: '1px solid #ddd',
    background: '#fafafa',
    fontSize: '13px',
    cursor: 'pointer'
  },
  platformBtnActive: {
    background: '#4f46e5',
    color: '#fff',
    borderColor: '#4f46e5'
  },
  langBtns: {
    display: 'flex',
    gap: '8px'
  },
  langBtn: {
    padding: '8px 16px',
    borderRadius: '20px',
    border: '1px solid #ddd',
    background: '#fff',
    fontSize: '13px',
    cursor: 'pointer'
  },
  langBtnActive: {
    background: '#10b981',
    color: '#fff',
    borderColor: '#10b981'
  },
  keywordsBox: {
    background: '#f8f9fa',
    borderRadius: '8px',
    padding: '16px'
  },
  keywordsTitle: {
    fontSize: '13px',
    fontWeight: '600',
    marginBottom: '12px',
    color: '#1a1a2e'
  },
  keywordsList: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: '8px'
  },
  keyword: {
    padding: '4px 12px',
    background: '#e0e7ff',
    color: '#4f46e5',
    borderRadius: '12px',
    fontSize: '12px'
  },
  keywordsHint: {
    fontSize: '11px',
    color: '#999',
    marginTop: '12px'
  },
  actionGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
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
    cursor: 'pointer'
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
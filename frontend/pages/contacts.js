import { useState, useEffect } from 'react'
import { useApp } from '../context/AppContext'

export default function Contacts() {
  const { contacts, refreshContacts } = useApp()
  const [filter, setFilter] = useState('all')
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    refreshContacts()
  }, [])

  const filteredContacts = contacts.filter(c => {
    const matchFilter = filter === 'all' || c.platform === filter
    const matchSearch = !search || 
      c.username.toLowerCase().includes(search.toLowerCase()) ||
      c.email?.toLowerCase().includes(search.toLowerCase())
    return matchFilter && matchSearch
  })

  const handleExport = async () => {
    try {
      const res = await fetch('/api/sheets/export')
      const data = await res.json()
      alert(`Exported to: ${data.filepath}`)
    } catch (e) {
      alert('Export failed')
    }
  }

  const handleRefresh = async () => {
    setLoading(true)
    await refreshContacts()
    setLoading(false)
  }

  const getPlatformIcon = (platform) => {
    switch(platform) {
      case 'youtube': return '📺'
      case 'tiktok': return '🎵'
      case 'instagram': return '📷'
      default: return '👤'
    }
  }

  return (
    <div>
      <div style={styles.header}>
        <h1 style={styles.title}>Contacts</h1>
        <div style={styles.actions}>
          <button style={styles.refreshBtn} onClick={handleRefresh} disabled={loading}>
            {loading ? 'Syncing...' : '🔄 Sync Sheets'}
          </button>
          <button style={styles.exportBtn} onClick={handleExport}>
            📥 Export CSV
          </button>
        </div>
      </div>

      {/* Filters */}
      <div style={styles.filters}>
        <input 
          type="text" 
          placeholder="🔍 Search username or email..."
          value={search}
          onChange={e => setSearch(e.target.value)}
          style={styles.searchInput}
        />
        <div style={styles.filterBtns}>
          {['all', 'youtube', 'tiktok', 'instagram'].map(f => (
            <button
              key={f}
              style={{
                ...styles.filterBtn,
                ...(filter === f ? styles.filterBtnActive : {})
              }}
              onClick={() => setFilter(f)}
            >
              {f === 'all' ? 'All' : 
                f === 'youtube' ? '📺 YouTube' : 
                f === 'tiktok' ? '🎵 TikTok' : 
                '📷 Instagram'}
            </button>
          ))}
        </div>
      </div>

      {/* Contacts Table */}
      <div style={styles.tableWrapper}>
        <table style={styles.table}>
          <thead>
            <tr>
              <th style={styles.th}>#</th>
              <th style={styles.th}>Platform</th>
              <th style={styles.th}>Username</th>
              <th style={styles.th}>Display Name</th>
              <th style={styles.th}>Email</th>
              <th style={styles.th}>Profile Link</th>
              <th style={styles.th}>Discovered</th>
              <th style={styles.th}>Status</th>
            </tr>
          </thead>
          <tbody>
            {filteredContacts.map((contact, i) => (
              <tr key={i} style={styles.tr}>
                <td style={styles.td}>{i + 1}</td>
                <td style={styles.td}>
                  <span style={styles.platformBadge}>
                    {getPlatformIcon(contact.platform)}
                  </span>
                </td>
                <td style={styles.td}>{contact.username}</td>
                <td style={styles.td}>{contact.display_name || '-'}</td>
                <td style={styles.td}>
                  {contact.email ? (
                    <a href={`mailto:${contact.email}`} style={styles.emailLink}>
                      {contact.email}
                    </a>
                  ) : (
                    <span style={styles.noEmail}>No email</span>
                  )}
                </td>
                <td style={styles.td}>
                  <a href={contact.url} target="_blank" rel="noopener noreferrer" style={styles.link}>
                    Visit →
                  </a>
                </td>
                <td style={styles.td}>{contact.discovered_at}</td>
                <td style={styles.td}>
                  <span style={{
                    ...styles.statusBadge,
                    background: contact.status === 'Pending' ? '#e0e7ff' : '#d1fae5',
                    color: contact.status === 'Pending' ? '#4f46e5' : '#059669'
                  }}>
                    {contact.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {filteredContacts.length === 0 && (
          <div style={styles.empty}>
            <p>No contacts found</p>
            <p style={{ fontSize: '13px', color: '#999' }}>
              Run the extractor or check Google Sheets configuration
            </p>
          </div>
        )}
      </div>

      {/* Stats */}
      <div style={styles.stats}>
        {filteredContacts.length} contacts
        {contacts.length > filteredContacts.length && ` (filtered from ${contacts.length} total)`}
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
  actions: {
    display: 'flex',
    gap: '12px'
  },
  refreshBtn: {
    padding: '10px 16px',
    borderRadius: '8px',
    border: '1px solid #ddd',
    background: '#fff',
    fontSize: '14px',
    cursor: 'pointer'
  },
  exportBtn: {
    padding: '10px 16px',
    borderRadius: '8px',
    border: 'none',
    background: '#4f46e5',
    color: '#fff',
    fontSize: '14px',
    cursor: 'pointer'
  },
  filters: {
    display: 'flex',
    gap: '16px',
    marginBottom: '20px',
    alignItems: 'center',
    flexWrap: 'wrap'
  },
  searchInput: {
    flex: 1,
    minWidth: '200px',
    maxWidth: '400px',
    padding: '10px 16px',
    borderRadius: '8px',
    border: '1px solid #ddd',
    fontSize: '14px'
  },
  filterBtns: {
    display: 'flex',
    gap: '8px'
  },
  filterBtn: {
    padding: '8px 16px',
    borderRadius: '20px',
    border: '1px solid #ddd',
    background: '#fff',
    fontSize: '13px',
    cursor: 'pointer'
  },
  filterBtnActive: {
    background: '#4f46e5',
    color: '#fff',
    borderColor: '#4f46e5'
  },
  tableWrapper: {
    background: '#fff',
    borderRadius: '12px',
    overflow: 'hidden',
    boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
  },
  table: {
    width: '100%',
    borderCollapse: 'collapse'
  },
  th: {
    padding: '12px 16px',
    textAlign: 'left',
    fontSize: '12px',
    fontWeight: '600',
    color: '#666',
    background: '#f8f9fa',
    borderBottom: '1px solid #eee'
  },
  tr: {
    borderBottom: '1px solid #f0f0f0'
  },
  td: {
    padding: '12px 16px',
    fontSize: '14px',
    color: '#1a1a2e'
  },
  platformBadge: {
    fontSize: '20px'
  },
  emailLink: {
    color: '#4f46e5',
    textDecoration: 'none'
  },
  noEmail: {
    color: '#999'
  },
  link: {
    color: '#4f46e5',
    textDecoration: 'none'
  },
  statusBadge: {
    padding: '4px 10px',
    borderRadius: '12px',
    fontSize: '12px'
  },
  empty: {
    padding: '60px',
    textAlign: 'center',
    color: '#666'
  },
  stats: {
    marginTop: '16px',
    fontSize: '13px',
    color: '#999'
  }
}
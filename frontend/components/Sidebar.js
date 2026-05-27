import styles from './Sidebar.module.css'

const menuItems = [
  { id: 'dashboard', label: '仪表盘', icon: '📊' },
  { id: 'campaigns', label: '邮件模板', icon: '✉️' },
  { id: 'contacts', label: '联系人', icon: '👥' },
  { id: 'settings', label: '设置', icon: '⚙️' }
]

export default function Sidebar({ currentPage, onNavigate }) {
  return (
    <aside style={styles.sidebar}>
      <div style={styles.logo}>
        <span style={styles.logoIcon}>🎯</span>
        <span style={styles.logoText}>KOL Outreach</span>
      </div>
      
      <nav style={styles.nav}>
        {menuItems.map(item => (
          <button
            key={item.id}
            onClick={() => onNavigate(item.id)}
            style={{
              ...styles.navItem,
              ...(currentPage === item.id ? styles.navItemActive : {})
            }}
          >
            <span style={styles.navIcon}>{item.icon}</span>
            <span>{item.label}</span>
          </button>
        ))}
      </nav>
      
      <div style={styles.footer}>
        <div style={styles.status}>
          <span style={styles.statusDot}></span>
          <span style={styles.statusText}>系统正常</span>
        </div>
      </div>
    </aside>
  )
}

const styles = {
  sidebar: {
    width: '240px',
    background: 'linear-gradient(180deg, #1a1a2e 0%, #16213e 100%)',
    color: '#fff',
    display: 'flex',
    flexDirection: 'column',
    padding: '20px 0'
  },
  logo: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    padding: '0 20px',
    marginBottom: '40px'
  },
  logoIcon: {
    fontSize: '28px'
  },
  logoText: {
    fontSize: '18px',
    fontWeight: '600'
  },
  nav: {
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
    gap: '8px',
    padding: '0 12px'
  },
  navItem: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    padding: '12px 16px',
    borderRadius: '8px',
    border: 'none',
    background: 'transparent',
    color: '#8892b0',
    fontSize: '15px',
    cursor: 'pointer',
    transition: 'all 0.2s'
  },
  navItemActive: {
    background: 'rgba(255, 255, 255, 0.1)',
    color: '#fff'
  },
  navIcon: {
    fontSize: '18px'
  },
  footer: {
    padding: '20px',
    borderTop: '1px solid rgba(255,255,255,0.1)'
  },
  status: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px'
  },
  statusDot: {
    width: '8px',
    height: '8px',
    borderRadius: '50%',
    background: '#10b981'
  },
  statusText: {
    fontSize: '13px',
    color: '#8892b0'
  }
}
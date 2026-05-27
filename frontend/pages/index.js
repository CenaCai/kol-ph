import DocumentMeta from 'next/head'
import { useState } from 'react'
import { AppProvider, useApp } from '../context/AppContext'
import Sidebar from '../components/Sidebar'
import Dashboard from './dashboard'
import Campaigns from './campaigns'
import Contacts from './contacts'
import Settings from './settings'

function AppContent() {
  const [currentPage, setCurrentPage] = useState('dashboard')
  
  const renderPage = () => {
    switch (currentPage) {
      case 'dashboard':
        return <Dashboard />
      case 'campaigns':
        return <Campaigns />
      case 'contacts':
        return <Contacts />
      case 'settings':
        return <Settings />
      default:
        return <Dashboard />
    }
  }

  return (
    <div style={styles.container}>
      <Sidebar currentPage={currentPage} onNavigate={setCurrentPage} />
      <main style={styles.main}>
        {renderPage()}
      </main>
    </div>
  )
}

export default function Home() {
  return (
    <>
      <DocumentMeta>
        <title>KOL Outreach Platform</title>
        <meta name="description" content="自动化KOL邀约工具" />
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
      </DocumentMeta>
      <AppProvider>
        <AppContent />
      </AppProvider>
      <style jsx global>{`
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: 'Inter', sans-serif; background: #f5f6fa; }
      `}</style>
    </>
  )
}

const styles = {
  container: {
    display: 'flex',
    minHeight: '100vh'
  },
  main: {
    flex: 1,
    padding: '24px',
    overflow: 'auto'
  }
}
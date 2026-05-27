import { createContext, useContext, useState, useEffect } from 'react'

const AppContext = createContext(null)

export function AppProvider({ children }) {
  const [config, setConfig] = useState({})
  const [contacts, setContacts] = useState([])
  const [loading, setLoading] = useState(false)

  // 加载配置
  useEffect(() => {
    fetch('/api/config')
      .then(res => res.json())
      .then(data => setConfig(data))
      .catch(console.error)
  }, [])

  // 获取联系人
  const refreshContacts = async () => {
    try {
      const res = await fetch('/api/sheets/contacts?email_required=true')
      const data = await res.json()
      setContacts(data.contacts || [])
    } catch (e) {
      console.error(e)
    }
  }

  const value = {
    config,
    setConfig,
    contacts,
    setContacts,
    refreshContacts,
    loading,
    setLoading
  }

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>
}

export function useApp() {
  const context = useContext(AppContext)
  if (!context) throw new Error('useApp must be used within AppProvider')
  return context
}
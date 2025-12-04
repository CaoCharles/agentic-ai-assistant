import { Outlet, NavLink } from 'react-router-dom'
import { MessageSquare, Bot, Calendar, Sparkles } from 'lucide-react'

const navItems = [
  { path: '/', icon: MessageSquare, label: 'Chat' },
  { path: '/agents', icon: Bot, label: 'Agents' },
  { path: '/scheduler', icon: Calendar, label: 'Scheduler' },
]

// Inline styles for dark theme
const styles = {
  container: {
    display: 'flex',
    height: '100vh',
    background: 'var(--bg-primary)',
  },
  sidebar: {
    width: '260px',
    background: 'var(--bg-secondary)',
    borderRight: '1px solid var(--border-color)',
    display: 'flex',
    flexDirection: 'column',
  },
  logo: {
    padding: '24px 20px',
    borderBottom: '1px solid var(--border-color)',
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
  },
  logoIcon: {
    width: '40px',
    height: '40px',
    background: 'linear-gradient(135deg, #6366f1 0%, #7c3aed 100%)',
    borderRadius: '12px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    boxShadow: '0 4px 12px rgba(99, 102, 241, 0.3)',
  },
  logoText: {
    fontSize: '18px',
    fontWeight: '600',
    background: 'linear-gradient(135deg, #fff 0%, #a0a0b0 100%)',
    WebkitBackgroundClip: 'text',
    WebkitTextFillColor: 'transparent',
  },
  nav: {
    flex: 1,
    padding: '16px 12px',
  },
  navList: {
    listStyle: 'none',
    display: 'flex',
    flexDirection: 'column',
    gap: '4px',
  },
  navLink: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    padding: '12px 16px',
    borderRadius: '10px',
    color: 'var(--text-secondary)',
    textDecoration: 'none',
    transition: 'all 0.2s ease',
    fontSize: '14px',
    fontWeight: '500',
  },
  navLinkActive: {
    background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(124, 58, 237, 0.15) 100%)',
    color: '#a5b4fc',
    boxShadow: 'inset 0 0 0 1px rgba(99, 102, 241, 0.3)',
  },
  navLinkHover: {
    background: 'var(--bg-hover)',
    color: 'var(--text-primary)',
  },
  footer: {
    padding: '16px 20px',
    borderTop: '1px solid var(--border-color)',
    textAlign: 'center',
  },
  footerText: {
    fontSize: '12px',
    color: 'var(--text-muted)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    gap: '6px',
  },
  main: {
    flex: 1,
    overflow: 'hidden',
    background: 'var(--bg-primary)',
  },
}

function NavItem({ path, icon: Icon, label }) {
  return (
    <li>
      <NavLink
        to={path}
        style={({ isActive }) => ({
          ...styles.navLink,
          ...(isActive ? styles.navLinkActive : {}),
        })}
        onMouseEnter={(e) => {
          if (!e.currentTarget.classList.contains('active')) {
            Object.assign(e.currentTarget.style, styles.navLinkHover)
          }
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.background = ''
          e.currentTarget.style.color = ''
        }}
      >
        <Icon size={20} />
        {label}
      </NavLink>
    </li>
  )
}

function Layout() {
  return (
    <div style={styles.container}>
      {/* Sidebar */}
      <aside style={styles.sidebar}>
        {/* Logo */}
        <div style={styles.logo}>
          <div style={styles.logoIcon}>
            <Sparkles size={22} color="white" />
          </div>
          <span style={styles.logoText}>AI Assistant</span>
        </div>

        {/* Navigation */}
        <nav style={styles.nav}>
          <ul style={styles.navList}>
            {navItems.map((item) => (
              <NavItem key={item.path} {...item} />
            ))}
          </ul>
        </nav>

        {/* Footer */}
        <div style={styles.footer}>
          <p style={styles.footerText}>
            <Sparkles size={14} />
            Powered by Claude AI
          </p>
        </div>
      </aside>

      {/* Main content */}
      <main style={styles.main}>
        <Outlet />
      </main>
    </div>
  )
}

export default Layout

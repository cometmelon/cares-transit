import { NavLink } from 'react-router-dom'
import { Home, Users, BarChart3, Bell, Settings, Bus } from 'lucide-react'

const navItems = [
    { to: '/', icon: Home, label: 'Dashboard' },
    { to: '/users', icon: Users, label: 'Users' },
    { to: '/analytics', icon: BarChart3, label: 'Analytics' },
    { to: '/alerts', icon: Bell, label: 'Alerts' },
    { to: '/settings', icon: Settings, label: 'Settings' },
]

export default function Sidebar() {
    return (
        <aside className="w-64 glass min-h-screen p-4 flex flex-col">
            {/* Logo */}
            <div className="flex items-center gap-3 px-4 py-6 mb-8">
                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-400 to-primary-600 flex items-center justify-center glow-sm">
                    <Bus className="w-6 h-6 text-white" />
                </div>
                <div>
                    <h1 className="text-lg font-bold text-white">CARES-Transit</h1>
                    <p className="text-xs text-primary-300">Smart Transit Aid</p>
                </div>
            </div>

            {/* Navigation */}
            <nav className="flex-1 space-y-2">
                {navItems.map(({ to, icon: Icon, label }) => (
                    <NavLink
                        key={to}
                        to={to}
                        className={({ isActive }) =>
                            `flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 ${isActive
                                ? 'bg-primary-500/20 text-primary-300 glow-sm'
                                : 'text-slate-400 hover:text-white hover:bg-slate-700/50'
                            }`
                        }
                    >
                        <Icon className="w-5 h-5" />
                        <span className="font-medium">{label}</span>
                    </NavLink>
                ))}
            </nav>

            {/* Status */}
            <div className="glass-light rounded-xl p-4 mt-4">
                <div className="flex items-center gap-2 mb-2">
                    <div className="status-dot active" />
                    <span className="text-sm text-white">System Online</span>
                </div>
                <p className="text-xs text-slate-400">Last sync: Just now</p>
            </div>
        </aside>
    )
}

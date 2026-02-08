import { Bell, Search } from 'lucide-react'

export default function Header() {
    return (
        <header className="glass-light px-6 py-4 flex items-center justify-between">
            {/* Search */}
            <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
                <input
                    type="text"
                    placeholder="Search users, devices..."
                    className="bg-slate-800/50 border border-slate-700 rounded-lg pl-10 pr-4 py-2 text-sm text-white placeholder-slate-400 focus:outline-none focus:border-primary-500 w-64 transition-colors"
                />
            </div>

            {/* Right section */}
            <div className="flex items-center gap-4">
                {/* Notifications */}
                <button className="relative p-2 rounded-lg hover:bg-slate-700/50 transition-colors">
                    <Bell className="w-5 h-5 text-slate-300" />
                    <span className="absolute top-1 right-1 w-2 h-2 bg-rose-500 rounded-full" />
                </button>

                {/* User */}
                <div className="flex items-center gap-3">
                    <div className="w-9 h-9 rounded-full bg-gradient-to-br from-primary-400 to-accent-emerald flex items-center justify-center">
                        <span className="text-sm font-semibold text-white">AD</span>
                    </div>
                    <div>
                        <p className="text-sm font-medium text-white">Admin</p>
                        <p className="text-xs text-slate-400">Operator</p>
                    </div>
                </div>
            </div>
        </header>
    )
}

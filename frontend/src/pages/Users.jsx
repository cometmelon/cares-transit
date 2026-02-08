import { useState } from 'react'
import { Plus, Search, Edit, Trash2 } from 'lucide-react'

const mockUsers = [
    { id: 'U-042', name: 'John Smith', phone: '+1-555-0142', hr_baseline: 72, spo2_baseline: 98, trips: 156 },
    { id: 'U-015', name: 'Maria Garcia', phone: '+1-555-0115', hr_baseline: 68, spo2_baseline: 97, trips: 284 },
    { id: 'U-028', name: 'David Chen', phone: '+1-555-0128', hr_baseline: 75, spo2_baseline: 98, trips: 92 },
    { id: 'U-033', name: 'Sarah Johnson', phone: '+1-555-0133', hr_baseline: 70, spo2_baseline: 99, trips: 203 },
]

export default function Users() {
    const [search, setSearch] = useState('')

    const filtered = mockUsers.filter(u =>
        u.name.toLowerCase().includes(search.toLowerCase()) ||
        u.id.toLowerCase().includes(search.toLowerCase())
    )

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-white">Users</h1>
                    <p className="text-slate-400">Manage registered passengers</p>
                </div>
                <button className="flex items-center gap-2 px-4 py-2 bg-primary-500 hover:bg-primary-600 text-white rounded-lg transition-colors">
                    <Plus className="w-4 h-4" />
                    Add User
                </button>
            </div>

            {/* Search */}
            <div className="relative max-w-md">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
                <input
                    type="text"
                    placeholder="Search users..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                    className="w-full bg-slate-800/50 border border-slate-700 rounded-lg pl-10 pr-4 py-2 text-white placeholder-slate-400 focus:outline-none focus:border-primary-500"
                />
            </div>

            {/* Users Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {filtered.map((user) => (
                    <div key={user.id} className="glass-light rounded-2xl p-6 hover:glow-sm transition-all">
                        <div className="flex items-start justify-between mb-4">
                            <div className="w-12 h-12 rounded-full bg-gradient-to-br from-primary-400 to-accent-emerald flex items-center justify-center">
                                <span className="text-lg font-bold text-white">{user.name.split(' ').map(n => n[0]).join('')}</span>
                            </div>
                            <div className="flex gap-2">
                                <button className="p-2 hover:bg-slate-700 rounded-lg transition-colors">
                                    <Edit className="w-4 h-4 text-slate-400" />
                                </button>
                                <button className="p-2 hover:bg-slate-700 rounded-lg transition-colors">
                                    <Trash2 className="w-4 h-4 text-slate-400" />
                                </button>
                            </div>
                        </div>
                        <h3 className="text-lg font-semibold text-white">{user.name}</h3>
                        <p className="text-sm text-slate-400 mb-4">{user.id} • {user.phone}</p>

                        <div className="grid grid-cols-3 gap-4 pt-4 border-t border-slate-700">
                            <div>
                                <p className="text-xs text-slate-400">HR Baseline</p>
                                <p className="text-sm font-medium text-white">{user.hr_baseline} bpm</p>
                            </div>
                            <div>
                                <p className="text-xs text-slate-400">SpO2 Base</p>
                                <p className="text-sm font-medium text-white">{user.spo2_baseline}%</p>
                            </div>
                            <div>
                                <p className="text-xs text-slate-400">Total Trips</p>
                                <p className="text-sm font-medium text-white">{user.trips}</p>
                            </div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    )
}

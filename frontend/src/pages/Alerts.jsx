import { useState } from 'react'
import { AlertTriangle, CheckCircle, Info, XCircle, Filter } from 'lucide-react'

const allAlerts = [
    { id: 1, type: 'error', title: 'Health Emergency', message: 'User U-028 SpO2 dropped to 89%. Emergency notified.', time: '8 min ago', user: 'U-028' },
    { id: 2, type: 'warning', title: 'Wrong Bus Alert', message: 'User U-042 attempted to board wrong bus. Redirected successfully.', time: '15 min ago', user: 'U-042' },
    { id: 3, type: 'success', title: 'Destination Reached', message: 'User U-015 safely arrived at Market Square.', time: '22 min ago', user: 'U-015' },
    { id: 4, type: 'info', title: 'Route Update', message: 'Route 42A diverted due to road work. Users notified.', time: '35 min ago', user: 'System' },
    { id: 5, type: 'warning', title: 'Missed Stop Warning', message: 'User U-033 missed notification. Manual alert sent.', time: '1 hour ago', user: 'U-033' },
    { id: 6, type: 'success', title: 'Successful Boarding', message: 'User U-056 boarded correct bus (Route 15B).', time: '1 hour ago', user: 'U-056' },
]

const alertStyles = {
    warning: { icon: AlertTriangle, bg: 'bg-amber-500/10', border: 'border-amber-500/30', text: 'text-amber-400', badge: 'bg-amber-500' },
    success: { icon: CheckCircle, bg: 'bg-emerald-500/10', border: 'border-emerald-500/30', text: 'text-emerald-400', badge: 'bg-emerald-500' },
    error: { icon: XCircle, bg: 'bg-rose-500/10', border: 'border-rose-500/30', text: 'text-rose-400', badge: 'bg-rose-500' },
    info: { icon: Info, bg: 'bg-primary-500/10', border: 'border-primary-500/30', text: 'text-primary-400', badge: 'bg-primary-500' },
}

export default function Alerts() {
    const [filter, setFilter] = useState('all')

    const filtered = filter === 'all' ? allAlerts : allAlerts.filter(a => a.type === filter)

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-white">Alerts</h1>
                    <p className="text-slate-400">System notifications and events</p>
                </div>
                <div className="flex items-center gap-2">
                    <Filter className="w-4 h-4 text-slate-400" />
                    <select
                        value={filter}
                        onChange={(e) => setFilter(e.target.value)}
                        className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-primary-500"
                    >
                        <option value="all">All Types</option>
                        <option value="error">Critical</option>
                        <option value="warning">Warnings</option>
                        <option value="success">Success</option>
                        <option value="info">Info</option>
                    </select>
                </div>
            </div>

            {/* Alert List */}
            <div className="space-y-4">
                {filtered.map((alert) => {
                    const style = alertStyles[alert.type]
                    const Icon = style.icon

                    return (
                        <div
                            key={alert.id}
                            className={`glass-light rounded-2xl p-6 ${style.bg} border ${style.border} hover:glow-sm transition-all`}
                        >
                            <div className="flex items-start gap-4">
                                <div className={`w-10 h-10 rounded-xl ${style.badge} flex items-center justify-center flex-shrink-0`}>
                                    <Icon className="w-5 h-5 text-white" />
                                </div>
                                <div className="flex-1">
                                    <div className="flex items-center gap-2 mb-1">
                                        <h3 className="font-semibold text-white">{alert.title}</h3>
                                        <span className="text-xs text-slate-400">• {alert.user}</span>
                                    </div>
                                    <p className="text-sm text-slate-300 mb-2">{alert.message}</p>
                                    <p className="text-xs text-slate-400">{alert.time}</p>
                                </div>
                            </div>
                        </div>
                    )
                })}
            </div>
        </div>
    )
}

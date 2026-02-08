import { AlertTriangle, CheckCircle, Info, XCircle } from 'lucide-react'

const mockAlerts = [
    { id: 1, type: 'warning', message: 'User U-042 approached wrong bus', time: '2 min ago' },
    { id: 2, type: 'success', message: 'User U-015 successfully boarded Route 42', time: '5 min ago' },
    { id: 3, type: 'error', message: 'Health alert: User U-028 SpO2 dropped to 92%', time: '8 min ago' },
    { id: 4, type: 'info', message: 'User U-033 destination approaching in 2 stops', time: '12 min ago' },
]

const alertStyles = {
    warning: { icon: AlertTriangle, bg: 'bg-amber-500/10', border: 'border-amber-500/30', text: 'text-amber-400' },
    success: { icon: CheckCircle, bg: 'bg-emerald-500/10', border: 'border-emerald-500/30', text: 'text-emerald-400' },
    error: { icon: XCircle, bg: 'bg-rose-500/10', border: 'border-rose-500/30', text: 'text-rose-400' },
    info: { icon: Info, bg: 'bg-primary-500/10', border: 'border-primary-500/30', text: 'text-primary-400' },
}

export default function AlertPanel({ alerts = mockAlerts }) {
    return (
        <div className="glass-light rounded-2xl p-6">
            <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold text-white">Recent Alerts</h3>
                <span className="text-xs text-slate-400">{alerts.length} alerts</span>
            </div>

            <div className="space-y-3">
                {alerts.map((alert) => {
                    const style = alertStyles[alert.type]
                    const Icon = style.icon

                    return (
                        <div
                            key={alert.id}
                            className={`flex items-start gap-3 p-3 rounded-xl ${style.bg} border ${style.border}`}
                        >
                            <Icon className={`w-5 h-5 ${style.text} flex-shrink-0 mt-0.5`} />
                            <div className="flex-1 min-w-0">
                                <p className="text-sm text-white">{alert.message}</p>
                                <p className="text-xs text-slate-400 mt-1">{alert.time}</p>
                            </div>
                        </div>
                    )
                })}
            </div>
        </div>
    )
}

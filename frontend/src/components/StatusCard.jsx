export default function StatusCard({ title, value, subtitle, icon: Icon, color = 'primary', trend }) {
    const colorClasses = {
        primary: 'from-primary-500 to-primary-600',
        emerald: 'from-emerald-500 to-emerald-600',
        amber: 'from-amber-500 to-amber-600',
        rose: 'from-rose-500 to-rose-600',
    }

    return (
        <div className="glass-light rounded-2xl p-6 hover:glow-sm transition-all duration-300">
            <div className="flex items-start justify-between">
                <div>
                    <p className="text-sm text-slate-400 mb-1">{title}</p>
                    <h3 className="text-3xl font-bold text-white mb-1">{value}</h3>
                    {subtitle && <p className="text-sm text-slate-400">{subtitle}</p>}
                    {trend && (
                        <p className={`text-sm mt-2 ${trend > 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                            {trend > 0 ? '↑' : '↓'} {Math.abs(trend)}% from last hour
                        </p>
                    )}
                </div>
                <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${colorClasses[color]} flex items-center justify-center`}>
                    <Icon className="w-6 h-6 text-white" />
                </div>
            </div>
        </div>
    )
}

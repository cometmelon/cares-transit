import { Users, Bus, Heart, AlertTriangle } from 'lucide-react'
import StatusCard from '../components/StatusCard'
import SensorChart from '../components/SensorChart'
import AlertPanel from '../components/AlertPanel'

export default function Dashboard() {
    return (
        <div className="space-y-6">
            {/* Header */}
            <div>
                <h1 className="text-2xl font-bold text-white">Dashboard</h1>
                <p className="text-slate-400">Real-time transit assistance monitoring</p>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <StatusCard
                    title="Active Users"
                    value="142"
                    subtitle="Currently assisted"
                    icon={Users}
                    color="primary"
                    trend={5.2}
                />
                <StatusCard
                    title="Buses Tracked"
                    value="48"
                    subtitle="In service now"
                    icon={Bus}
                    color="emerald"
                    trend={2.1}
                />
                <StatusCard
                    title="Health Monitors"
                    value="98.2%"
                    subtitle="Normal readings"
                    icon={Heart}
                    color="rose"
                    trend={-0.3}
                />
                <StatusCard
                    title="Alerts Today"
                    value="23"
                    subtitle="7 critical, 16 warnings"
                    icon={AlertTriangle}
                    color="amber"
                    trend={-12}
                />
            </div>

            {/* Charts Row */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <SensorChart title="Health Metrics Overview" />
                <AlertPanel />
            </div>

            {/* Active Sessions */}
            <div className="glass-light rounded-2xl p-6">
                <h3 className="text-lg font-semibold text-white mb-4">Active Transit Sessions</h3>
                <div className="overflow-x-auto">
                    <table className="w-full">
                        <thead>
                            <tr className="text-left text-sm text-slate-400 border-b border-slate-700">
                                <th className="pb-3 font-medium">User ID</th>
                                <th className="pb-3 font-medium">Route</th>
                                <th className="pb-3 font-medium">Status</th>
                                <th className="pb-3 font-medium">Heart Rate</th>
                                <th className="pb-3 font-medium">SpO2</th>
                                <th className="pb-3 font-medium">Next Stop</th>
                            </tr>
                        </thead>
                        <tbody className="text-sm">
                            {[
                                { id: 'U-042', route: '42A', status: 'On Bus', hr: 76, spo2: 97, stop: 'Central Station' },
                                { id: 'U-015', route: '15B', status: 'Boarding', hr: 82, spo2: 98, stop: 'Market Square' },
                                { id: 'U-028', route: '7C', status: 'Approaching', hr: 95, spo2: 94, stop: 'University (3 stops)' },
                                { id: 'U-033', route: '23A', status: 'On Bus', hr: 71, spo2: 99, stop: 'City Park' },
                            ].map((session) => (
                                <tr key={session.id} className="border-b border-slate-700/50 hover:bg-slate-700/30">
                                    <td className="py-4 text-white font-medium">{session.id}</td>
                                    <td className="py-4 text-slate-300">{session.route}</td>
                                    <td className="py-4">
                                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${session.status === 'On Bus' ? 'bg-emerald-500/20 text-emerald-400' :
                                                session.status === 'Boarding' ? 'bg-primary-500/20 text-primary-400' :
                                                    'bg-amber-500/20 text-amber-400'
                                            }`}>
                                            {session.status}
                                        </span>
                                    </td>
                                    <td className={`py-4 ${session.hr > 90 ? 'text-rose-400' : 'text-slate-300'}`}>{session.hr} bpm</td>
                                    <td className={`py-4 ${session.spo2 < 95 ? 'text-rose-400' : 'text-slate-300'}`}>{session.spo2}%</td>
                                    <td className="py-4 text-slate-300">{session.stop}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    )
}

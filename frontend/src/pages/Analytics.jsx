import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'

const performanceData = [
    { metric: 'Wrong-Bus Rate', ours: 2.1, baseline: 15.8 },
    { metric: 'Missed-Stop Rate', ours: 2.5, baseline: 12.3 },
    { metric: 'Health Sensitivity', ours: 97.2, baseline: 75.1 },
]

const boardingResults = [
    { name: 'Correct', value: 142, color: '#10b981' },
    { name: 'Corrected', value: 8, color: '#f59e0b' },
    { name: 'Wrong', value: 2, color: '#f43f5e' },
]

const dailyStats = [
    { day: 'Mon', trips: 245, alerts: 12 },
    { day: 'Tue', trips: 312, alerts: 8 },
    { day: 'Wed', trips: 287, alerts: 15 },
    { day: 'Thu', trips: 356, alerts: 6 },
    { day: 'Fri', trips: 402, alerts: 9 },
    { day: 'Sat', trips: 189, alerts: 4 },
    { day: 'Sun', trips: 156, alerts: 3 },
]

export default function Analytics() {
    return (
        <div className="space-y-6">
            <div>
                <h1 className="text-2xl font-bold text-white">Analytics</h1>
                <p className="text-slate-400">System performance metrics</p>
            </div>

            {/* Performance Comparison */}
            <div className="glass-light rounded-2xl p-6">
                <h3 className="text-lg font-semibold text-white mb-4">CAM-HAF vs Baseline Performance</h3>
                <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={performanceData} layout="vertical">
                            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                            <XAxis type="number" stroke="#94a3b8" />
                            <YAxis dataKey="metric" type="category" stroke="#94a3b8" width={120} />
                            <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }} />
                            <Bar dataKey="baseline" fill="#64748b" name="Baseline" />
                            <Bar dataKey="ours" fill="#0ea5e9" name="CARES-Transit" />
                        </BarChart>
                    </ResponsiveContainer>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Boarding Results Pie Chart */}
                <div className="glass-light rounded-2xl p-6">
                    <h3 className="text-lg font-semibold text-white mb-4">Today's Boarding Results</h3>
                    <div className="h-64 flex items-center justify-center">
                        <ResponsiveContainer width="100%" height="100%">
                            <PieChart>
                                <Pie
                                    data={boardingResults}
                                    cx="50%"
                                    cy="50%"
                                    innerRadius={60}
                                    outerRadius={80}
                                    paddingAngle={5}
                                    dataKey="value"
                                    label={({ name, value }) => `${name}: ${value}`}
                                >
                                    {boardingResults.map((entry, index) => (
                                        <Cell key={index} fill={entry.color} />
                                    ))}
                                </Pie>
                                <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }} />
                            </PieChart>
                        </ResponsiveContainer>
                    </div>
                </div>

                {/* Weekly Stats */}
                <div className="glass-light rounded-2xl p-6">
                    <h3 className="text-lg font-semibold text-white mb-4">Weekly Activity</h3>
                    <div className="h-64">
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={dailyStats}>
                                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                                <XAxis dataKey="day" stroke="#94a3b8" />
                                <YAxis stroke="#94a3b8" />
                                <Tooltip contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }} />
                                <Bar dataKey="trips" fill="#10b981" name="Trips" />
                                <Bar dataKey="alerts" fill="#f59e0b" name="Alerts" />
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                </div>
            </div>
        </div>
    )
}

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'

const mockData = [
    { time: '00:00', hr: 72, spo2: 98, risk: 0.12 },
    { time: '04:00', hr: 68, spo2: 97, risk: 0.15 },
    { time: '08:00', hr: 82, spo2: 96, risk: 0.22 },
    { time: '12:00', hr: 78, spo2: 98, risk: 0.18 },
    { time: '16:00', hr: 88, spo2: 95, risk: 0.35 },
    { time: '20:00', hr: 75, spo2: 97, risk: 0.20 },
]

export default function SensorChart({ title, data = mockData }) {
    return (
        <div className="glass-light rounded-2xl p-6">
            <h3 className="text-lg font-semibold text-white mb-4">{title}</h3>
            <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={data}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                        <XAxis dataKey="time" stroke="#94a3b8" fontSize={12} />
                        <YAxis stroke="#94a3b8" fontSize={12} />
                        <Tooltip
                            contentStyle={{
                                backgroundColor: '#1e293b',
                                border: '1px solid #334155',
                                borderRadius: '8px',
                                color: '#fff'
                            }}
                        />
                        <Legend />
                        <Line
                            type="monotone"
                            dataKey="hr"
                            stroke="#f43f5e"
                            strokeWidth={2}
                            dot={false}
                            name="Heart Rate"
                        />
                        <Line
                            type="monotone"
                            dataKey="spo2"
                            stroke="#10b981"
                            strokeWidth={2}
                            dot={false}
                            name="SpO2"
                        />
                    </LineChart>
                </ResponsiveContainer>
            </div>
        </div>
    )
}

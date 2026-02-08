import { useState } from 'react'
import { Save } from 'lucide-react'

export default function Settings() {
    const [settings, setSettings] = useState({
        mqtt_host: 'localhost',
        mqtt_port: 1883,
        alert_threshold_hr_high: 100,
        alert_threshold_hr_low: 50,
        alert_threshold_spo2: 94,
        stop_warning_distance: 500,
        audio_enabled: true,
        vibration_enabled: true,
    })

    const handleChange = (key, value) => {
        setSettings(prev => ({ ...prev, [key]: value }))
    }

    return (
        <div className="space-y-6 max-w-2xl">
            <div>
                <h1 className="text-2xl font-bold text-white">Settings</h1>
                <p className="text-slate-400">Configure system parameters</p>
            </div>

            {/* MQTT Settings */}
            <div className="glass-light rounded-2xl p-6">
                <h3 className="text-lg font-semibold text-white mb-4">MQTT Configuration</h3>
                <div className="grid grid-cols-2 gap-4">
                    <div>
                        <label className="text-sm text-slate-400 mb-1 block">Broker Host</label>
                        <input
                            type="text"
                            value={settings.mqtt_host}
                            onChange={(e) => handleChange('mqtt_host', e.target.value)}
                            className="w-full bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-primary-500"
                        />
                    </div>
                    <div>
                        <label className="text-sm text-slate-400 mb-1 block">Port</label>
                        <input
                            type="number"
                            value={settings.mqtt_port}
                            onChange={(e) => handleChange('mqtt_port', parseInt(e.target.value))}
                            className="w-full bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-primary-500"
                        />
                    </div>
                </div>
            </div>

            {/* Health Thresholds */}
            <div className="glass-light rounded-2xl p-6">
                <h3 className="text-lg font-semibold text-white mb-4">Health Alert Thresholds</h3>
                <div className="grid grid-cols-3 gap-4">
                    <div>
                        <label className="text-sm text-slate-400 mb-1 block">HR High (bpm)</label>
                        <input
                            type="number"
                            value={settings.alert_threshold_hr_high}
                            onChange={(e) => handleChange('alert_threshold_hr_high', parseInt(e.target.value))}
                            className="w-full bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-primary-500"
                        />
                    </div>
                    <div>
                        <label className="text-sm text-slate-400 mb-1 block">HR Low (bpm)</label>
                        <input
                            type="number"
                            value={settings.alert_threshold_hr_low}
                            onChange={(e) => handleChange('alert_threshold_hr_low', parseInt(e.target.value))}
                            className="w-full bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-primary-500"
                        />
                    </div>
                    <div>
                        <label className="text-sm text-slate-400 mb-1 block">SpO2 Min (%)</label>
                        <input
                            type="number"
                            value={settings.alert_threshold_spo2}
                            onChange={(e) => handleChange('alert_threshold_spo2', parseInt(e.target.value))}
                            className="w-full bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-primary-500"
                        />
                    </div>
                </div>
            </div>

            {/* Feedback Settings */}
            <div className="glass-light rounded-2xl p-6">
                <h3 className="text-lg font-semibold text-white mb-4">User Feedback</h3>
                <div className="space-y-4">
                    <label className="flex items-center gap-3 cursor-pointer">
                        <input
                            type="checkbox"
                            checked={settings.audio_enabled}
                            onChange={(e) => handleChange('audio_enabled', e.target.checked)}
                            className="w-5 h-5 rounded border-slate-600 bg-slate-800 text-primary-500 focus:ring-primary-500"
                        />
                        <span className="text-white">Enable audio alerts</span>
                    </label>
                    <label className="flex items-center gap-3 cursor-pointer">
                        <input
                            type="checkbox"
                            checked={settings.vibration_enabled}
                            onChange={(e) => handleChange('vibration_enabled', e.target.checked)}
                            className="w-5 h-5 rounded border-slate-600 bg-slate-800 text-primary-500 focus:ring-primary-500"
                        />
                        <span className="text-white">Enable haptic feedback</span>
                    </label>
                </div>
            </div>

            <button className="flex items-center gap-2 px-6 py-3 bg-primary-500 hover:bg-primary-600 text-white rounded-lg transition-colors font-medium">
                <Save className="w-4 h-4" />
                Save Settings
            </button>
        </div>
    )
}

import React, { useState } from 'react';
import {
  Settings,
  User,
  Shield,
  Bell,
  Palette,
  Save,
  CheckCircle2,
} from 'lucide-react';
import { useAuthStore } from '../store';

export const SettingsPage: React.FC = () => {
  const { user } = useAuthStore();
  const [saved, setSaved] = useState(false);
  const [emailNotifications, setEmailNotifications] = useState(true);
  const [expiryAlerts, setExpiryAlerts] = useState(true);
  const [rotationAlerts, setRotationAlerts] = useState(true);
  const [weeklyDigest, setWeeklyDigest] = useState(false);

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h2 className="text-xl font-bold text-white">Settings</h2>
        <p className="text-sm text-gray-500 mt-1">
          Manage your account and preferences
        </p>
      </div>

      {/* Profile */}
      <div className="card">
        <h3 className="text-sm font-medium text-gray-300 mb-4 flex items-center gap-2">
          <User size={16} />
          Profile
        </h3>
        <div className="space-y-4">
          <div className="flex items-center gap-4">
            <div className="w-16 h-16 bg-primary-600/20 rounded-full flex items-center justify-center">
              <span className="text-2xl font-bold text-primary-400">
                {user?.full_name?.charAt(0) || user?.email?.charAt(0) || 'U'}
              </span>
            </div>
            <div>
              <p className="text-white font-medium">{user?.full_name || 'User'}</p>
              <p className="text-sm text-gray-500">{user?.email}</p>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">Full Name</label>
              <input
                type="text"
                defaultValue={user?.full_name || ''}
                className="input-field"
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">Email</label>
              <input
                type="email"
                defaultValue={user?.email || ''}
                className="input-field"
              />
            </div>
          </div>
        </div>
      </div>

      {/* Security */}
      <div className="card">
        <h3 className="text-sm font-medium text-gray-300 mb-4 flex items-center gap-2">
          <Shield size={16} />
          Security
        </h3>
        <div className="space-y-4">
          <div>
            <label className="block text-sm text-gray-400 mb-1">
              Current Password
            </label>
            <input type="password" className="input-field" placeholder="••••••••" />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">
                New Password
              </label>
              <input
                type="password"
                className="input-field"
                placeholder="••••••••"
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">
                Confirm Password
              </label>
              <input
                type="password"
                className="input-field"
                placeholder="••••••••"
              />
            </div>
          </div>
        </div>
      </div>

      {/* Notifications */}
      <div className="card">
        <h3 className="text-sm font-medium text-gray-300 mb-4 flex items-center gap-2">
          <Bell size={16} />
          Notifications
        </h3>
        <div className="space-y-3">
          <ToggleSetting
            label="Email Notifications"
            description="Receive email alerts for important events"
            checked={emailNotifications}
            onChange={setEmailNotifications}
          />
          <ToggleSetting
            label="Secret Expiry Alerts"
            description="Get notified before secrets expire"
            checked={expiryAlerts}
            onChange={setExpiryAlerts}
          />
          <ToggleSetting
            label="Rotation Reminders"
            description="Remind when secrets need rotation"
            checked={rotationAlerts}
            onChange={setRotationAlerts}
          />
          <ToggleSetting
            label="Weekly Digest"
            description="Summary of vault activity every week"
            checked={weeklyDigest}
            onChange={setWeeklyDigest}
          />
        </div>
      </div>

      {/* Appearance */}
      <div className="card">
        <h3 className="text-sm font-medium text-gray-300 mb-4 flex items-center gap-2">
          <Palette size={16} />
          Appearance
        </h3>
        <div className="flex items-center gap-4">
          <div className="w-20 h-12 bg-gray-900 rounded-lg border border-gray-700 flex items-center justify-center">
            <span className="text-xs text-gray-500">Dark</span>
          </div>
          <div className="w-20 h-12 bg-white rounded-lg border border-gray-300 flex items-center justify-center opacity-30">
            <span className="text-xs text-gray-900">Light</span>
          </div>
        </div>
      </div>

      {/* Save */}
      <div className="flex justify-end">
        <button onClick={handleSave} className="btn-primary flex items-center gap-2">
          {saved ? (
            <>
              <CheckCircle2 size={16} />
              Saved!
            </>
          ) : (
            <>
              <Save size={16} />
              Save Changes
            </>
          )}
        </button>
      </div>
    </div>
  );
};

const ToggleSetting: React.FC<{
  label: string;
  description: string;
  checked: boolean;
  onChange: (v: boolean) => void;
}> = ({ label, description, checked, onChange }) => (
  <div className="flex items-center justify-between py-2">
    <div>
      <p className="text-sm text-gray-300">{label}</p>
      <p className="text-xs text-gray-600">{description}</p>
    </div>
    <button
      onClick={() => onChange(!checked)}
      className={`relative w-10 h-5 rounded-full transition-colors ${
        checked ? 'bg-primary-600' : 'bg-gray-700'
      }`}
    >
      <span
        className={`absolute top-0.5 left-0.5 w-4 h-4 bg-white rounded-full transition-transform ${
          checked ? 'translate-x-5' : ''
        }`}
      />
    </button>
  </div>
);

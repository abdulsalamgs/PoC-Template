import { useCallback, useEffect, useState } from 'react';
import { apiFetch } from '../api/client.js';
import CreateUserForm from '../components/CreateUserForm.jsx';
import { useAuth } from '../context/AuthContext.jsx';

export default function DashboardPage() {
  const { user, logout } = useAuth();
  const [users, setUsers] = useState([]);

  const loadUsers = useCallback(async () => {
    if (!user?.is_admin) return;
    try {
      const list = await apiFetch('/admin/users');
      setUsers(list);
    } catch {
      // silently ignore
    }
  }, [user]);

  useEffect(() => {
    loadUsers();
  }, [loadUsers]);

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="mx-auto max-w-3xl space-y-8">
        {/* Header */}
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold text-gray-800">Dashboard</h1>
          <button
            onClick={logout}
            className="rounded bg-gray-200 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-300"
          >
            Logout
          </button>
        </div>

        {/* User info card */}
        <div className="rounded-lg bg-white p-6 shadow">
          <h2 className="mb-4 text-lg font-semibold text-gray-700">Your Profile</h2>
          <dl className="space-y-2 text-sm">
            <div className="flex gap-2">
              <dt className="font-medium text-gray-600">Email:</dt>
              <dd>{user?.email}</dd>
            </div>
            <div className="flex gap-2">
              <dt className="font-medium text-gray-600">Full Name:</dt>
              <dd>{user?.full_name || '—'}</dd>
            </div>
            <div className="flex gap-2">
              <dt className="font-medium text-gray-600">Admin:</dt>
              <dd>{user?.is_admin ? 'Yes' : 'No'}</dd>
            </div>
            <div className="flex gap-2">
              <dt className="font-medium text-gray-600">Password Set:</dt>
              <dd>{user?.password_set ? 'Yes' : 'No'}</dd>
            </div>
            <div className="flex gap-2">
              <dt className="font-medium text-gray-600">Created:</dt>
              <dd>{user?.created_at ? new Date(user.created_at).toLocaleString() : '—'}</dd>
            </div>
          </dl>
        </div>

        {/* Admin section */}
        {user?.is_admin && (
          <>
            <div className="rounded-lg bg-white p-6 shadow">
              <h2 className="mb-4 text-lg font-semibold text-gray-700">Create User</h2>
              <CreateUserForm onCreated={loadUsers} />
            </div>

            <div className="rounded-lg bg-white p-6 shadow">
              <h2 className="mb-4 text-lg font-semibold text-gray-700">All Users</h2>
              {users.length === 0 ? (
                <p className="text-sm text-gray-500">No users found.</p>
              ) : (
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b text-left text-gray-600">
                      <th className="pb-2 pr-4">ID</th>
                      <th className="pb-2 pr-4">Email</th>
                      <th className="pb-2 pr-4">Name</th>
                      <th className="pb-2 pr-4">Admin</th>
                      <th className="pb-2">PW Set</th>
                    </tr>
                  </thead>
                  <tbody>
                    {users.map((u) => (
                      <tr key={u.id} className="border-b last:border-0">
                        <td className="py-2 pr-4">{u.id}</td>
                        <td className="py-2 pr-4">{u.email}</td>
                        <td className="py-2 pr-4">{u.full_name || '—'}</td>
                        <td className="py-2 pr-4">{u.is_admin ? 'Yes' : 'No'}</td>
                        <td className="py-2">{u.password_set ? 'Yes' : 'No'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}

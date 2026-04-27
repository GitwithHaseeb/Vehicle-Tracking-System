import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { fetchUnresolvedAlerts, resolveAlert } from "../services/api";
import { useAuthStore } from "../store/useAuthStore";
import { useTrackingStore } from "../store/useTrackingStore";

export const AlertsPage = () => {
  const queryClient = useQueryClient();
  const liveAlerts = useTrackingStore((s) => s.alerts);
  const myVehicles = useAuthStore((s) => s.vehicles);
  const myVehicleIds = new Set(myVehicles.map((item) => item.id));

  const unresolvedQuery = useQuery({
    queryKey: ["alerts-unresolved"],
    queryFn: fetchUnresolvedAlerts
  });

  const resolveMutation = useMutation({
    mutationFn: resolveAlert,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["alerts-unresolved"] });
    }
  });

  const alerts = [...liveAlerts, ...(unresolvedQuery.data ?? [])]
    .filter((alert) => myVehicleIds.has(alert.vehicle_id))
    .filter((alert, index, arr) => arr.findIndex((a) => a.id === alert.id) === index);

  return (
    <div className="space-y-4">
      <h2 className="text-xl font-semibold">Alerts</h2>
      <div className="space-y-2">
        {alerts.map((alert) => (
          <div key={alert.id} className="flex items-center justify-between rounded-lg border p-3 dark:border-slate-700">
            <div>
              <p className="font-semibold">{alert.type}</p>
              <p className="text-sm">{alert.message}</p>
              <p className="text-xs text-slate-500">{new Date(alert.timestamp).toLocaleString()}</p>
            </div>
            <button
              onClick={() => resolveMutation.mutate(alert.id)}
              disabled={alert.resolved}
              className="rounded bg-blue-600 px-3 py-2 text-sm text-white disabled:bg-slate-400"
            >
              {alert.resolved ? "Resolved" : "Resolve"}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

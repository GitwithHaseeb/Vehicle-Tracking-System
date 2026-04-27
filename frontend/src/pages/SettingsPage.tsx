import { useMutation, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { fetchNotificationSettings, updateNotificationSettings, updateVehicle } from "../services/api";
import { useAuthStore } from "../store/useAuthStore";

export const SettingsPage = () => {
  const vehicles = useAuthStore((s) => s.vehicles);
  const addVehicle = useAuthStore((s) => s.addVehicle);

  const notificationsQuery = useQuery({
    queryKey: ["notification-settings"],
    queryFn: fetchNotificationSettings
  });

  const [selectedVehicleId, setSelectedVehicleId] = useState<number | null>(vehicles[0]?.id ?? null);
  const selectedVehicle = vehicles.find((vehicle) => vehicle.id === selectedVehicleId) ?? null;
  const [speedLimit, setSpeedLimit] = useState<number>(selectedVehicle?.speed_limit_kmh ?? 150);
  const [geoLat, setGeoLat] = useState<string>(selectedVehicle?.geofence_center_lat?.toString() ?? "");
  const [geoLon, setGeoLon] = useState<string>(selectedVehicle?.geofence_center_lon?.toString() ?? "");
  const [geoRadius, setGeoRadius] = useState<string>(selectedVehicle?.geofence_radius_km?.toString() ?? "");
  const [notifMessage, setNotifMessage] = useState<string>("");
  const [carMessage, setCarMessage] = useState<string>("");

  const notifMutation = useMutation({
    mutationFn: updateNotificationSettings,
    onSuccess: () => setNotifMessage("Notification settings saved successfully."),
    onError: () => setNotifMessage("Failed to save notification settings.")
  });
  const vehicleMutation = useMutation({
    mutationFn: (payload: {
      vehicleId: number;
      speed_limit_kmh: number;
      geofence_center_lat: number | null;
      geofence_center_lon: number | null;
      geofence_radius_km: number | null;
    }) =>
      updateVehicle(payload.vehicleId, {
        speed_limit_kmh: payload.speed_limit_kmh,
        geofence_center_lat: payload.geofence_center_lat,
        geofence_center_lon: payload.geofence_center_lon,
        geofence_radius_km: payload.geofence_radius_km
      }),
    onSuccess: (vehicle) => {
      addVehicle(vehicle);
      setCarMessage("Car settings saved successfully.");
    },
    onError: () => setCarMessage("Failed to save car settings.")
  });

  return (
    <div className="space-y-6">
      <h2 className="text-xl font-semibold">Settings</h2>

      <div className="rounded-lg border p-4 dark:border-slate-700">
        <h3 className="mb-3 font-semibold">Notification Toggles</h3>
        <div className="space-y-2">
          {notificationsQuery.data && (
            <>
              <label className="flex items-center gap-2">
                <input type="checkbox" defaultChecked={notificationsQuery.data.notify_email} id="notify_email" />
                Email Alerts
              </label>
              <label className="flex items-center gap-2">
                <input type="checkbox" defaultChecked={notificationsQuery.data.notify_sms} id="notify_sms" />
                SMS Alerts
              </label>
              <label className="flex items-center gap-2">
                <input type="checkbox" defaultChecked={notificationsQuery.data.notify_push} id="notify_push" />
                Push Alerts
              </label>
            </>
          )}
          <button
            className="mt-2 rounded bg-blue-600 px-3 py-2 text-sm text-white"
            onClick={() =>
              notifMutation.mutate({
                notify_email: (document.getElementById("notify_email") as HTMLInputElement)?.checked ?? false,
                notify_sms: (document.getElementById("notify_sms") as HTMLInputElement)?.checked ?? false,
                notify_push: (document.getElementById("notify_push") as HTMLInputElement)?.checked ?? false
              })
            }
          >
            Save Notification Settings
          </button>
          {notifMessage && <p className="text-sm text-slate-600 dark:text-slate-300">{notifMessage}</p>}
        </div>
      </div>

      <div className="rounded-lg border p-4 dark:border-slate-700">
        <h3 className="mb-3 font-semibold">Per-Car Speed Limit + Geofence</h3>
        <select
          className="mb-3 w-full rounded border p-2 text-slate-900"
          value={selectedVehicleId ?? ""}
          onChange={(e) => {
            const id = Number(e.target.value);
            setSelectedVehicleId(id);
            const v = vehicles.find((item) => item.id === id);
            setSpeedLimit(v?.speed_limit_kmh ?? 150);
            setGeoLat(v?.geofence_center_lat?.toString() ?? "");
            setGeoLon(v?.geofence_center_lon?.toString() ?? "");
            setGeoRadius(v?.geofence_radius_km?.toString() ?? "");
          }}
        >
          {vehicles.map((vehicle) => (
            <option key={vehicle.id} value={vehicle.id}>
              {vehicle.vehicle_name} ({vehicle.plate})
            </option>
          ))}
        </select>
        <div className="grid gap-2 md:grid-cols-2">
          <input
            className="rounded border p-2 text-slate-900"
            type="number"
            value={speedLimit}
            onChange={(e) => setSpeedLimit(Number(e.target.value))}
            placeholder="Speed limit (km/h)"
          />
          <input className="rounded border p-2 text-slate-900" value={geoLat} onChange={(e) => setGeoLat(e.target.value)} placeholder="Geofence center latitude" />
          <input className="rounded border p-2 text-slate-900" value={geoLon} onChange={(e) => setGeoLon(e.target.value)} placeholder="Geofence center longitude" />
          <input className="rounded border p-2 text-slate-900" value={geoRadius} onChange={(e) => setGeoRadius(e.target.value)} placeholder="Geofence radius (km)" />
        </div>
        <p className="mt-2 text-xs text-slate-500">
          Geofence active tab hogi jab latitude, longitude aur radius tino fields filled hongi.
        </p>
        <button
          className="mt-3 rounded bg-emerald-600 px-3 py-2 text-sm text-white"
          disabled={!selectedVehicle || vehicleMutation.isPending}
          onClick={() => {
            if (!selectedVehicle) return;
            vehicleMutation.mutate({
              vehicleId: selectedVehicle.id,
              speed_limit_kmh: speedLimit,
              geofence_center_lat: geoLat ? Number(geoLat) : null,
              geofence_center_lon: geoLon ? Number(geoLon) : null,
              geofence_radius_km: geoRadius ? Number(geoRadius) : null
            });
          }}
        >
          Save Car Settings
        </button>
        {carMessage && <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">{carMessage}</p>}
      </div>
    </div>
  );
};

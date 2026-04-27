import { useMemo, useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { MapContainer, Marker, Popup, TileLayer } from "react-leaflet";
import { createVehicle, fetchTrips } from "../services/api";
import { useAuthStore } from "../store/useAuthStore";
import { useTrackingStore } from "../store/useTrackingStore";

const cityCoordinates: Record<string, [number, number]> = {
  lahore: [31.5204, 74.3587],
  islamabad: [33.6844, 73.0479],
  karachi: [24.8607, 67.0011],
  rawalpindi: [33.5651, 73.0169],
  faisalabad: [31.4504, 73.135],
  gujranwala: [32.1877, 74.1945],
  multan: [30.1575, 71.5249],
  peshawar: [34.0151, 71.5249],
  sialkot: [32.4945, 74.5229],
  attock: [33.7681, 72.36]
};

export const LiveTrackingPage = () => {
  const myVehicles = useAuthStore((s) => s.vehicles);
  const addVehicleToStore = useAuthStore((s) => s.addVehicle);
  const user = useAuthStore((s) => s.user);
  const [showAddCar, setShowAddCar] = useState(false);
  const [carForm, setCarForm] = useState({
    plate: "",
    vehicle_name: "",
    color: "",
    type: "",
    speed_limit_kmh: "150",
    geofence_center_lat: "",
    geofence_center_lon: "",
    geofence_radius_km: ""
  });
  const vehiclesMap = useTrackingStore((s) => s.vehicles);
  const ownedVehicleIds = useMemo(() => new Set(myVehicles.map((v) => v.id)), [myVehicles]);
  const vehicles = useMemo(
    () => Object.values(vehiclesMap).filter((vehicle) => ownedVehicleIds.has(vehicle.vehicle_id)),
    [ownedVehicleIds, vehiclesMap]
  );
  const tripsQuery = useQuery({ queryKey: ["my-live-trips"], queryFn: () => fetchTrips() });
  const totalKm = (tripsQuery.data ?? []).reduce((sum, trip) => sum + trip.distance_km, 0);
  const totalFuel = (tripsQuery.data ?? []).reduce((sum, trip) => sum + trip.fuel_used_liters, 0);
  const fuelAverage = totalKm > 0 ? (totalKm / Math.max(totalFuel, 0.1)).toFixed(2) : "0.00";
  const mapCenter = cityCoordinates[user?.city.toLowerCase() ?? ""] ?? [31.5204, 74.3587];
  const mapZoom = user?.city?.toLowerCase() === "lahore" ? 12 : 10;
  const addCarMutation = useMutation({
    mutationFn: createVehicle,
    onSuccess: (vehicle) => {
      addVehicleToStore(vehicle);
      setCarForm({
        plate: "",
        vehicle_name: "",
        color: "",
        type: "",
        speed_limit_kmh: "150",
        geofence_center_lat: "",
        geofence_center_lon: "",
        geofence_radius_km: ""
      });
      setShowAddCar(false);
    }
  });

  return (
    <div className="grid gap-4 lg:grid-cols-[1fr_320px]">
      <div className="h-[70vh] overflow-hidden rounded-xl border border-slate-200 dark:border-slate-700">
        <MapContainer center={mapCenter as [number, number]} zoom={mapZoom} className="h-full w-full">
          <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
          {vehicles.map((v) => (
            <Marker key={v.vehicle_id} position={[v.lat, v.lon]}>
              <Popup>
                <div className="space-y-1 text-sm">
                  <p className="font-semibold">{v.plate}</p>
                  <p>Driver: {v.driver_name}</p>
                  <p>Speed: {v.speed.toFixed(1)} km/h</p>
                  <p>Status: {v.speed > 4 ? "moving" : "idle"}</p>
                </div>
              </Popup>
            </Marker>
          ))}
        </MapContainer>
      </div>
      <div className="space-y-3">
        <div className="rounded-lg border border-slate-200 p-3 dark:border-slate-700">
          <button
            className="w-full rounded bg-blue-600 px-3 py-2 text-sm font-semibold text-white"
            onClick={() => setShowAddCar((prev) => !prev)}
          >
            {showAddCar ? "Cancel" : "Add Car"}
          </button>
          {showAddCar && (
            <form
              className="mt-3 space-y-2"
              onSubmit={(event) => {
                event.preventDefault();
                if (!user) return;
                addCarMutation.mutate({
                  plate: carForm.plate.toUpperCase(),
                  vehicle_name: carForm.vehicle_name,
                  color: carForm.color,
                  type: carForm.type || carForm.vehicle_name,
                  speed_limit_kmh: Number(carForm.speed_limit_kmh) || 150,
                  geofence_center_lat: carForm.geofence_center_lat ? Number(carForm.geofence_center_lat) : undefined,
                  geofence_center_lon: carForm.geofence_center_lon ? Number(carForm.geofence_center_lon) : undefined,
                  geofence_radius_km: carForm.geofence_radius_km ? Number(carForm.geofence_radius_km) : undefined,
                  driver_name: user.full_name,
                  status: "active"
                });
              }}
            >
              <input
                className="w-full rounded border p-2 text-slate-900"
                placeholder="Car number"
                value={carForm.plate}
                onChange={(e) => setCarForm((prev) => ({ ...prev, plate: e.target.value }))}
                required
              />
              <input
                className="w-full rounded border p-2 text-slate-900"
                placeholder="Vehicle name"
                value={carForm.vehicle_name}
                onChange={(e) => setCarForm((prev) => ({ ...prev, vehicle_name: e.target.value }))}
                required
              />
              <input
                className="w-full rounded border p-2 text-slate-900"
                placeholder="Color"
                value={carForm.color}
                onChange={(e) => setCarForm((prev) => ({ ...prev, color: e.target.value }))}
                required
              />
              <input
                className="w-full rounded border p-2 text-slate-900"
                placeholder="Type (optional)"
                value={carForm.type}
                onChange={(e) => setCarForm((prev) => ({ ...prev, type: e.target.value }))}
              />
              <input
                className="w-full rounded border p-2 text-slate-900"
                placeholder="Speed limit (km/h)"
                value={carForm.speed_limit_kmh}
                onChange={(e) => setCarForm((prev) => ({ ...prev, speed_limit_kmh: e.target.value }))}
              />
              <input
                className="w-full rounded border p-2 text-slate-900"
                placeholder="Geofence center lat (optional)"
                value={carForm.geofence_center_lat}
                onChange={(e) => setCarForm((prev) => ({ ...prev, geofence_center_lat: e.target.value }))}
              />
              <input
                className="w-full rounded border p-2 text-slate-900"
                placeholder="Geofence center lon (optional)"
                value={carForm.geofence_center_lon}
                onChange={(e) => setCarForm((prev) => ({ ...prev, geofence_center_lon: e.target.value }))}
              />
              <input
                className="w-full rounded border p-2 text-slate-900"
                placeholder="Geofence radius km (optional)"
                value={carForm.geofence_radius_km}
                onChange={(e) => setCarForm((prev) => ({ ...prev, geofence_radius_km: e.target.value }))}
              />
              <button
                type="submit"
                className="w-full rounded bg-emerald-600 px-3 py-2 text-sm font-semibold text-white"
                disabled={addCarMutation.isPending}
              >
                {addCarMutation.isPending ? "Saving..." : "Save Car"}
              </button>
            </form>
          )}
        </div>
        {myVehicles[0] && (
          <div className="rounded-lg border border-slate-200 p-3 dark:border-slate-700">
            <p className="font-semibold">{myVehicles[0].vehicle_name}</p>
            <p className="text-sm">Number: {myVehicles[0].plate}</p>
            <p className="text-sm">Color: {myVehicles[0].color}</p>
            <p className="text-sm">City: {user?.city}</p>
            <p className="text-sm">Country: {user?.country}</p>
            <p className="text-sm">Total Distance: {totalKm.toFixed(1)} km</p>
            <p className="text-sm">Fuel Average: {fuelAverage} km/L</p>
            <p className="text-sm">Current Speed Limit View: 90 km/h</p>
          </div>
        )}
        <h2 className="text-lg font-semibold">My Cars</h2>
        {vehicles.length === 0 && (
          <div className="rounded-lg border border-slate-200 p-3 text-sm text-slate-600 dark:border-slate-700 dark:text-slate-300">
            Waiting for your vehicle live update...
          </div>
        )}
        {vehicles.map((v) => (
          <div key={v.vehicle_id} className="rounded-lg border border-slate-200 p-3 dark:border-slate-700">
            <p className="font-semibold">{v.plate}</p>
            <p className="text-sm">{v.driver_name}</p>
            <p className="text-sm">Speed: {v.speed.toFixed(1)} km/h</p>
            <p className="text-sm">Updated: {new Date(v.timestamp).toLocaleTimeString()}</p>
          </div>
        ))}
      </div>
    </div>
  );
};

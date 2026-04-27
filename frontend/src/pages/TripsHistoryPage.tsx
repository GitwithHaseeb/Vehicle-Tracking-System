import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchTrips } from "../services/api";
import { useAuthStore } from "../store/useAuthStore";

export const TripsHistoryPage = () => {
  const myVehicles = useAuthStore((s) => s.vehicles);
  const [vehicleId, setVehicleId] = useState<string>("");
  const [startDate, setStartDate] = useState<string>("");
  const [endDate, setEndDate] = useState<string>("");

  const query = useQuery({
    queryKey: ["trips", vehicleId, startDate, endDate],
    queryFn: () =>
      fetchTrips({
        vehicle_id: vehicleId ? Number(vehicleId) : undefined,
        start_date: startDate ? new Date(startDate).toISOString() : undefined,
        end_date: endDate ? new Date(endDate).toISOString() : undefined
      })
  });

  const getVehicleLabel = (id: number) => {
    const vehicle = myVehicles.find((item) => item.id === id);
    if (!vehicle) return `ID ${id}`;
    return `${vehicle.vehicle_name} (${vehicle.plate})`;
  };

  return (
    <div className="space-y-4">
      <h2 className="text-xl font-semibold">Trips History</h2>
      <div className="grid gap-2 md:grid-cols-4">
        <input className="rounded-lg border p-2 text-slate-900" placeholder="Vehicle ID" value={vehicleId} onChange={(e) => setVehicleId(e.target.value)} />
        <input className="rounded-lg border p-2 text-slate-900" type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
        <input className="rounded-lg border p-2 text-slate-900" type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
      </div>
      <div className="overflow-auto rounded-lg border border-slate-200 dark:border-slate-700">
        <table className="min-w-full text-sm">
          <thead className="bg-slate-100 dark:bg-slate-700">
            <tr>
              <th className="p-2 text-left">Trip ID</th>
              <th className="p-2 text-left">Vehicle</th>
              <th className="p-2 text-left">Start</th>
              <th className="p-2 text-left">End</th>
              <th className="p-2 text-left">Distance (km)</th>
              <th className="p-2 text-left">Fuel (L)</th>
            </tr>
          </thead>
          <tbody>
            {query.data?.map((trip) => (
              <tr key={trip.id} className="border-t border-slate-200 dark:border-slate-700">
                <td className="p-2">{trip.id}</td>
                <td className="p-2">{getVehicleLabel(trip.vehicle_id)}</td>
                <td className="p-2">{new Date(trip.start_time).toLocaleString()}</td>
                <td className="p-2">{new Date(trip.end_time).toLocaleString()}</td>
                <td className="p-2">{trip.distance_km.toFixed(1)}</td>
                <td className="p-2">{trip.fuel_used_liters.toFixed(1)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

import { create } from "zustand";
import type { Alert, WsVehicleState } from "../types";

type ConnectionState = "connected" | "connecting" | "disconnected";

type TrackingState = {
  connectionStatus: ConnectionState;
  vehicles: Record<number, WsVehicleState>;
  alerts: Alert[];
  setConnectionStatus: (status: ConnectionState) => void;
  setSnapshot: (items: WsVehicleState[]) => void;
  upsertVehicle: (vehicle: WsVehicleState) => void;
  setAlerts: (alerts: Alert[]) => void;
  addAlert: (alert: Alert) => void;
  markAlertResolved: (id: number) => void;
  reset: () => void;
};

export const useTrackingStore = create<TrackingState>((set) => ({
  connectionStatus: "disconnected",
  vehicles: {},
  alerts: [],
  setConnectionStatus: (status) => set({ connectionStatus: status }),
  setSnapshot: (items) =>
    set({
      vehicles: items.reduce<Record<number, WsVehicleState>>((acc, item) => {
        acc[item.vehicle_id] = item;
        return acc;
      }, {})
    }),
  upsertVehicle: (vehicle) =>
    set((state) => ({
      vehicles: {
        ...state.vehicles,
        [vehicle.vehicle_id]: vehicle
      }
    })),
  setAlerts: (alerts) => set({ alerts }),
  addAlert: (alert) => set((state) => ({ alerts: [alert, ...state.alerts] })),
  markAlertResolved: (id) =>
    set((state) => ({
      alerts: state.alerts.map((alert) => (alert.id === id ? { ...alert, resolved: true } : alert))
    })),
  reset: () => set({ connectionStatus: "disconnected", vehicles: {}, alerts: [] })
}));

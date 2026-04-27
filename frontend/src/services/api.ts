import axios from "axios";
import { getStoredToken } from "../store/useAuthStore";
import type { Alert, AuthResponse, Trip, Vehicle } from "../types";

const baseURL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export const api = axios.create({
  baseURL: `${baseURL}/api`,
  timeout: 10000
});

api.interceptors.request.use((config) => {
  const token = getStoredToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const signup = async (payload: {
  full_name: string;
  username: string;
  email: string;
  password: string;
  car_number: string;
  vehicle_name: string;
  color: string;
  city: string;
  country: string;
  house_no: string;
  block: string;
  area: string;
}): Promise<AuthResponse> => {
  const { data } = await api.post<AuthResponse>("/auth/signup", payload);
  return data;
};

export const login = async (payload: { email: string; password: string }): Promise<AuthResponse> => {
  const { data } = await api.post<AuthResponse>("/auth/login", payload);
  return data;
};

export const fetchMe = async (): Promise<AuthResponse> => {
  const { data } = await api.get<AuthResponse>("/auth/me");
  return data;
};

export const fetchVehicles = async (): Promise<Vehicle[]> => {
  const { data } = await api.get<Vehicle[]>("/vehicles");
  return data;
};

export const createVehicle = async (payload: {
  plate: string;
  vehicle_name: string;
  color: string;
  driver_name: string;
  type: string;
  speed_limit_kmh: number;
  geofence_center_lat?: number;
  geofence_center_lon?: number;
  geofence_radius_km?: number;
  status: "active" | "inactive";
}): Promise<Vehicle> => {
  const { data } = await api.post<Vehicle>("/vehicles", payload);
  return data;
};

export const updateVehicle = async (
  vehicleId: number,
  payload: {
    speed_limit_kmh?: number;
    geofence_center_lat?: number | null;
    geofence_center_lon?: number | null;
    geofence_radius_km?: number | null;
  }
): Promise<Vehicle> => {
  const { data } = await api.put<Vehicle>(`/vehicles/${vehicleId}`, payload);
  return data;
};

export const fetchTrips = async (params?: {
  vehicle_id?: number;
  start_date?: string;
  end_date?: string;
}): Promise<Trip[]> => {
  const { data } = await api.get<Trip[]>("/trips", { params });
  return data;
};

export const fetchUnresolvedAlerts = async (): Promise<Alert[]> => {
  const { data } = await api.get<Alert[]>("/alerts/unresolved");
  return data;
};

export const resolveAlert = async (alertId: number): Promise<void> => {
  await api.patch(`/alerts/${alertId}/resolve`);
};

export const fetchOverview = async (): Promise<{
  vehicles_online: number;
  average_speed: number;
  active_alerts: number;
}> => {
  const { data } = await api.get("/analytics/overview");
  return data;
};

export const fetchCharts = async (): Promise<{
  fuel_consumption: Array<{ vehicle: string; fuel: number }>;
  distance_per_day: Array<{ date: string; distance: number }>;
  driver_behavior: Array<{ name: string; value: number }>;
}> => {
  const { data } = await api.get("/analytics/charts");
  return data;
};

export const downloadMonthlyPdfReport = async (): Promise<Blob> => {
  const response = await api.get("/analytics/report/monthly.pdf", { responseType: "blob" });
  return response.data as Blob;
};

export const fetchNotificationSettings = async (): Promise<{
  notify_email: boolean;
  notify_sms: boolean;
  notify_push: boolean;
}> => {
  const { data } = await api.get("/settings/notifications");
  return data;
};

export const updateNotificationSettings = async (payload: {
  notify_email: boolean;
  notify_sms: boolean;
  notify_push: boolean;
}) => {
  const { data } = await api.patch("/settings/notifications", payload);
  return data;
};

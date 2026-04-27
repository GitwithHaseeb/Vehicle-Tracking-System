export type Vehicle = {
  id: number;
  plate: string;
  vehicle_name: string;
  color: string;
  driver_name: string;
  type: string;
  speed_limit_kmh: number;
  geofence_center_lat?: number | null;
  geofence_center_lon?: number | null;
  geofence_radius_km?: number | null;
  owner_id: number;
  status: "active" | "inactive";
  created_at: string;
  current_lat?: number | null;
  current_lon?: number | null;
  current_speed?: number | null;
  last_update?: string | null;
};

export type User = {
  id: number;
  full_name: string;
  username: string;
  email: string;
  city: string;
  country: string;
  house_no: string;
  block: string;
  area: string;
  notify_email: boolean;
  notify_sms: boolean;
  notify_push: boolean;
  created_at: string;
};

export type AuthResponse = {
  access_token: string;
  token_type: "bearer";
  user: User;
  vehicles: Vehicle[];
};

export type Trip = {
  id: number;
  vehicle_id: number;
  start_lat: number;
  start_lon: number;
  end_lat: number;
  end_lon: number;
  start_time: string;
  end_time: string;
  distance_km: number;
  fuel_used_liters: number;
};

export type Alert = {
  id: number;
  vehicle_id: number;
  type: string;
  message: string;
  timestamp: string;
  resolved: boolean;
};

export type WsVehicleState = {
  vehicle_id: number;
  plate: string;
  driver_name: string;
  type: string;
  status: string;
  lat: number;
  lon: number;
  speed: number;
  heading: number;
  timestamp: string;
};

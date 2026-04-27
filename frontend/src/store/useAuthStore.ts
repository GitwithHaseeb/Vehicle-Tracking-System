import { create } from "zustand";
import type { User, Vehicle } from "../types";

const TOKEN_KEY = "vehicle-tracking-token";

type AuthState = {
  token: string | null;
  user: User | null;
  vehicles: Vehicle[];
  setSession: (token: string, user: User, vehicles: Vehicle[]) => void;
  addVehicle: (vehicle: Vehicle) => void;
  logout: () => void;
};

export const useAuthStore = create<AuthState>((set) => ({
  token: localStorage.getItem(TOKEN_KEY),
  user: null,
  vehicles: [],
  setSession: (token, user, vehicles) => {
    localStorage.setItem(TOKEN_KEY, token);
    set({ token, user, vehicles });
  },
  addVehicle: (vehicle) =>
    set((state) => ({
      vehicles: [...state.vehicles.filter((item) => item.id !== vehicle.id), vehicle]
    })),
  logout: () => {
    localStorage.removeItem(TOKEN_KEY);
    set({ token: null, user: null, vehicles: [] });
  }
}));

export const getStoredToken = () => localStorage.getItem(TOKEN_KEY);

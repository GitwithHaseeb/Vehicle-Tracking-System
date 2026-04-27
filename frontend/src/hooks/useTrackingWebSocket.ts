import { useEffect } from "react";
import { useAuthStore } from "../store/useAuthStore";
import { useTrackingStore } from "../store/useTrackingStore";
import type { Alert, WsVehicleState } from "../types";

type IncomingMessage =
  | { type: "snapshot"; data: WsVehicleState[] }
  | { type: "location_update"; data: WsVehicleState }
  | { type: "alert"; data: { id: number; vehicle_id: number; alert_type: string; message: string; timestamp: string; resolved: boolean } }
  | { type: "resolved_alert"; data: { id: number } }
  | { type: "heartbeat"; data: { timestamp: string } };

const wsUrl = import.meta.env.VITE_WS_URL ?? "ws://localhost:8000/ws/tracking";

export const useTrackingWebSocket = () => {
  const token = useAuthStore((s) => s.token);
  const ownedVehicles = useAuthStore((s) => s.vehicles);
  const setConnectionStatus = useTrackingStore((s) => s.setConnectionStatus);
  const setSnapshot = useTrackingStore((s) => s.setSnapshot);
  const upsertVehicle = useTrackingStore((s) => s.upsertVehicle);
  const addAlert = useTrackingStore((s) => s.addAlert);
  const markAlertResolved = useTrackingStore((s) => s.markAlertResolved);

  useEffect(() => {
    if (!token) {
      setConnectionStatus("disconnected");
      return;
    }
    const vehicleIds = new Set(ownedVehicles.map((item) => item.id));
    let socket: WebSocket | null = null;
    let reconnectTimer: number | undefined;

    const connect = () => {
      setConnectionStatus("connecting");
      socket = new WebSocket(wsUrl);

      socket.onopen = () => {
        setConnectionStatus("connected");
        socket?.send("subscribe");
      };

      socket.onmessage = (event) => {
        const msg = JSON.parse(event.data) as IncomingMessage;
        if (msg.type === "snapshot") {
          setSnapshot(msg.data.filter((item) => vehicleIds.has(item.vehicle_id)));
        } else if (msg.type === "location_update") {
          if (!vehicleIds.has(msg.data.vehicle_id)) return;
          upsertVehicle(msg.data);
        } else if (msg.type === "alert") {
          if (!vehicleIds.has(msg.data.vehicle_id)) return;
          const incoming: Alert = {
            id: msg.data.id,
            vehicle_id: msg.data.vehicle_id,
            type: msg.data.alert_type,
            message: msg.data.message,
            timestamp: msg.data.timestamp,
            resolved: msg.data.resolved
          };
          addAlert(incoming);
        } else if (msg.type === "resolved_alert") {
          markAlertResolved(msg.data.id);
        }
      };

      socket.onclose = () => {
        setConnectionStatus("disconnected");
        reconnectTimer = window.setTimeout(connect, 2500);
      };

      socket.onerror = () => socket?.close();
    };

    connect();

    return () => {
      if (reconnectTimer) {
        window.clearTimeout(reconnectTimer);
      }
      socket?.close();
    };
  }, [addAlert, markAlertResolved, ownedVehicles, setConnectionStatus, setSnapshot, token, upsertVehicle]);
};

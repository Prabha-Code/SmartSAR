import { useEffect, useMemo, useRef, useState } from "react";
import type { SwarmSnapshot } from "../lib/types";

const DEFAULT_STATE: SwarmSnapshot = { running: false, zones: [] };
type ConnectionStatus = "connecting" | "open" | "closed" | "error";

export function useSwarmSocket() {
  const [snapshot, setSnapshot] = useState<SwarmSnapshot>(DEFAULT_STATE);
  const [status, setStatus] = useState<ConnectionStatus>("connecting");
  const [lastError, setLastError] = useState<string | null>(null);
  const socketRef = useRef<WebSocket | null>(null);
  const retryRef = useRef(0);
  const timeoutRef = useRef<number | null>(null);

  useEffect(() => {
    let closed = false;
    const protocol = window.location.protocol === "https:" ? "wss" : "ws";
    const socketUrl = `${protocol}://${window.location.hostname}:8000/ws`;

    const connect = () => {
      if (closed) {
        return;
      }

      setStatus("connecting");
      const socket = new WebSocket(socketUrl);
      socketRef.current = socket;

      socket.addEventListener("open", () => {
        retryRef.current = 0;
        setStatus("open");
        setLastError(null);
      });

      socket.addEventListener("message", (event) => {
        const data = JSON.parse(event.data);
        setSnapshot(data as SwarmSnapshot);
      });

      socket.addEventListener("error", () => {
        setStatus("error");
        setLastError("WebSocket error; retrying");
      });

      socket.addEventListener("close", () => {
        if (closed) {
          return;
        }
        setStatus("closed");
        retryRef.current += 1;
        const delay = Math.min(5000, 600 * retryRef.current);
        timeoutRef.current = window.setTimeout(connect, delay);
      });
    };

    connect();

    return () => {
      closed = true;
      if (timeoutRef.current) {
        window.clearTimeout(timeoutRef.current);
      }
      socketRef.current?.close();
    };
  }, []);

  const api = useMemo(
    () => ({
      send(event: string, data?: Record<string, unknown>) {
        if (!socketRef.current || socketRef.current.readyState !== WebSocket.OPEN) {
          return;
        }
        socketRef.current.send(JSON.stringify({ event, data }));
      },
      commander(text: string) {
        if (!socketRef.current || socketRef.current.readyState !== WebSocket.OPEN) {
          return;
        }
        socketRef.current.send(JSON.stringify({ event: "commander", text }));
      }
    }),
    []
  );

  return { snapshot, api, status, lastError };
}

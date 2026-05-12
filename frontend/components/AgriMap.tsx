"use client";

import { useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { DroneRoute, Coordinate } from "@/lib/types";

// Drone track colors
const DRONE_COLORS = ["#00e5ff", "#76ff03", "#ff6d00"];

interface MapProps {
  polygon: Coordinate[];
  routes: DroneRoute[];
}

export default function AgriMap({ polygon, routes }: MapProps) {
  const mapRef = useRef<L.Map | null>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const layersRef = useRef<L.Layer[]>([]);

  // Initialise map once
  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    mapRef.current = L.map(containerRef.current, {
      center: [31.435, 74.34],
      zoom: 13,
      zoomControl: true,
    });

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "© OpenStreetMap contributors",
      className: "map-tiles",
    }).addTo(mapRef.current);

    return () => {
      mapRef.current?.remove();
      mapRef.current = null;
    };
  }, []);

  // Draw / animate routes whenever they change
  useEffect(() => {
    if (!mapRef.current) return;

    // Clear previous layers
    layersRef.current.forEach((l) => mapRef.current!.removeLayer(l));
    layersRef.current = [];

    if (polygon.length) {
      const poly = L.polygon(
        polygon.map((c) => [c.lat, c.lng] as [number, number]),
        { color: "#a5f3a5", weight: 2, fillOpacity: 0.1 }
      ).addTo(mapRef.current);
      layersRef.current.push(poly);
      mapRef.current.fitBounds(poly.getBounds(), { padding: [40, 40] });
    }

    routes.forEach((route, idx) => {
      const color = DRONE_COLORS[idx % DRONE_COLORS.length];
      const latlngs = route.waypoints.map(
        (w) => [w.lat, w.lng] as [number, number]
      );

      const polyline = L.polyline(latlngs, {
        color,
        weight: 3,
        dashArray: "6 4",
      }).addTo(mapRef.current!);
      layersRef.current.push(polyline);

      // Animate a pulsing circle marker along the path
      latlngs.forEach(([lat, lng], wIdx) => {
        const marker = L.circleMarker([lat, lng], {
          radius: wIdx === 0 ? 8 : 5,
          color,
          fillColor: color,
          fillOpacity: wIdx === 0 ? 1 : 0.6,
          weight: 2,
        })
          .addTo(mapRef.current!)
          .bindTooltip(`${route.drone_id} – WP${wIdx + 1}`, {
            permanent: false,
          });
        layersRef.current.push(marker);
      });
    });
  }, [polygon, routes]);

  return (
    <div
      ref={containerRef}
      className="w-full h-full rounded-xl overflow-hidden"
      style={{ minHeight: "420px" }}
    />
  );
}

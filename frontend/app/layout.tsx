import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Agri-Swarm | Multi-Agent Drone Routing",
  description:
    "AI-powered agricultural drone fleet management system. Detects frost events and deploys autonomous drones to protect crops.",
  keywords: ["agriculture", "drones", "AI agents", "frost protection", "LangChain"],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.className} bg-slate-950`}>{children}</body>
    </html>
  );
}

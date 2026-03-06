'use client'

import { ModulePage } from "@/components/sections/module-page"
import { Car, Train, Bike, Plane, Ship } from "lucide-react"

const features = [
  {
    Icon: Car,
    name: "Road Transport",
    description: "Model EV adoption and road infrastructure needs.",
    href: "#road",
    cta: "Explore",
    className: "lg:row-start-1 lg:row-end-4 lg:col-start-2 lg:col-end-3",
  },
  {
    Icon: Train,
    name: "Rail Systems",
    description: "Analyze rail capacity and electrification.",
    href: "#rail",
    cta: "View Data",
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-1 lg:row-end-3",
  },
  {
    Icon: Bike,
    name: "Active Mobility",
    description: "Model cycling and walking infrastructure.",
    href: "#active",
    cta: "Learn more",
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-3 lg:row-end-4",
  },
  {
    Icon: Plane,
    name: "Aviation",
    description: "Analyze airport capacity and emissions.",
    href: "#aviation",
    cta: "Explore",
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-1 lg:row-end-2",
  },
  {
    Icon: Ship,
    name: "Maritime & Ports",
    description: "Model port operations and shipping emissions.",
    href: "#maritime",
    cta: "View Analysis",
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-2 lg:row-end-4",
  },
]

export default function TransportPage() {
  return (
    <ModulePage
      title="Transport"
      subtitle="Kingdom Module"
      description="Model sustainable mobility transitions across road, rail, air, and maritime transport. Analyze electrification pathways and infrastructure investments."
      accentColor="#F97316"
      features={features}
    />
  )
}

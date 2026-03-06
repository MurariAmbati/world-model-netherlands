'use client'

import { ModulePage } from "@/components/sections/module-page"
import { Droplets, Waves, Ship, AlertTriangle, Gauge } from "lucide-react"

const features = [
  {
    Icon: Waves,
    name: "Sea Level Rise",
    description: "Model coastal impacts under various sea level rise scenarios.",
    href: "#sea-level",
    cta: "Explore",
    className: "lg:row-start-1 lg:row-end-4 lg:col-start-2 lg:col-end-3",
  },
  {
    Icon: Droplets,
    name: "Freshwater Systems",
    description: "Analyze groundwater, rivers, and lake systems.",
    href: "#freshwater",
    cta: "View Data",
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-1 lg:row-end-3",
  },
  {
    Icon: AlertTriangle,
    name: "Flood Risk",
    description: "Assess flood probability and impact zones.",
    href: "#flood",
    cta: "View Maps",
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-3 lg:row-end-4",
  },
  {
    Icon: Ship,
    name: "Delta Management",
    description: "Model Delta Works and coastal defense systems.",
    href: "#delta",
    cta: "Explore",
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-1 lg:row-end-2",
  },
  {
    Icon: Gauge,
    name: "Water Quality",
    description: "Track salinity intrusion and water quality metrics.",
    href: "#quality",
    cta: "View Analysis",
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-2 lg:row-end-4",
  },
]

export default function WaterPage() {
  return (
    <ModulePage
      title="Water & Delta"
      subtitle="Kingdom Module"
      description="Integrated water systems modeling for the Dutch delta. Analyze flood risks, sea level rise impacts, and water management strategies for long-term resilience."
      accentColor="#22D3EE"
      features={features}
    />
  )
}

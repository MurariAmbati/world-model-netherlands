'use client'

import { ModulePage } from "@/components/sections/module-page"
import { Zap, Wind, Sun, Battery, Grid3X3 } from "lucide-react"

const features = [
  {
    Icon: Wind,
    name: "Wind Energy",
    description: "Model offshore and onshore wind capacity and generation.",
    href: "#wind",
    cta: "Explore",
    className: "lg:row-start-1 lg:row-end-4 lg:col-start-2 lg:col-end-3",
  },
  {
    Icon: Sun,
    name: "Solar Power",
    description: "Analyze solar PV potential and deployment scenarios.",
    href: "#solar",
    cta: "View Data",
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-1 lg:row-end-3",
  },
  {
    Icon: Battery,
    name: "Energy Storage",
    description: "Model battery and hydrogen storage systems.",
    href: "#storage",
    cta: "Learn more",
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-3 lg:row-end-4",
  },
  {
    Icon: Grid3X3,
    name: "Grid Infrastructure",
    description: "Analyze transmission capacity and grid stability.",
    href: "#grid",
    cta: "Explore",
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-1 lg:row-end-2",
  },
  {
    Icon: Zap,
    name: "Demand Modeling",
    description: "Project energy demand and electrification pathways.",
    href: "#demand",
    cta: "View Analysis",
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-2 lg:row-end-4",
  },
]

export default function EnergyPage() {
  return (
    <ModulePage
      title="Energy Systems"
      subtitle="Kingdom Module"
      description="Model the Dutch energy transition from fossil fuels to renewables. Analyze wind, solar, and storage deployment scenarios with grid infrastructure constraints."
      accentColor="#FACC15"
      features={features}
    />
  )
}

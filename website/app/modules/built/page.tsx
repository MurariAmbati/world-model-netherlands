'use client'

import { ModulePage } from "@/components/sections/module-page"
import { Building2, Home, Factory, Thermometer, Recycle } from "lucide-react"

const features = [
  {
    Icon: Building2,
    name: "Urban Planning",
    description: "Model city growth and spatial development.",
    href: "#urban",
    cta: "Explore",
    className: "lg:row-start-1 lg:row-end-4 lg:col-start-2 lg:col-end-3",
  },
  {
    Icon: Home,
    name: "Housing Stock",
    description: "Analyze building retrofits and new construction.",
    href: "#housing",
    cta: "View Data",
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-1 lg:row-end-3",
  },
  {
    Icon: Thermometer,
    name: "Heat Stress",
    description: "Model urban heat islands and cooling strategies.",
    href: "#heat",
    cta: "View Maps",
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-3 lg:row-end-4",
  },
  {
    Icon: Factory,
    name: "Industrial Areas",
    description: "Analyze industrial zone transitions.",
    href: "#industrial",
    cta: "Explore",
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-1 lg:row-end-2",
  },
  {
    Icon: Recycle,
    name: "Circular Building",
    description: "Model material flows and circular construction.",
    href: "#circular",
    cta: "View Analysis",
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-2 lg:row-end-4",
  },
]

export default function BuiltPage() {
  return (
    <ModulePage
      title="Built Environment"
      subtitle="Kingdom Module"
      description="Model urban adaptation strategies, building retrofits, and sustainable construction. Analyze heat stress mitigation and circular economy approaches."
      accentColor="#A855F7"
      features={features}
    />
  )
}

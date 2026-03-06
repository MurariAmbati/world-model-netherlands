'use client'

import { ModulePage } from "@/components/sections/module-page"
import { Leaf, TreePine, Bird, Map, Sprout } from "lucide-react"

const features = [
  {
    Icon: TreePine,
    name: "Forest & Vegetation",
    description: "Model forest cover changes and vegetation dynamics.",
    href: "#forest",
    cta: "Explore",
    className: "lg:row-start-1 lg:row-end-4 lg:col-start-2 lg:col-end-3",
  },
  {
    Icon: Bird,
    name: "Biodiversity",
    description: "Track species distribution and habitat connectivity.",
    href: "#biodiversity",
    cta: "View Data",
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-1 lg:row-end-3",
  },
  {
    Icon: Sprout,
    name: "Ecosystem Services",
    description: "Quantify carbon sequestration and natural capital.",
    href: "#services",
    cta: "Learn more",
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-3 lg:row-end-4",
  },
  {
    Icon: Map,
    name: "Land Use Change",
    description: "Analyze urbanization and agricultural conversion.",
    href: "#landuse",
    cta: "Explore",
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-1 lg:row-end-2",
  },
  {
    Icon: Leaf,
    name: "Nature Restoration",
    description: "Model rewilding and nature-based solutions.",
    href: "#restoration",
    cta: "View Analysis",
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-2 lg:row-end-4",
  },
]

export default function LandPage() {
  return (
    <ModulePage
      title="Land Use & Ecosystems"
      subtitle="Kingdom Module"
      description="Analyze land use changes, biodiversity impacts, and ecosystem services. Model nature-based solutions and habitat connectivity across the Netherlands."
      accentColor="#22C55E"
      features={features}
    />
  )
}

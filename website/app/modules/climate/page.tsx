'use client'

import { ModulePage } from "@/components/sections/module-page"
import { Thermometer, Cloud, Sun, Wind, Snowflake } from "lucide-react"

const features = [
  {
    Icon: Thermometer,
    name: "Temperature Projections",
    description: "Model temperature changes under KNMI'23 scenarios through 2100.",
    href: "#temperature",
    cta: "Explore",
    className: "lg:row-start-1 lg:row-end-4 lg:col-start-2 lg:col-end-3",
  },
  {
    Icon: Cloud,
    name: "Precipitation Modeling",
    description: "Analyze rainfall patterns and extreme weather events.",
    href: "#precipitation",
    cta: "View Data",
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-1 lg:row-end-3",
  },
  {
    Icon: Sun,
    name: "Solar Radiation",
    description: "Track changes in solar exposure and UV indices.",
    href: "#solar",
    cta: "Learn more",
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-3 lg:row-end-4",
  },
  {
    Icon: Wind,
    name: "Wind Patterns",
    description: "Model wind speed and storm frequency changes.",
    href: "#wind",
    cta: "Explore",
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-1 lg:row-end-2",
  },
  {
    Icon: Snowflake,
    name: "Extreme Events",
    description: "Analyze heatwaves, cold snaps, and extreme weather probability.",
    href: "#extreme",
    cta: "View Analysis",
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-2 lg:row-end-4",
  },
]

export default function ClimatePage() {
  return (
    <ModulePage
      title="Climate & Atmosphere"
      subtitle="Kingdom Module"
      description="Comprehensive atmospheric modeling integrating KNMI'23 climate scenarios. Project temperature, precipitation, and extreme weather patterns across the Netherlands through 2100."
      accentColor="#60A5FA"
      features={features}
    />
  )
}

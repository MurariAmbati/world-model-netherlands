"use client"

import { Header } from "@/components/layout/header"
import { Globe } from "lucide-react"

const menuItems = [
  {
    text: "Features",
    to: "/#features"
  },
  {
    text: "Modules",
    items: [
      {
        text: "Climate & Atmosphere",
        description: "Temperature and precipitation modeling",
        to: "/modules/climate",
      },
      {
        text: "Water & Delta",
        description: "Flood risks and water management",
        to: "/modules/water",
      },
      {
        text: "Energy Systems",
        description: "Renewable transition planning",
        to: "/modules/energy",
      },
      {
        text: "Land Use & Ecosystems",
        description: "Biodiversity and ecosystem services",
        to: "/modules/land",
      },
      {
        text: "Transport",
        description: "Sustainable mobility solutions",
        to: "/modules/transport",
      },
      {
        text: "Built Environment",
        description: "Urban adaptation strategies",
        to: "/modules/built",
      }
    ]
  }
]

export function Navbar() {
  return (
    <Header
      isSticky
      isStickyOverlay
      withBorder
      logo={
        <a href="/" className="flex items-center space-x-2">
          <Globe className="h-7 w-7 text-blue-600" />
          <span className="font-bold text-xl">Kingdom</span>
        </a>
      }
      menuItems={menuItems}
      rightContent={
        <a
          href="https://github.com"
          className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors text-sm font-medium"
        >
          Get Started
        </a>
      }
    />
  )
}

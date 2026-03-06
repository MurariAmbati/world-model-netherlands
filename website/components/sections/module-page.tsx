'use client'

import { Card } from "@/components/ui/card"
import { Spotlight } from "@/components/ui/spotlight"
import { BentoCard, BentoGrid } from "@/components/ui/bento-grid"
import { Navbar } from "@/components/layout/navbar"
import { BoxesFooter } from "@/components/layout/footer"
import { LucideIcon } from "lucide-react"

interface ModuleFeature {
  Icon: LucideIcon
  name: string
  description: string
  href: string
  cta: string
  className: string
}

interface ModulePageProps {
  title: string
  subtitle: string
  description: string
  accentColor: string
  features: ModuleFeature[]
}

export function ModulePage({ title, subtitle, description, accentColor, features }: ModulePageProps) {
  return (
    <main className="min-h-screen bg-white dark:bg-black">
      <Navbar />
      {/* Hero Section */}
      <section className="pt-20">
        <Card className="w-full min-h-[500px] bg-black/[0.96] relative overflow-hidden rounded-none border-0">
          <Spotlight
            className="-top-40 left-0 md:left-60 md:-top-20"
            fill={accentColor}
          />
          <div className="flex flex-col md:flex-row h-full min-h-[500px]">
            {/* Left content */}
            <div className="flex-1 p-8 md:p-16 relative z-10 flex flex-col justify-center">
              <p className="text-sm uppercase tracking-wider mb-2" style={{ color: accentColor }}>
                {subtitle}
              </p>
              <h1 className="text-4xl md:text-6xl font-bold bg-clip-text text-transparent bg-gradient-to-b from-neutral-50 to-neutral-400">
                {title}
              </h1>
              <p className="mt-6 text-neutral-300 max-w-lg text-lg">
                {description}
              </p>
            </div>

            {/* Right content - 3D placeholder */}
            <div className="flex-1 relative flex items-center justify-center p-8">
              <div
                className="w-48 h-48 md:w-64 md:h-64 rounded-full opacity-80 animate-pulse"
                style={{
                  background: `radial-gradient(circle, ${accentColor}40 0%, ${accentColor}10 50%, transparent 70%)`,
                  boxShadow: `0 0 60px ${accentColor}30, 0 0 100px ${accentColor}20`
                }}
              />
              <div
                className="absolute w-32 h-32 md:w-48 md:h-48 rounded-full"
                style={{
                  background: `radial-gradient(circle, ${accentColor}60 0%, transparent 70%)`,
                  animation: 'pulse 3s ease-in-out infinite'
                }}
              />
            </div>
          </div>
        </Card>
      </section>

      {/* Features Section */}
      <section className="py-24 px-4 md:px-8 bg-gray-50 dark:bg-zinc-900">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-3xl md:text-4xl font-bold text-center mb-4">
            Key Capabilities
          </h2>
          <p className="text-gray-600 dark:text-gray-400 text-center max-w-2xl mx-auto mb-16">
            Explore the modeling features and analysis tools available in this module
          </p>
          <BentoGrid className="lg:grid-rows-3">
            {features.map((feature) => (
              <BentoCard
                key={feature.name}
                {...feature}
                background={
                  <div
                    className="absolute inset-0 opacity-10"
                    style={{ background: `linear-gradient(135deg, ${accentColor}20 0%, transparent 50%)` }}
                  />
                }
              />
            ))}
          </BentoGrid>
        </div>
      </section>

      <BoxesFooter />
    </main>
  )
}

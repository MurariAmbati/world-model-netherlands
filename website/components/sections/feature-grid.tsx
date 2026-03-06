import {
  Droplets,
  Leaf,
  Wind,
  BarChart3,
  Zap,
} from "lucide-react";

import { BentoCard, BentoGrid } from "@/components/ui/bento-grid";

const features = [
  {
    Icon: Droplets,
    name: "Water & Delta Management",
    description: "Model flood risks, sea level rise, and integrated water systems across the Dutch delta landscape.",
    href: "#water",
    cta: "Explore Module",
    background: <div className="absolute inset-0 bg-gradient-to-br from-blue-500/10 to-cyan-500/10" />,
    className: "lg:row-start-1 lg:row-end-4 lg:col-start-2 lg:col-end-3",
  },
  {
    Icon: Wind,
    name: "Climate & Atmosphere",
    description: "Integrate KNMI'23 scenarios for temperature and precipitation projections.",
    href: "#climate",
    cta: "View Scenarios",
    background: <div className="absolute inset-0 bg-gradient-to-br from-cyan-500/10 to-sky-500/10" />,
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-1 lg:row-end-3",
  },
  {
    Icon: Leaf,
    name: "Land Use & Ecosystems",
    description: "Analyze biodiversity impacts and ecosystem services.",
    href: "#land",
    cta: "Learn more",
    background: <div className="absolute inset-0 bg-gradient-to-br from-green-500/10 to-emerald-500/10" />,
    className: "lg:col-start-1 lg:col-end-2 lg:row-start-3 lg:row-end-4",
  },
  {
    Icon: Zap,
    name: "Energy Systems",
    description: "Model renewable energy transition and grid infrastructure.",
    href: "#energy",
    cta: "Explore",
    background: <div className="absolute inset-0 bg-gradient-to-br from-yellow-500/10 to-orange-500/10" />,
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-1 lg:row-end-2",
  },
  {
    Icon: BarChart3,
    name: "Economic Analysis",
    description:
      "Assess economic impacts and cost-benefit analysis of adaptation measures across sectors.",
    href: "#economy",
    cta: "View Analysis",
    background: <div className="absolute inset-0 bg-gradient-to-br from-purple-500/10 to-indigo-500/10" />,
    className: "lg:col-start-3 lg:col-end-3 lg:row-start-2 lg:row-end-4",
  },
];

function BentoDemo() {
  return (
    <BentoGrid className="lg:grid-rows-3">
      {features.map((feature) => (
        <BentoCard key={feature.name} {...feature} />
      ))}
    </BentoGrid>
  );
}

export { BentoDemo };
